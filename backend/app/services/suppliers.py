"""Internal supplier records (FR-PRC-01). Suppliers have no login. GSTIN is validated and unique among ACTIVE suppliers; deactivation keeps history."""
from __future__ import annotations

import re
from typing import Any

from sqlalchemy import and_, func, or_, select, text, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import write_audit
from app.services.pagination import paginate
from app.services.shops import clean_email, clean_gstin, clean_pan, clean_phone, parse_uuid
from app.services.validate import Problems, like_pattern, search_term

S = T.suppliers
_CODE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{1,19}$")
_STATE = re.compile(r"^[0-9]{2}$")


async def upsert_supplier(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    conn = ctx.tx
    pr = Problems()
    code = pr.pattern(input.get("code"), "input.code", _CODE, "supplier code (2 to 20 letters, digits, _ -)", required=True, upper=True)
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=200)
    contact = pr.text(input.get("contactName"), "input.contactName", required=True, maxlen=120)
    licence = pr.text(input.get("drugLicenceNo"), "input.drugLicenceNo", maxlen=64)
    line1 = pr.text(input.get("addressLine1"), "input.addressLine1", required=True, maxlen=200)
    city = pr.text(input.get("city"), "input.city", required=True, maxlen=100)
    state = pr.pattern(input.get("stateCode"), "input.stateCode", _STATE, "2-digit GST state code", required=True)
    terms = pr.integer(input.get("paymentTermsDays"), "input.paymentTermsDays", 0, 365)
    pr.raise_if_any()
    gstin_raw = (input.get("gstin") or "").strip()
    if not gstin_raw:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.gstin", "REQUIRED", "A GSTIN is required.")])
    gstin = clean_gstin(gstin_raw, "input.gstin")
    pan = clean_pan(input["pan"], "input.pan", gstin) if (input.get("pan") or "").strip() else None
    phone = clean_phone(input.get("phone"), "input.phone")
    email = clean_email(input.get("email"), "input.email")
    if not phone and not email:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.phone", "CONTACT_REQUIRED", "Give a phone number or an email address.")])

    row = None
    if input.get("id"):
        row = (await conn.execute(select(S).where(S.c.id == parse_uuid(input["id"], "input.id")).with_for_update())).mappings().first()
        if row is None:
            raise DomainError("NOT_FOUND")
        if input.get("expectedVersion") is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.expectedVersion", "REQUIRED", "Give the version you are editing.")])
        if row["version"] != input["expectedVersion"]:
            raise DomainError("VERSION_CONFLICT")
        if row["code"] != code:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.code", "IMMUTABLE", "The supplier code cannot be changed.")])
    status = input.get("status") or (row["status"] if row else "ACTIVE")
    values = {"name": name, "gstin": gstin, "pan": pan, "drug_licence_no": licence, "contact_name": contact, "phone": phone, "email": email, "address_line1": line1,
              "city": city, "state_code": state, "payment_terms_days": terms if terms is not None else (row["payment_terms_days"] if row else 0),
              "status": status}

    await conn.execute(text("SELECT pg_advisory_xact_lock(hashtext(:k))"), {"k": f"supplier-gstin:{gstin}"})
    if status == "ACTIVE" and (await conn.execute(select(S.c.id).where(and_(S.c.gstin == gstin, S.c.status == "ACTIVE", *([S.c.id != row["id"]] if row else []))).limit(1))).first():
        raise DomainError("DUPLICATE", fields=[field_error("input.gstin", "DUPLICATE", "An active supplier already uses this GSTIN.")])

    if row is None:
        if (await conn.execute(select(S.c.id).where(S.c.code == code))).first():
            raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "A supplier with this code already exists.")])
        try:
            sid = (await conn.execute(S.insert().values(code=code, **values).returning(S.c.id))).scalar_one()
        except IntegrityError as exc:
            raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "A supplier with this code already exists.")]) from exc
        await write_audit(conn, ctx, action="supplier.create", entity_type="supplier", entity_id=sid, after={"code": code, "name": name, "gstin": gstin, "status": status})
        return to_gql((await conn.execute(select(S).where(S.c.id == sid))).mappings().one())

    diff = {k: v for k, v in values.items() if row[k] != v}
    if not diff:
        return to_gql(row)
    await conn.execute(update(S).where(S.c.id == row["id"]).values(**diff))
    await write_audit(conn, ctx, action="supplier.update", entity_type="supplier", entity_id=row["id"], before={k: row[k] for k in diff}, after=diff,
                      reason="status change" if "status" in diff else None)
    return to_gql((await conn.execute(select(S).where(S.c.id == row["id"]))).mappings().one())


async def list_suppliers(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(S)
    if p.role == "WAREHOUSE":  # warehouse staff read the suppliers they can order from; inactive and blocked ones stay hidden
        q = q.where(S.c.status == "ACTIVE")
    elif f.get("statuses"):
        q = q.where(S.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(S.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    term = search_term(f)
    if term:
        like = like_pattern(term)
        q = q.where(or_(func.lower(S.c.name).like(like, escape="\\"), func.lower(S.c.code).like(like, escape="\\"), func.lower(func.coalesce(S.c.gstin, "")).like(like, escape="\\")))
    return await paginate(ctx.tx, q, [S.c.name, S.c.id], to_gql, first=first, after=after)
