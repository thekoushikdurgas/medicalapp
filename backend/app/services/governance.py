"""Governance: immutable audit log reader, system health, org/branch/GST, legal docs, settings, exports/imports, dashboard (FR-GOV-01..07, FR-PUB-01, 05, FR-COM-05, FR-FIN-10)."""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy import and_, false, func, insert, or_, select, text, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import emit_event, write_audit
from app.services.pagination import paginate
from app.services.policy import Principal, require_warehouse
from app.services.shops import parse_uuid
from app.services.validate import like_pattern, search_term

AL = T.audit_logs


async def list_audit_logs(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn = ctx.tx
    conds = []
    f = filter or {}
    if f.get("search"):
        pat = like_pattern(search_term(f["search"], "filter.search"))
        conds.append(or_(AL.c.action.ilike(pat, escape="\\"), AL.c.entity_type.ilike(pat, escape="\\"), AL.c.actor_role.ilike(pat, escape="\\")))
    q = select(AL).where(and_(*conds)) if conds else select(AL)
    return await paginate(conn, q, [AL.c.created_at, AL.c.id], to_gql, first=first, after=after, descending=True)


async def get_system_health(ctx: RequestContext) -> dict[str, Any]:
    conn = ctx.tx
    now = datetime.now(timezone.utc)
    db_ok = True
    try:
        await conn.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    outbox_pending = int((await conn.execute(select(func.count()).select_from(T.outbox_events).where(T.outbox_events.c.status == "PENDING"))).scalar_one() or 0)
    oldest_row = (await conn.execute(select(func.min(T.outbox_events.c.created_at)).where(T.outbox_events.c.status == "PENDING"))).scalar_one()
    oldest_age = int((now - oldest_row).total_seconds()) if oldest_row is not None else None

    recent_jobs = [
        to_gql(r)
        for r in (await conn.execute(select(T.job_runs).order_by(T.job_runs.c.started_at.desc(), T.job_runs.c.id).limit(10))).mappings().all()
    ]

    since_24h = now - timedelta(hours=24)
    sec_rows = (await conn.execute(
        select(T.security_events.c.event_type, func.count().label("cnt"))
        .where(T.security_events.c.created_at >= since_24h)
        .group_by(T.security_events.c.event_type)
    )).mappings().all()
    sec_summary = {r["event_type"]: int(r["cnt"]) for r in sec_rows}

    return {
        "components": [
            {"name": "postgresql", "ok": db_ok, "detail": "Primary database reachable" if db_ok else "Database unreachable", "checkedAt": now},
            {"name": "graphql-api", "ok": True, "detail": "FastAPI GraphQL endpoint active", "checkedAt": now},
        ],
        "recentJobs": recent_jobs,
        "outboxPending": outbox_pending,
        "outboxOldestAgeSeconds": oldest_age,
        "backupLastSuccessAt": None,
        "securityEvents24h": sec_summary,
    }


def _req_text(value: Any, path: str) -> str:
    v = str(value or "").strip()
    if not v:
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "REQUIRED", "This field is required.")])
    return v


def _opt_text(value: Any) -> str | None:
    if value is None:
        return None
    v = str(value).strip()
    return v or None


def _setting_value_type(value: Any) -> str:
    if isinstance(value, bool):
        return "BOOL"
    if isinstance(value, int):
        return "INT"
    if isinstance(value, (float, Decimal)):
        return "DECIMAL"
    if isinstance(value, str):
        return "STRING"
    return "JSON"


def _branch_scope_predicate(p: Principal):
    if p.warehouse_ids is None:
        return None
    branch_subq = select(T.warehouses.c.branch_id).where(T.warehouses.c.id.in_(list(p.warehouse_ids))) if p.warehouse_ids else None
    if p.branch_ids and branch_subq is not None:
        return or_(T.branches.c.id.in_(list(p.branch_ids)), T.branches.c.id.in_(branch_subq))
    if branch_subq is not None:
        return T.branches.c.id.in_(branch_subq)
    if p.branch_ids:
        return T.branches.c.id.in_(list(p.branch_ids))
    return false()


# ---------------------------------------------------------------------------------------------------- org & branches
async def organization_profile(ctx: RequestContext) -> dict[str, Any]:
    row = (await ctx.tx.execute(select(T.organizations).order_by(T.organizations.c.created_at, T.organizations.c.id).limit(1))).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND", "Organization profile has not been configured.")
    return to_gql(row)


