"""Challan returns (pre-invoice) and sales returns (post-invoice) (FR-RET-01..03)."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import and_, func, insert, or_, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import stock
from app.services.audit import emit_event, write_audit
from app.services.numbering import next_number, today_ist
from app.services.pagination import paginate
from app.services.policy import warehouse_filter
from app.services.shops import own_shop, parse_uuid, shop_scope_clause
from app.services.validate import like_pattern, search_term

SR, SRI, CR, CRI, CN = T.sales_returns, T.sales_return_items, T.challan_returns, T.challan_return_items, T.credit_notes
ALLOWED_REASONS = ("DAMAGED", "EXPIRED", "WRONG_ITEM", "QUALITY", "SHORT_SHELF_LIFE", "NOT_ORDERED", "OTHER")
ALLOWED_DISPOSITIONS = ("RESTOCK", "QUARANTINE", "WRITE_OFF", "RETURN_TO_SUPPLIER")
RETURN_WINDOW_DAYS = 7


async def list_sales_returns(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    conds = []
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        conds.append(SR.c.shop_id == shop["id"])
    else:
        wf = warehouse_filter(p, SR.c.warehouse_id)
        if wf is not None:
            conds.append(wf)

    f = filter or {}
    if f.get("statuses"):
        conds.append(SR.c.status.in_(f["statuses"]))
    if f.get("search"):
        pat = like_pattern(search_term(f["search"], "filter.search"))
        conds.append(or_(SR.c.return_number.ilike(pat, escape="\\"), SR.c.reason_code.ilike(pat, escape="\\")))

    q = select(SR).where(and_(*conds)) if conds else select(SR)
    return await paginate(conn, q, [SR.c.created_at, SR.c.id], to_gql, first=first, after=after, descending=True)


async def list_challan_returns(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    conds = []
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        conds.append(CR.c.shop_id == shop["id"])
    else:
        wf = warehouse_filter(p, CR.c.warehouse_id)
        if wf is not None:
            conds.append(wf)

    f = filter or {}
    if f.get("statuses"):
        conds.append(CR.c.status.in_(f["statuses"]))
    if f.get("search"):
        pat = like_pattern(search_term(f["search"], "filter.search"))
        conds.append(or_(CR.c.return_number.ilike(pat, escape="\\"), CR.c.reason_code.ilike(pat, escape="\\")))

    q = select(CR).where(and_(*conds)) if conds else select(CR)
    return await paginate(conn, q, [CR.c.created_at, CR.c.id], to_gql, first=first, after=after, descending=True)


async def review_sales_return(ctx: RequestContext, *, sales_return_id: str, decision: str, reason: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    srid = parse_uuid(sales_return_id, "salesReturnId")
    row = (await conn.execute(select(SR).where(SR.c.id == srid).with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    if row["status"] != "REQUESTED":
        raise DomainError("INVALID_STATE", "Return request has already been decided.")

    dec = str(decision).upper()
    if dec not in ("APPROVE", "REJECT"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("decision", "INVALID_DECISION", "Decision must be APPROVE or REJECT.")])

    now = datetime.now(timezone.utc)
    next_status = "APPROVED" if dec == "APPROVE" else "REJECTED"
    updated = (await conn.execute(
        update(SR)
        .where(SR.c.id == srid)
        .values(status=next_status, reviewed_by=p.user_id, reviewed_at=now, decision_reason=reason, updated_at=now)
        .returning(SR)
    )).mappings().one()

    await write_audit(conn, ctx, action=f"sales_return.{next_status.lower()}", entity_type="sales_return", entity_id=srid, warehouse_id=row["warehouse_id"], shop_id=row["shop_id"], reason=reason)
    return to_gql(updated)


async def issue_credit_note(ctx: RequestContext, *, sales_return_id: str) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    srid = parse_uuid(sales_return_id, "salesReturnId")
    sr = (await conn.execute(select(SR).where(SR.c.id == srid).with_for_update())).mappings().first()
    if sr is None:
        raise DomainError("NOT_FOUND")

    existing = (await conn.execute(select(CN).where(CN.c.sales_return_id == srid))).mappings().first()
    if existing is not None:
        return to_gql(existing)

    if sr["status"] not in ("APPROVED", "RECEIVED", "INSPECTED"):
        raise DomainError("INVALID_STATE", "Sales return must be approved or inspected before issuing a credit note.")

    inv = (await conn.execute(select(T.invoices).where(T.invoices.c.id == sr["invoice_id"]))).mappings().one()
    sri_rows = (await conn.execute(
        select(T.sales_return_items, T.invoice_lines.c.unit_price, T.invoice_lines.c.cgst_rate, T.invoice_lines.c.sgst_rate, T.invoice_lines.c.igst_rate)
        .select_from(T.sales_return_items.join(T.invoice_lines, T.invoice_lines.c.id == T.sales_return_items.c.invoice_line_id))
        .where(T.sales_return_items.c.sales_return_id == srid)
    )).mappings().all()

    taxable = Decimal("0.00")
    cgst = Decimal("0.00")
    sgst = Decimal("0.00")
    igst = Decimal("0.00")
    for item in sri_rows:
        qty = Decimal(str(item["qty_accepted"] or item["qty_approved"] or item["qty_requested"] or 0))
        line_taxable = (qty * Decimal(str(item["unit_price"]))).quantize(Decimal("0.01"))
        taxable += line_taxable
        cgst += (line_taxable * Decimal(str(item["cgst_rate"])) / Decimal("100")).quantize(Decimal("0.01"))
        sgst += (line_taxable * Decimal(str(item["sgst_rate"])) / Decimal("100")).quantize(Decimal("0.01"))
        igst += (line_taxable * Decimal(str(item["igst_rate"])) / Decimal("100")).quantize(Decimal("0.01"))

    grand_total = (taxable + cgst + sgst + igst).quantize(Decimal("0.01"))
    cn_number = await next_number(conn, "CREDIT_NOTE", prefix="CN/", warehouse_id=sr["warehouse_id"])
    now = datetime.now(timezone.utc)

    cn_row = (await conn.execute(
        insert(CN)
        .values(
            credit_note_number=cn_number,
            sales_return_id=srid,
            invoice_id=sr["invoice_id"],
            shop_id=sr["shop_id"],
            issue_date=today_ist(),
            is_interstate=inv["is_interstate"],
            currency="INR",
            taxable_total=taxable,
            cgst_total=cgst,
            sgst_total=sgst,
            igst_total=igst,
            round_off=Decimal("0.00"),
            grand_total=grand_total,
            reason=sr["reason_code"],
            issued_by=p.user_id,
        )
        .returning(CN)
    )).mappings().one()

    await conn.execute(update(SR).where(SR.c.id == srid).values(status="CREDITED", updated_at=now))

    ca = (await conn.execute(select(T.credit_accounts).where(T.credit_accounts.c.shop_id == sr["shop_id"]).with_for_update())).mappings().first()
    if ca is not None and grand_total > 0:
        new_bal = (Decimal(str(ca["current_balance"])) - grand_total).quantize(Decimal("0.01"))
        await conn.execute(update(T.credit_accounts).where(T.credit_accounts.c.id == ca["id"]).values(current_balance=new_bal, updated_at=now))
        await conn.execute(insert(T.ledger_entries).values(
            shop_id=sr["shop_id"],
            entry_type="CREDIT_NOTE",
            reference_type="CREDIT_NOTE",
            reference_id=cn_row["id"],
            debit=Decimal("0.00"),
            credit=grand_total,
            balance_after=new_bal,
            note=f"Credit Note {cn_number}",
            created_by=p.user_id,
        ))

    await write_audit(conn, ctx, action="credit_note.issue", entity_type="credit_note", entity_id=cn_row["id"], warehouse_id=sr["warehouse_id"], shop_id=sr["shop_id"], after={"creditNoteNumber": cn_number, "grandTotal": str(grand_total)})
    return to_gql(cn_row)


async def list_credit_notes(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    """List GST credit notes scoped by shop (for SHOPKEEPER) or warehouse (for staff)."""
    conn, p = ctx.tx, ctx.principal
    conds = []
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        conds.append(CN.c.shop_id == shop["id"])
        src = CN
    else:
        src = CN.join(T.invoices, T.invoices.c.id == CN.c.invoice_id)
        wf = warehouse_filter(p, T.invoices.c.warehouse_id)
        if wf is not None:
            conds.append(wf)

    f = filter or {}
    if f.get("shopId"):
        conds.append(CN.c.shop_id == parse_uuid(f["shopId"], "filter.shopId"))
    if f.get("search"):
        pat = like_pattern(search_term(f["search"], "filter.search"))
        conds.append(or_(CN.c.credit_note_number.ilike(pat, escape="\\"), CN.c.reason.ilike(pat, escape="\\")))

    q = select(CN).select_from(src).where(and_(*conds)) if conds else select(CN).select_from(src)
    return await paginate(conn, q, [CN.c.created_at, CN.c.id], to_gql, first=first, after=after, descending=True)


def _validate_reason(reason_code: Any) -> str:
    rc = str(reason_code or "").upper()
    if rc not in ALLOWED_REASONS:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.reasonCode", "INVALID_REASON", "Unsupported return reason.")])
    return rc


async def create_challan_return(ctx: RequestContext, *, input: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
    """Create a pre-invoice challan return (FR-RET-01)."""
    conn, p = ctx.tx, ctx.principal
    challan_id = parse_uuid(input.get("challanId"), "input.challanId")
    reason_code = _validate_reason(input.get("reasonCode"))
    raw_items = input.get("items") or []
    if not raw_items:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.items", "EMPTY", "Provide at least one return item.")])

    challan = (await conn.execute(select(T.challans).where(T.challans.c.id == challan_id).with_for_update())).mappings().first()
    if challan is None:
        raise DomainError("NOT_FOUND")
    if p.role == "WAREHOUSE" and not p.can_access_warehouse(challan["warehouse_id"]):
        raise DomainError("FORBIDDEN")

    stop_id: uuid.UUID | None = None
    if input.get("stopId"):
        stop_id = parse_uuid(input.get("stopId"), "input.stopId")
        stop = (await conn.execute(select(T.delivery_stops).where(T.delivery_stops.c.id == stop_id))).mappings().first()
        if stop is None or stop["order_id"] != challan["order_id"]:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.stopId", "INVALID_STOP", "Stop does not belong to this challan.")])
        if p.role == "DELIVERY":
            trip = (await conn.execute(select(T.delivery_trips).where(T.delivery_trips.c.id == stop["trip_id"]))).mappings().first()
            if trip is None or trip["rider_user_id"] != p.user_id:
                raise DomainError("FORBIDDEN")

    cl_rows = (await conn.execute(select(T.challan_lines).where(T.challan_lines.c.challan_id == challan_id))).mappings().all()
    cl_map = {r["id"]: r for r in cl_rows}

    prev_rows = (await conn.execute(
        select(CRI.c.challan_line_id, func.coalesce(func.sum(CRI.c.quantity), 0).label("qty"))
        .select_from(CRI.join(CR, CR.c.id == CRI.c.challan_return_id))
        .where(and_(CR.c.challan_id == challan_id, CR.c.status != "REJECTED"))
        .group_by(CRI.c.challan_line_id)
    )).mappings().all()
    prev_map = {r["challan_line_id"]: int(r["qty"]) for r in prev_rows}

    seen_lines: set[uuid.UUID] = set()
    parsed_items: list[tuple[uuid.UUID, Any, uuid.UUID, int]] = []
    for idx, it in enumerate(raw_items):
        line_id = parse_uuid(it.get("lineId"), f"input.items[{idx}].lineId")
        if line_id in seen_lines:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].lineId", "DUPLICATE", "Duplicate lineId in items.")])
        seen_lines.add(line_id)
        cl = cl_map.get(line_id)
        if cl is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].lineId", "INVALID_LINE", "Line does not belong to challan.")])
        qty = int(it.get("quantity") or 0)
        if qty <= 0 or prev_map.get(line_id, 0) + qty > int(cl["quantity"]):
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].quantity", "INVALID_QTY", "Return quantity exceeds delivered challan quantity.")])
        batch_id = parse_uuid(it["batchId"], f"input.items[{idx}].batchId") if it.get("batchId") else cl["batch_id"]
        parsed_items.append((line_id, cl, batch_id, qty))

    ret_no = await next_number(conn, "CHALLAN_RETURN", prefix="CR/", warehouse_id=challan["warehouse_id"])
    cr = (await conn.execute(
        insert(CR)
        .values(
            return_number=ret_no,
            challan_id=challan_id,
            stop_id=stop_id,
            shop_id=challan["shop_id"],
            warehouse_id=challan["warehouse_id"],
            status="REQUESTED",
            reason_code=reason_code,
            requested_by=p.user_id,
            note=input.get("note"),
        )
        .returning(CR)
    )).mappings().one()

    item_rows = []
    for line_id, cl, batch_id, qty in parsed_items:
        row = (await conn.execute(
            insert(CRI)
            .values(
                challan_return_id=cr["id"],
                challan_line_id=line_id,
                product_id=cl["product_id"],
                batch_id=batch_id,
                quantity=qty,
            )
            .returning(CRI)
        )).mappings().one()
        item_rows.append(to_gql(row))

    await emit_event(conn, ctx, aggregate_type="challan_return", aggregate_id=cr["id"], event_type="ChallanReturnRequested", data={"challanId": challan_id, "shopId": challan["shop_id"]})
    await write_audit(conn, ctx, action="challan_return.create", entity_type="challan_return", entity_id=cr["id"], warehouse_id=challan["warehouse_id"], shop_id=challan["shop_id"], after={"returnNumber": ret_no})
    return to_gql(cr, items=item_rows)


async def create_sales_return(ctx: RequestContext, *, input: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
    """Create a post-invoice sales return within the 7-day return window (FR-RET-02)."""
    conn, p = ctx.tx, ctx.principal
    invoice_id = parse_uuid(input.get("invoiceId"), "input.invoiceId")
    reason_code = _validate_reason(input.get("reasonCode"))
    raw_items = input.get("items") or []
    if not raw_items:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.items", "EMPTY", "Provide at least one return item.")])

    inv = (await conn.execute(select(T.invoices).where(T.invoices.c.id == invoice_id).with_for_update())).mappings().first()
    if inv is None:
        raise DomainError("NOT_FOUND")
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        if inv["shop_id"] != shop["id"]:
            raise DomainError("FORBIDDEN")
    elif not shop_scope_clause(p, T.invoices.c.shop_id) is None:
        # Enforce warehouse/shop scope for ADMIN
        scoped = (await conn.execute(select(T.invoices.c.id).where(and_(T.invoices.c.id == invoice_id, shop_scope_clause(p, T.invoices.c.shop_id))))).first()
        if scoped is None:
            raise DomainError("FORBIDDEN")

    now = datetime.now(timezone.utc)
    eligible_until = inv["created_at"] + timedelta(days=RETURN_WINDOW_DAYS)
    if now > eligible_until:
        raise DomainError("INVALID_STATE", "Return window has expired for this invoice.")

    il_rows = (await conn.execute(select(T.invoice_lines).where(T.invoice_lines.c.invoice_id == invoice_id))).mappings().all()
    il_map = {r["id"]: r for r in il_rows}

    prev_rows = (await conn.execute(
        select(SRI.c.invoice_line_id, func.coalesce(func.sum(SRI.c.requested_qty), 0).label("qty"))
        .select_from(SRI.join(SR, SR.c.id == SRI.c.sales_return_id))
        .where(and_(SR.c.invoice_id == invoice_id, ~SR.c.status.in_(("REJECTED", "CANCELLED"))))
        .group_by(SRI.c.invoice_line_id)
    )).mappings().all()
    prev_map = {r["invoice_line_id"]: int(r["qty"]) for r in prev_rows}

    seen_lines: set[uuid.UUID] = set()
    parsed_items: list[tuple[uuid.UUID, Any, uuid.UUID | None, int]] = []
    for idx, it in enumerate(raw_items):
        line_id = parse_uuid(it.get("lineId"), f"input.items[{idx}].lineId")
        if line_id in seen_lines:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].lineId", "DUPLICATE", "Duplicate lineId in items.")])
        seen_lines.add(line_id)
        il = il_map.get(line_id)
        if il is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].lineId", "INVALID_LINE", "Line does not belong to invoice.")])
        qty = int(it.get("quantity") or 0)
        if qty <= 0 or prev_map.get(line_id, 0) + qty > int(il["quantity"]):
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].quantity", "INVALID_QTY", "Return quantity exceeds invoiced quantity.")])
        batch_id = parse_uuid(it["batchId"], f"input.items[{idx}].batchId") if it.get("batchId") else il["batch_id"]
        parsed_items.append((line_id, il, batch_id, qty))

    ret_no = await next_number(conn, "SALES_RETURN", prefix="SR/", warehouse_id=inv["warehouse_id"])
    sr = (await conn.execute(
        insert(SR)
        .values(
            return_number=ret_no,
            invoice_id=invoice_id,
            shop_id=inv["shop_id"],
            warehouse_id=inv["warehouse_id"],
            status="REQUESTED",
            reason_code=reason_code,
            requested_by=p.user_id,
            eligible_until=eligible_until,
            note=input.get("note"),
        )
        .returning(SR)
    )).mappings().one()

    item_rows = []
    for line_id, il, batch_id, qty in parsed_items:
        row = (await conn.execute(
            insert(SRI)
            .values(
                sales_return_id=sr["id"],
                invoice_line_id=line_id,
                product_id=il["product_id"],
                batch_id=batch_id,
                requested_qty=qty,
            )
            .returning(SRI)
        )).mappings().one()
        item_rows.append(to_gql(row))

    await emit_event(conn, ctx, aggregate_type="sales_return", aggregate_id=sr["id"], event_type="SalesReturnRequested", data={"invoiceId": invoice_id, "shopId": inv["shop_id"]})
    await write_audit(conn, ctx, action="sales_return.create", entity_type="sales_return", entity_id=sr["id"], warehouse_id=inv["warehouse_id"], shop_id=inv["shop_id"], after={"returnNumber": ret_no})
    return to_gql(sr, items=item_rows)


async def create_return_request(ctx: RequestContext, *, input: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
    """Legacy API-00 alias routing to createChallanReturn or createSalesReturn by input.kind (ADR-0107)."""
    kind = str(input.get("kind", "")).upper()
    if kind == "INVOICE":
        if not input.get("invoiceId"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.invoiceId", "REQUIRED", "invoiceId is required for INVOICE returns.")])
        return await create_sales_return(
            ctx,
            input={"invoiceId": input["invoiceId"], "reasonCode": input.get("reasonCode"), "note": input.get("note"), "items": input.get("items") or []},
            idempotency_key=idempotency_key,
        )
    if kind == "CHALLAN":
        if not input.get("challanId"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.challanId", "REQUIRED", "challanId is required for CHALLAN returns.")])
        return await create_challan_return(
            ctx,
            input={"challanId": input["challanId"], "reasonCode": input.get("reasonCode"), "note": input.get("note"), "items": input.get("items") or []},
            idempotency_key=idempotency_key,
        )
    raise DomainError("VALIDATION_FAILED", fields=[field_error("input.kind", "INVALID_KIND", "kind must be CHALLAN or INVOICE.")])


async def disposition_return(ctx: RequestContext, *, input: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
    """Inspect a challan or sales return and post stock restock / quarantine / write-off movements (FR-RET-03)."""
    conn, p = ctx.tx, ctx.principal
    kind = str(input.get("returnKind", "")).upper()
    if kind not in ("CHALLAN", "INVOICE"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.returnKind", "INVALID_KIND", "returnKind must be CHALLAN or INVOICE.")])

    return_id = parse_uuid(input.get("returnId"), "input.returnId")
    raw_items = input.get("items") or []
    if not raw_items:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.items", "EMPTY", "Provide at least one item disposition.")])

    is_challan = kind == "CHALLAN"
    hdr_tbl = CR if is_challan else SR
    item_tbl = CRI if is_challan else SRI
    fk_col = item_tbl.c.challan_return_id if is_challan else item_tbl.c.sales_return_id
    ref_type = "challan_return" if is_challan else "sales_return"

    ret = (await conn.execute(select(hdr_tbl).where(hdr_tbl.c.id == return_id).with_for_update())).mappings().first()
    if ret is None:
        raise DomainError("NOT_FOUND")
    if p.role == "WAREHOUSE" and not p.can_access_warehouse(ret["warehouse_id"]):
        raise DomainError("FORBIDDEN")

    allowed_states = ("REQUESTED", "RECEIVED") if is_challan else ("APPROVED", "RECEIVED")
    if ret["status"] not in allowed_states:
        raise DomainError("INVALID_STATE", f"Return in status {ret['status']} cannot be dispositioned.")

    db_items = list((await conn.execute(select(item_tbl).where(fk_col == return_id).with_for_update())).mappings().all())
    item_map = {r["id"]: r for r in db_items}

    now = datetime.now(timezone.utc)
    total_accepted = 0
    seen_ids: set[uuid.UUID] = set()
    for idx, d in enumerate(raw_items):
        item_id = parse_uuid(d.get("itemId"), f"input.items[{idx}].itemId")
        if item_id in seen_ids:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].itemId", "DUPLICATE", "Duplicate itemId.")])
        seen_ids.add(item_id)
        db_item = item_map.get(item_id)
        if db_item is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].itemId", "INVALID_ITEM", "Item does not belong to this return.")])

        received_qty = int(d.get("receivedQty") or 0)
        accepted_qty = int(d.get("acceptedQty") or 0)
        max_qty = int(db_item["quantity"]) if is_challan else int(db_item["approved_qty"] or db_item["requested_qty"])
        if received_qty < 0 or accepted_qty < 0 or accepted_qty > received_qty or received_qty > max_qty:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].acceptedQty", "INVALID_QTY", "Invalid received/accepted quantities.")])

        disp = str(d.get("disposition") or "RESTOCK").upper()
        if disp not in ALLOWED_DISPOSITIONS:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"input.items[{idx}].disposition", "INVALID_DISPOSITION", "Unsupported disposition.")])

        upd_vals: dict[str, Any] = {"disposition": disp, "inspection_note": d.get("inspectionNote"), "updated_at": now}
        if not is_challan:
            upd_vals["received_qty"] = received_qty
            upd_vals["accepted_qty"] = accepted_qty
        await conn.execute(update(item_tbl).where(item_tbl.c.id == item_id).values(**upd_vals))

        batch_id = db_item["batch_id"]
        if accepted_qty > 0 and batch_id is not None:
            if disp == "RESTOCK":
                await stock.post_movement(
                    conn, ctx, warehouse_id=ret["warehouse_id"], batch_id=batch_id, product_id=db_item["product_id"],
                    movement_type="RETURN_RESTOCK", on_hand=accepted_qty, reference_type=ref_type, reference_id=return_id, reason_code=ret["reason_code"],
                )
            elif disp == "QUARANTINE":
                await stock.post_movement(
                    conn, ctx, warehouse_id=ret["warehouse_id"], batch_id=batch_id, product_id=db_item["product_id"],
                    movement_type="QUARANTINE", on_hand=accepted_qty, quarantined=accepted_qty, reference_type=ref_type, reference_id=return_id, reason_code=ret["reason_code"],
                )
                await conn.execute(insert(T.quarantine_holds).values(
                    warehouse_id=ret["warehouse_id"], batch_id=batch_id, quantity=accepted_qty,
                    reason="RETURN_INSPECTION", placed_by=p.user_id, note=d.get("inspectionNote"),
                ))

        total_accepted += accepted_qty

    hdr_upd: dict[str, Any] = {"status": "INSPECTED", "updated_at": now}
    if is_challan:
        hdr_upd["received_by"] = p.user_id
    else:
        hdr_upd["inspected_by"] = p.user_id
    updated_ret = (await conn.execute(update(hdr_tbl).where(hdr_tbl.c.id == return_id).values(**hdr_upd).returning(hdr_tbl))).mappings().one()
    updated_items = [to_gql(r) for r in (await conn.execute(select(item_tbl).where(fk_col == return_id))).mappings().all()]
    ret_gql = to_gql(updated_ret, items=updated_items)

    await emit_event(conn, ctx, aggregate_type=ref_type, aggregate_id=return_id, event_type="ReturnInspected", data={"returnKind": kind, "acceptedUnits": total_accepted})
    await write_audit(conn, ctx, action=f"{ref_type}.disposition", entity_type=ref_type, entity_id=return_id, warehouse_id=ret["warehouse_id"], shop_id=ret["shop_id"], after={"acceptedUnits": total_accepted})
    return {
        "returnKind": kind,
        "salesReturn": None if is_challan else ret_gql,
        "challanReturn": ret_gql if is_challan else None,
        "acceptedUnits": total_accepted,
    }


__all__ = [
    "list_sales_returns",
    "list_challan_returns",
    "list_credit_notes",
    "create_challan_return",
    "create_sales_return",
    "create_return_request",
    "review_sales_return",
    "disposition_return",
    "issue_credit_note",
]