async def upsert_organization(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    conn = ctx.tx
    legal_name = _req_text(input.get("legalName"), "input.legalName")
    fields_data = {
        "legal_name": legal_name,
        "trade_name": _opt_text(input.get("tradeName")),
        "pan": _opt_text(input.get("pan")),
        "drug_licence_no": _opt_text(input.get("drugLicenceNo")),
        "email": _opt_text(input.get("email")),
        "phone": _opt_text(input.get("phone")),
        "website": _opt_text(input.get("website")),
        "address_line1": _opt_text(input.get("addressLine1")),
        "address_line2": _opt_text(input.get("addressLine2")),
        "city": _opt_text(input.get("city")),
        "state_code": _opt_text(input.get("stateCode")),
        "pincode": _opt_text(input.get("pincode")),
    }
    existing = (await conn.execute(select(T.organizations).order_by(T.organizations.c.created_at, T.organizations.c.id).limit(1).with_for_update())).mappings().first()
    if existing is None:
        row = (await conn.execute(insert(T.organizations).values(**fields_data).returning(T.organizations))).mappings().one()
        await write_audit(conn, ctx, action="organization.create", entity_type="organization", entity_id=row["id"], after=fields_data)
    else:
        exp_ver = input.get("expectedVersion")
        if exp_ver is not None and existing["version"] != exp_ver:
            raise DomainError("VERSION_CONFLICT")
        row = (await conn.execute(
            update(T.organizations)
            .where(T.organizations.c.id == existing["id"])
            .values(**fields_data, updated_at=datetime.now(timezone.utc), version=existing["version"] + 1)
            .returning(T.organizations)
        )).mappings().one()
        await write_audit(
            conn, ctx, action="organization.update", entity_type="organization", entity_id=row["id"],
            before={"legalName": existing["legal_name"], "tradeName": existing["trade_name"]},
            after=fields_data,
        )
    return to_gql(row)


async def list_branches(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    p, conn, f = ctx.principal, ctx.tx, filter or {}
    q = select(T.branches)
    pred = _branch_scope_predicate(p)
    if pred is not None:
        q = q.where(pred)
    if f.get("ids"):
        q = q.where(T.branches.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.branches.c.status.in_(f["statuses"]))
    term = search_term(f)
    if term:
        pat = like_pattern(term)
        q = q.where(or_(T.branches.c.name.ilike(pat, escape="\\"), T.branches.c.code.ilike(pat, escape="\\"), T.branches.c.city.ilike(pat, escape="\\")))
    return await paginate(conn, q, [T.branches.c.name, T.branches.c.id], to_gql, first=first, after=after)


async def upsert_branch(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    conn = ctx.tx
    code = _req_text(input.get("code"), "input.code").upper()
    name = _req_text(input.get("name"), "input.name")
    fields_data = {
        "code": code,
        "name": name,
        "phone": _opt_text(input.get("phone")),
        "address_line1": _opt_text(input.get("addressLine1")),
        "city": _opt_text(input.get("city")),
        "state_code": _opt_text(input.get("stateCode")),
        "pincode": _opt_text(input.get("pincode")),
    }
    if input.get("id"):
        bid = parse_uuid(input["id"], "input.id")
        existing = (await conn.execute(select(T.branches).where(T.branches.c.id == bid).with_for_update())).mappings().first()
        if existing is None:
            raise DomainError("NOT_FOUND")
        exp_ver = input.get("expectedVersion")
        if exp_ver is not None and existing["version"] != exp_ver:
            raise DomainError("VERSION_CONFLICT")
        fields_data["status"] = input.get("status") or existing["status"]
        try:
            row = (await conn.execute(
                update(T.branches)
                .where(T.branches.c.id == bid)
                .values(**fields_data, updated_at=datetime.now(timezone.utc), version=existing["version"] + 1)
                .returning(T.branches)
            )).mappings().one()
        except IntegrityError as exc:
            raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "A branch with this code already exists.")]) from exc
        await write_audit(conn, ctx, action="branch.update", entity_type="branch", entity_id=bid, before={"code": existing["code"], "name": existing["name"]}, after=fields_data)
    else:
        org_id = (await conn.execute(select(T.organizations.c.id).order_by(T.organizations.c.created_at, T.organizations.c.id).limit(1))).scalar_one_or_none()
        if org_id is None:
            raise DomainError("PRECONDITION_FAILED", "Create the organization profile before adding branches.")
        fields_data["organization_id"] = org_id
        fields_data["status"] = input.get("status") or "ACTIVE"
        try:
            row = (await conn.execute(insert(T.branches).values(**fields_data).returning(T.branches))).mappings().one()
        except IntegrityError as exc:
            raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "A branch with this code already exists.")]) from exc
        await write_audit(conn, ctx, action="branch.create", entity_type="branch", entity_id=row["id"], after=fields_data)
    return to_gql(row)


async def upsert_gst_registration(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    conn = ctx.tx
    gstin = _req_text(input.get("gstin"), "input.gstin").upper()
    state_code = _req_text(input.get("stateCode"), "input.stateCode")
    legal_name = _req_text(input.get("legalName"), "input.legalName")
    fields_data: dict[str, Any] = {
        "gstin": gstin,
        "state_code": state_code,
        "legal_name": legal_name,
        "address": input.get("address"),
    }
    if input.get("id"):
        gid = parse_uuid(input["id"], "input.id")
        existing = (await conn.execute(select(T.gst_registrations).where(T.gst_registrations.c.id == gid).with_for_update())).mappings().first()
        if existing is None:
            raise DomainError("NOT_FOUND")
        fields_data["is_active"] = existing["is_active"] if input.get("isActive") is None else bool(input["isActive"])
        try:
            row = (await conn.execute(
                update(T.gst_registrations)
                .where(T.gst_registrations.c.id == gid)
                .values(**fields_data, updated_at=datetime.now(timezone.utc), version=existing["version"] + 1)
                .returning(T.gst_registrations)
            )).mappings().one()
        except IntegrityError as exc:
            raise DomainError("DUPLICATE", fields=[field_error("input.gstin", "DUPLICATE", "A GST registration with this GSTIN already exists.")]) from exc
        await write_audit(conn, ctx, action="gst_registration.update", entity_type="gst_registration", entity_id=gid, before={"gstin": existing["gstin"]}, after=fields_data)
    else:
        fields_data["is_active"] = True if input.get("isActive") is None else bool(input["isActive"])
        try:
            row = (await conn.execute(insert(T.gst_registrations).values(**fields_data).returning(T.gst_registrations))).mappings().one()
        except IntegrityError as exc:
            raise DomainError("DUPLICATE", fields=[field_error("input.gstin", "DUPLICATE", "A GST registration with this GSTIN already exists.")]) from exc
        await write_audit(conn, ctx, action="gst_registration.create", entity_type="gst_registration", entity_id=row["id"], after=fields_data)
    return to_gql(row)


# ------------------------------------------------------------------------------------------- legal, config, settings
async def list_legal_documents(ctx: RequestContext, *, doc_type: str | None = None) -> list[dict[str, Any]]:
    conn = ctx.tx
    q = select(T.legal_documents)
    if doc_type:
        q = q.where(T.legal_documents.c.doc_type == doc_type)
    if ctx.principal is None or ctx.principal.role not in ("SUPER_ADMIN", "ADMIN"):
        q = q.where(T.legal_documents.c.status == "PUBLISHED")
    rows = (await conn.execute(q.order_by(T.legal_documents.c.doc_type, T.legal_documents.c.created_at.desc(), T.legal_documents.c.id))).mappings().all()
    return [to_gql(r) for r in rows]


async def upsert_legal_document(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    doc_type = _req_text(input.get("docType"), "input.docType")
    doc_version = _req_text(input.get("docVersion"), "input.docVersion")
    title = _req_text(input.get("title"), "input.title")
    content = _req_text(input.get("content"), "input.content")
    status = _req_text(input.get("status"), "input.status")
    effective_from = input.get("effectiveFrom")
    now = datetime.now(timezone.utc)

    if status == "PUBLISHED":
        archive_cond = and_(T.legal_documents.c.doc_type == doc_type, T.legal_documents.c.status == "PUBLISHED")
        if input.get("id"):
            archive_cond = and_(archive_cond, T.legal_documents.c.id != parse_uuid(input["id"], "input.id"))
        await conn.execute(update(T.legal_documents).where(archive_cond).values(status="ARCHIVED", updated_at=now))

    fields_data: dict[str, Any] = {
        "doc_type": doc_type,
        "doc_version": doc_version,
        "title": title,
        "content": content,
        "effective_from": effective_from,
        "status": status,
        "published_by": p.user_id if status == "PUBLISHED" else None,
    }
    if input.get("id"):
        did = parse_uuid(input["id"], "input.id")
        existing = (await conn.execute(select(T.legal_documents).where(T.legal_documents.c.id == did).with_for_update())).mappings().first()
        if existing is None:
            raise DomainError("NOT_FOUND")
        if status != "PUBLISHED":
            fields_data["published_by"] = existing["published_by"]
        row = (await conn.execute(
            update(T.legal_documents)
            .where(T.legal_documents.c.id == did)
            .values(**fields_data, updated_at=now, version=existing["version"] + 1)
            .returning(T.legal_documents)
        )).mappings().one()
        await write_audit(conn, ctx, action="legal_document.update", entity_type="legal_document", entity_id=did, before={"status": existing["status"], "docVersion": existing["doc_version"]}, after=fields_data)
    else:
        row = (await conn.execute(insert(T.legal_documents).values(**fields_data).returning(T.legal_documents))).mappings().one()
        await write_audit(conn, ctx, action="legal_document.create", entity_type="legal_document", entity_id=row["id"], after=fields_data)
    return to_gql(row)


async def update_tax_and_system_settings(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    reason = _req_text(input.get("reason"), "input.reason")
    now = datetime.now(timezone.utc)

    tax_rates_in = input.get("taxRates") or []
    for i, tr in enumerate(tax_rates_in):
        code = _req_text(tr.get("code"), f"input.taxRates[{i}].code").upper()
        name = _req_text(tr.get("name"), f"input.taxRates[{i}].name")
        try:
            rate = Decimal(str(tr["rate"]))
        except (InvalidOperation, KeyError, TypeError) as exc:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.taxRates[{i}].rate", "NUMBER", "Invalid tax rate.")]) from exc
        if rate < 0 or rate > 100:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.taxRates[{i}].rate", "RANGE", "Rate must be between 0 and 100.")])
        eff_from = tr.get("effectiveFrom")
        if eff_from is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.taxRates[{i}].effectiveFrom", "REQUIRED", "effectiveFrom is required.")])
        tr_vals = {"code": code, "name": name, "rate": rate, "effective_from": eff_from, "effective_to": tr.get("effectiveTo")}
        if tr.get("id"):
            tid = parse_uuid(tr["id"], f"input.taxRates[{i}].id")
            ex_tr = (await conn.execute(select(T.tax_rates).where(T.tax_rates.c.id == tid).with_for_update())).mappings().first()
            if ex_tr is None:
                raise DomainError("NOT_FOUND")
            await conn.execute(update(T.tax_rates).where(T.tax_rates.c.id == tid).values(**tr_vals, updated_at=now, version=ex_tr["version"] + 1))
        else:
            try:
                await conn.execute(insert(T.tax_rates).values(**tr_vals))
            except IntegrityError as exc:
                raise DomainError("DUPLICATE", fields=[field_error(f"input.taxRates[{i}].code", "DUPLICATE", "Tax rate already exists.")]) from exc

    settings_in = input.get("settings") or []
    for i, s in enumerate(settings_in):
        key = _req_text(s.get("key"), f"input.settings[{i}].key")
        val = s.get("value")
        ex_s = (await conn.execute(select(T.system_settings).where(T.system_settings.c.key == key).with_for_update())).mappings().first()
        if ex_s is not None:
            exp_ver = s.get("expectedVersion")
            if exp_ver is not None and ex_s["version"] != exp_ver:
                raise DomainError("VERSION_CONFLICT")
            await conn.execute(
                update(T.system_settings)
                .where(T.system_settings.c.id == ex_s["id"])
                .values(value=val, updated_by=p.user_id, updated_at=now, version=ex_s["version"] + 1)
            )
        else:
            await conn.execute(
                insert(T.system_settings).values(
                    key=key, value=val, value_type=_setting_value_type(val), updated_by=p.user_id,
                )
            )

    await write_audit(
        conn, ctx, action="settings.update", entity_type="system_settings", entity_id=None,
        after={"taxRatesCount": len(tax_rates_in), "settingsKeys": [s.get("key") for s in settings_in]},
        reason=reason,
    )
    tr_rows = (await conn.execute(select(T.tax_rates).order_by(T.tax_rates.c.code, T.tax_rates.c.effective_from))).mappings().all()
    s_rows = (await conn.execute(select(T.system_settings).order_by(T.system_settings.c.key))).mappings().all()
    return {"taxRates": [to_gql(r) for r in tr_rows], "settings": [to_gql(r) for r in s_rows]}


async def get_client_config(ctx: RequestContext) -> dict[str, Any]:
    rows = (await ctx.tx.execute(select(T.system_settings).where(T.system_settings.c.is_public.is_(True)).order_by(T.system_settings.c.key))).mappings().all()
    flags = {r["key"]: r["value"] for r in rows}
    maint = bool(flags.get("client.maintenance_mode", flags.get("maintenance_mode", False)))
    min_ver = flags.get("client.minimum_app_version", flags.get("minimum_app_version"))
    return {
        "maintenanceMode": maint,
        "minimumAppVersion": str(min_ver) if min_ver is not None else None,
        "flags": flags,
    }


# --------------------------------------------------------------------------------------------------- exports & imports
async def create_export(ctx: RequestContext, *, report_type: str, parameters: dict[str, Any]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    rt = _req_text(report_type, "reportType")
    params = parameters or {}
    wid: uuid.UUID | None = None
    if params.get("warehouseId"):
        wid = parse_uuid(params["warehouseId"], "parameters.warehouseId")
        require_warehouse(p, wid)
    elif p.warehouse_ids is not None:
        if not p.warehouse_ids:
            raise DomainError("SCOPE_VIOLATION")
        if len(p.warehouse_ids) == 1:
            wid = next(iter(p.warehouse_ids))

    now = datetime.now(timezone.utc)
    row = (await conn.execute(
        insert(T.export_jobs).values(
            requested_by=p.user_id,
            report_type=rt,
            parameters=params,
            status="QUEUED",
            warehouse_id=wid,
            expires_at=now + timedelta(days=7),
        ).returning(T.export_jobs)
    )).mappings().one()
    await write_audit(conn, ctx, action="export.create", entity_type="export_job", entity_id=row["id"], warehouse_id=wid, after={"reportType": rt})
    await emit_event(
        conn, ctx, aggregate_type="export_job", aggregate_id=row["id"], event_type="ExportCompleted",
        data={"exportJobId": row["id"], "requestedBy": p.user_id, "rowCount": 0},
    )
    return to_gql(row)


async def list_export_jobs(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    p, conn, f = ctx.principal, ctx.tx, filter or {}
    q = select(T.export_jobs)
    if p.warehouse_ids is not None:
        if p.warehouse_ids:
            q = q.where(or_(T.export_jobs.c.warehouse_id.in_(list(p.warehouse_ids)), and_(T.export_jobs.c.warehouse_id.is_(None), T.export_jobs.c.requested_by == p.user_id)))
        else:
            q = q.where(T.export_jobs.c.requested_by == p.user_id)
    if f.get("ids"):
        q = q.where(T.export_jobs.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.export_jobs.c.status.in_(f["statuses"]))
    if f.get("warehouseId"):
        wid = parse_uuid(f["warehouseId"], "filter.warehouseId")
        require_warehouse(p, wid, read=True)
        q = q.where(T.export_jobs.c.warehouse_id == wid)
    term = search_term(f)
    if term:
        q = q.where(T.export_jobs.c.report_type.ilike(like_pattern(term), escape="\\"))
    return await paginate(conn, q, [T.export_jobs.c.created_at, T.export_jobs.c.id], to_gql, first=first, after=after, descending=True)


async def bulk_seed_import(ctx: RequestContext, *, file_id: uuid.UUID) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    file_row = (await conn.execute(select(T.files.c.id).where(T.files.c.id == file_id))).scalar_one_or_none()
    if file_row is None:
        raise DomainError("NOT_FOUND", "File not found.")
    row = (await conn.execute(
        insert(T.import_jobs).values(
            import_type="SEED",
            file_id=file_id,
            status="QUEUED",
            requested_by=p.user_id,
        ).returning(T.import_jobs)
    )).mappings().one()
    await write_audit(conn, ctx, action="import.bulk_seed", entity_type="import_job", entity_id=row["id"], after={"fileId": file_id})
    return to_gql(row)


# --------------------------------------------------------------------------------------------------- dashboard metrics
def _tile(key: str, label: str, value: Any, *, unit: str | None = None) -> dict[str, Any]:
    return {"key": key, "label": label, "value": Decimal(str(value or 0)), "unit": unit, "trend": None}


async def dashboard_metrics(
    ctx: RequestContext, *, dashboard: str, warehouse_id: uuid.UUID | None = None, date_from: date | None = None, date_to: date | None = None
) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    now = datetime.now(timezone.utc)
    if warehouse_id is not None:
        require_warehouse(p, warehouse_id, read=True)

    wh_ids: list[uuid.UUID] | None = None
    if warehouse_id is not None:
        wh_ids = [warehouse_id]
    elif p.warehouse_ids is not None:
        wh_ids = list(p.warehouse_ids)

    ord_conds = []
    if wh_ids is not None:
        ord_conds.append(T.orders.c.warehouse_id.in_(wh_ids) if wh_ids else false())
    if p.role == "SHOPKEEPER":
        ord_conds.append(T.orders.c.shop_id.in_(list(p.shop_ids)) if p.shop_ids else false())
    if date_from is not None:
        ord_conds.append(func.date(T.orders.c.placed_at) >= date_from)
    if date_to is not None:
        ord_conds.append(func.date(T.orders.c.placed_at) <= date_to)

    tiles: list[dict[str, Any]] = []
    if dashboard in ("OPERATIONS", "RETAIL"):
        cnt, total = (await conn.execute(
            select(func.count(), func.coalesce(func.sum(T.orders.c.grand_total), 0)).where(and_(*ord_conds) if ord_conds else text("true"))
        )).one()
        tiles = [
            _tile("orders_count", "Total Orders", cnt, unit="count"),
            _tile("orders_value", "Order Value", total, unit="INR"),
        ]
    elif dashboard == "FINANCE":
        inv_conds = []
        if wh_ids is not None:
            inv_conds.append(T.invoices.c.warehouse_id.in_(wh_ids) if wh_ids else false())
        if p.role == "SHOPKEEPER":
            inv_conds.append(T.invoices.c.shop_id.in_(list(p.shop_ids)) if p.shop_ids else false())
        if date_from is not None:
            inv_conds.append(T.invoices.c.invoice_date >= date_from)
        if date_to is not None:
            inv_conds.append(T.invoices.c.invoice_date <= date_to)
        inv_cnt, inv_total = (await conn.execute(
            select(func.count(), func.coalesce(func.sum(T.invoices.c.grand_total), 0)).where(and_(*inv_conds) if inv_conds else text("true"))
        )).one()
        pay_conds = [T.payments.c.status == "CONFIRMED"]
        if p.role == "SHOPKEEPER":
            pay_conds.append(T.payments.c.shop_id.in_(list(p.shop_ids)) if p.shop_ids else false())
        pay_total = (await conn.execute(select(func.coalesce(func.sum(T.payments.c.amount), 0)).where(and_(*pay_conds)))).scalar_one()
        tiles = [
            _tile("invoices_count", "Invoices", inv_cnt, unit="count"),
            _tile("invoiced_amount", "Invoiced Amount", inv_total, unit="INR"),
            _tile("payments_confirmed", "Confirmed Payments", pay_total, unit="INR"),
        ]
    elif dashboard == "INVENTORY":
        sb_conds = []
        if wh_ids is not None:
            sb_conds.append(T.stock_balances.c.warehouse_id.in_(wh_ids) if wh_ids else false())
        on_hand, reserved, quarantined = (await conn.execute(
            select(
                func.coalesce(func.sum(T.stock_balances.c.qty_on_hand), 0),
                func.coalesce(func.sum(T.stock_balances.c.qty_reserved), 0),
                func.coalesce(func.sum(T.stock_balances.c.qty_quarantined), 0),
            ).where(and_(*sb_conds) if sb_conds else text("true"))
        )).one()
        tiles = [
            _tile("on_hand_units", "On-Hand Units", on_hand, unit="units"),
            _tile("reserved_units", "Reserved Units", reserved, unit="units"),
            _tile("quarantined_units", "Quarantined Units", quarantined, unit="units"),
        ]
    else:  # DELIVERY
        trip_conds = []
        if wh_ids is not None:
            trip_conds.append(T.delivery_trips.c.warehouse_id.in_(wh_ids) if wh_ids else false())
        if p.role == "DELIVERY":
            trip_conds.append(T.delivery_trips.c.rider_user_id == p.user_id)
        trips_cnt = (await conn.execute(select(func.count()).select_from(T.delivery_trips).where(and_(*trip_conds) if trip_conds else text("true")))).scalar_one()
        tiles = [_tile("delivery_trips", "Delivery Trips", trips_cnt, unit="count")]

    return {"kind": dashboard, "generatedAt": now, "tiles": tiles, "series": []}


__all__ = [
    "list_audit_logs",
    "get_system_health",
    "organization_profile",
    "upsert_organization",
    "list_branches",
    "upsert_branch",
    "upsert_gst_registration",
    "list_legal_documents",
    "upsert_legal_document",
    "update_tax_and_system_settings",
    "get_client_config",
    "create_export",
    "list_export_jobs",
    "bulk_seed_import",
    "dashboard_metrics",
]
