"""Purchasing (FR-PRC-02/03/05/06): purchase orders, goods receipts that post stock, receipt discrepancies, purchase report.

Posting a goods receipt creates batches, RECEIPT movements and balances in one transaction with the receipt. Money is Decimal at two places;
tax is computed per line and rounded half-even. Scope: writes outside the caller's warehouses raise SCOPE_VIOLATION, invisible records NOT_FOUND.
"""
from __future__ import annotations

import re
import uuid
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import stock
from app.services.audit import emit_event, write_audit
from app.services.inventory import day_range, visible_warehouse
from app.services.numbering import IST, next_number, today_ist
from app.services.pagination import paginate
from app.services.policy import warehouse_filter
from app.services.shops import parse_uuid
from app.services.validate import Problems, like_pattern, search_term

PO, POI, GR, GRI, RD = T.purchase_orders, T.purchase_order_items, T.goods_receipts, T.goods_receipt_items, T.receipt_discrepancies
SB, SUP, P = T.stock_batches, T.suppliers, T.products
MAX_LINES = 200
MAX_QTY = 1_000_000
MAX_REPORT_ROWS = 1000
_BATCH_NO = re.compile(r"^[A-Z0-9][A-Z0-9/._-]{0,39}$")
_INVOICE_NO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9/._ -]{0,63}$")
CENT = Decimal("0.01")


def _q(d: Decimal) -> Decimal:
    return d.quantize(CENT, rounding=ROUND_HALF_EVEN)


async def _warehouse(conn, wid: uuid.UUID) -> Any:
    w = (await conn.execute(select(T.warehouses.c.id, T.warehouses.c.code, T.warehouses.c.status).where(T.warehouses.c.id == wid))).mappings().first()
    if w is None:
        raise DomainError("NOT_FOUND")
    if w["status"] != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("warehouseId", "WAREHOUSE_NOT_ACTIVE", "This warehouse is not active.")])
    return w


async def _active_supplier(conn, sid: uuid.UUID, path: str) -> Any:
    s = (await conn.execute(select(SUP).where(SUP.c.id == sid))).mappings().first()
    if s is None or s["status"] != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "SUPPLIER_NOT_ACTIVE", "Choose an active supplier.")])
    return s


def _need_write_scope(p, wid: uuid.UUID) -> None:
    if not p.can_see_warehouse(wid):
        raise DomainError("SCOPE_VIOLATION")


# ================================================================================================================ purchase orders
async def create_purchase_order(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    today = today_ist()
    notes = pr.text(input.get("notes"), "input.notes", maxlen=500)
    expected = input.get("expectedDate")
    if expected is not None and expected < today:
        pr.add("input.expectedDate", "IN_PAST", "The expected date cannot be in the past.")
    items_in = input.get("items") or []
    if not 1 <= len(items_in) <= MAX_LINES:
        pr.add("input.items", "COUNT", f"Give 1 to {MAX_LINES} lines.")
    lines, seen = [], set()
    for i, it in enumerate(items_in):
        path = f"input.items[{i}]"
        qty = pr.integer(it.get("orderedQty"), f"{path}.orderedQty", 1, MAX_QTY, required=True)
        cost = pr.money(it.get("unitCost"), f"{path}.unitCost", allow_zero=True)
        try:
            pid, tid = parse_uuid(it["productId"], f"{path}.productId"), parse_uuid(it["taxRateId"], f"{path}.taxRateId")
        except DomainError as exc:
            pr.items.extend(exc.fields or [])
            continue
        if pid in seen:
            pr.add(f"{path}.productId", "DUPLICATE", "A product can appear once on an order.")
        seen.add(pid)
        lines.append((qty, cost, pid, tid, path))
    pr.raise_if_any()
    wid, sid = parse_uuid(input["warehouseId"], "input.warehouseId"), parse_uuid(input["supplierId"], "input.supplierId")
    _need_write_scope(p, wid)
    wh = await _warehouse(conn, wid)
    await _active_supplier(conn, sid, "input.supplierId")
    prods = {r["id"]: r for r in (await conn.execute(select(P.c.id, P.c.status).where(P.c.id.in_(list(seen))))).mappings().all()}
    rates = {r["id"]: r for r in (await conn.execute(select(T.tax_rates).where(T.tax_rates.c.id.in_([t for *_, t, _ in lines])))).mappings().all()}
    subtotal = tax_total = Decimal("0.00")
    rows = []
    for qty, cost, pid, tid, path in lines:
        if pid not in prods or prods[pid]["status"] != "ACTIVE":
            pr.add(f"{path}.productId", "PRODUCT_NOT_ACTIVE", "Only active products can be ordered.")
        rate = rates.get(tid)
        if rate is None or rate["effective_from"] > today or (rate["effective_to"] is not None and rate["effective_to"] < today):
            pr.add(f"{path}.taxRateId", "TAX_RATE_NOT_EFFECTIVE", "Choose a tax rate that is in force today.")
            continue
        line_total = _q(cost * qty)
        subtotal += line_total
        tax_total += _q(line_total * rate["rate"] / Decimal(100))
        rows.append({"product_id": pid, "ordered_qty": qty, "unit_cost": cost, "tax_rate_id": tid, "line_total": line_total})
    pr.raise_if_any()
    status = "PENDING_APPROVAL" if input.get("submitForApproval") else "DRAFT"
    number = await next_number(conn, "PURCHASE_ORDER", prefix=f"PO-{wh['code']}-", warehouse_id=wid)
    po_id = (await conn.execute(PO.insert().values(
        po_number=number, supplier_id=sid, warehouse_id=wid, status=status, expected_date=expected, subtotal=subtotal, tax_total=tax_total, grand_total=subtotal + tax_total,
        notes=notes, created_by=p.user_id).returning(PO.c.id))).scalar_one()
    for r in rows:
        await conn.execute(POI.insert().values(purchase_order_id=po_id, **r))
    await write_audit(conn, ctx, action="purchase_order.create", entity_type="purchase_order", entity_id=po_id, warehouse_id=wid,
                      after={"number": number, "status": status, "supplierId": sid, "lines": len(rows), "grandTotal": subtotal + tax_total})
    return to_gql((await conn.execute(select(PO).where(PO.c.id == po_id))).mappings().one())


async def decide_purchase_order(ctx: RequestContext, *, purchaseOrderId: str, decision: str, reason: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    po = (await conn.execute(select(PO).where(PO.c.id == parse_uuid(purchaseOrderId, "purchaseOrderId")).with_for_update())).mappings().first()
    if po is None or not p.can_see_warehouse(po["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    approve = decision == "APPROVE"
    if (approve and po["status"] == "APPROVED" and po["approved_by"] == p.user_id) or (not approve and po["status"] == "CANCELLED"):
        return to_gql(po)  # the same decision again changes nothing
    if po["status"] not in ("DRAFT", "PENDING_APPROVAL"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": po["status"], "to": "APPROVED" if approve else "CANCELLED"})
    if po["created_by"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES")
    why = (reason or "").strip() or None
    if approve:
        sup = (await conn.execute(select(SUP.c.status).where(SUP.c.id == po["supplier_id"]))).scalar_one()
        if sup != "ACTIVE":
            raise DomainError("VALIDATION_FAILED", fields=[field_error("purchaseOrderId", "SUPPLIER_NOT_ACTIVE", "The supplier of this order is no longer active.")])
        await conn.execute(update(PO).where(PO.c.id == po["id"]).values(status="APPROVED", approved_by=p.user_id, approved_at=datetime.now(IST)))
        await write_audit(conn, ctx, action="purchase_order.approve", entity_type="purchase_order", entity_id=po["id"], warehouse_id=po["warehouse_id"],
                          before={"status": po["status"]}, after={"status": "APPROVED"}, reason=why)
        await emit_event(conn, ctx, aggregate_type="purchase_order", aggregate_id=po["id"], event_type="PurchaseOrderApproved",
                         data={"purchaseOrderId": po["id"], "warehouseId": po["warehouse_id"], "supplierId": po["supplier_id"], "grandTotal": po["grand_total"]})
    else:
        if not why:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("reason", "REQUIRED", "Give a reason for rejecting.")])
        await conn.execute(update(PO).where(PO.c.id == po["id"]).values(status="CANCELLED"))
        await write_audit(conn, ctx, action="purchase_order.reject", entity_type="purchase_order", entity_id=po["id"], warehouse_id=po["warehouse_id"],
                          before={"status": po["status"]}, after={"status": "CANCELLED"}, reason=why)
    return to_gql((await conn.execute(select(PO).where(PO.c.id == po["id"]))).mappings().one())


async def list_purchase_orders(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(PO)
    wid = visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(PO.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, PO.c.warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("statuses"):
        q = q.where(PO.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(PO.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("productId"):
        q = q.where(PO.c.id.in_(select(POI.c.purchase_order_id).where(POI.c.product_id == parse_uuid(f["productId"], "filter.productId"))))
    term = search_term(f)
    if term:
        q = q.where(func.lower(PO.c.po_number).like(like_pattern(term), escape="\\"))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(PO.c.order_date >= lo.date())
    if hi:
        q = q.where(PO.c.order_date < hi.date())
    return await paginate(ctx.tx, q, [PO.c.created_at, PO.c.id], to_gql, first=first, after=after)


# ============================================================================================================== goods receipts
def _line(pr: Problems, raw: dict, path: str, today: date) -> dict[str, Any] | None:
    n0 = len(pr.items)
    batch_no = pr.pattern(raw.get("batchNo"), f"{path}.batchNo", _BATCH_NO, "batch number (letters, digits and / . _ -, up to 40)", required=True, upper=True)
    received = pr.integer(raw.get("receivedQty"), f"{path}.receivedQty", 1, MAX_QTY, required=True)
    accepted = pr.integer(raw.get("acceptedQty"), f"{path}.acceptedQty", 0, MAX_QTY, required=True)
    rejected = pr.integer(raw.get("rejectedQty"), f"{path}.rejectedQty", 0, MAX_QTY, required=True)
    mrp = pr.money(raw.get("mrp"), f"{path}.mrp")
    cost = pr.money(raw.get("unitCost"), f"{path}.unitCost", allow_zero=True)
    note = pr.text(raw.get("note"), f"{path}.note", maxlen=300)
    expiry, mfg = raw.get("expiryDate"), raw.get("manufacturedOn")
    if received is not None and accepted is not None and rejected is not None and accepted + rejected != received:
        pr.add(f"{path}.receivedQty", "QUANTITY_BALANCE", "Accepted plus rejected must equal received.")
    if mrp is not None and cost is not None and mrp < cost:
        pr.add(f"{path}.mrp", "MRP_BELOW_COST", "The MRP cannot be lower than the purchase rate.")
    if expiry is None or expiry <= today:
        pr.add(f"{path}.expiryDate", "EXPIRED", "The batch is already expired or expires today.")
    if mfg is not None and (mfg > today or (expiry is not None and mfg >= expiry)):
        pr.add(f"{path}.manufacturedOn", "DATE_ORDER", "The manufacturing date must be in the past and before the expiry date.")
    if len(pr.items) > n0:
        return None
    try:
        pid = parse_uuid(raw["productId"], f"{path}.productId")
        po_item = parse_uuid(raw["poItemId"], f"{path}.poItemId") if raw.get("poItemId") else None
    except DomainError as exc:
        pr.items.extend(exc.fields or [])
        return None
    return {"path": path, "product_id": pid, "batch_no": batch_no, "received": received, "accepted": accepted, "rejected": rejected, "mrp": mrp, "cost": cost,
            "expiry": expiry, "mfg": mfg, "note": note, "po_item_id": po_item}


async def create_supplier_purchase(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    today = today_ist()
    inv_no = pr.pattern(input.get("supplierInvoiceNo"), "input.supplierInvoiceNo", _INVOICE_NO, "invoice number", required=True)
    inv_date = input.get("supplierInvoiceDate")
    if inv_date is None or inv_date > today or inv_date < today - timedelta(days=366):
        pr.add("input.supplierInvoiceDate", "RANGE", "The invoice date must be within the last year and not in the future.")
    override = pr.text(input.get("shelfLifeOverrideReason"), "input.shelfLifeOverrideReason", maxlen=300, minlen=10)
    raw_lines = input.get("lines") or []
    if not 1 <= len(raw_lines) <= MAX_LINES:
        pr.add("input.lines", "COUNT", f"Give 1 to {MAX_LINES} lines.")
    lines = [ln for i, raw in enumerate(raw_lines) if (ln := _line(pr, raw, f"input.lines[{i}]", today))]
    pr.raise_if_any()
    wid, sid = parse_uuid(input["warehouseId"], "input.warehouseId"), parse_uuid(input["supplierId"], "input.supplierId")
    _need_write_scope(p, wid)
    wh = await _warehouse(conn, wid)
    await _active_supplier(conn, sid, "input.supplierId")
    shelf_days = (await conn.execute(select(T.warehouse_policies.c.min_receipt_shelf_life_days).where(T.warehouse_policies.c.warehouse_id == wid))).scalar_one_or_none() or 0

    # purchase order link: lock the order and its lines so two receipts cannot both fill the same balance
    po = None
    po_items: dict[uuid.UUID, Any] = {}
    if input.get("purchaseOrderId"):
        po = (await conn.execute(select(PO).where(PO.c.id == parse_uuid(input["purchaseOrderId"], "input.purchaseOrderId")).with_for_update())).mappings().first()
        if po is None or not p.can_see_warehouse(po["warehouse_id"]):
            raise DomainError("NOT_FOUND")
        if po["warehouse_id"] != wid or po["supplier_id"] != sid:
            pr.add("input.purchaseOrderId", "MISMATCH", "The order belongs to a different supplier or warehouse.")
        if po["status"] not in ("APPROVED", "PARTIALLY_RECEIVED"):
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": po["status"], "to": "receipt"})
        po_items = {r["id"]: r for r in (await conn.execute(select(POI).where(POI.c.purchase_order_id == po["id"]).with_for_update())).mappings().all()}
        by_product = {r["product_id"]: r for r in po_items.values()}
        for ln in lines:
            item = po_items.get(ln["po_item_id"]) if ln["po_item_id"] else by_product.get(ln["product_id"])
            if item is None or item["product_id"] != ln["product_id"]:
                pr.add(f"{ln['path']}.poItemId", "NOT_ON_ORDER", "This product is not on the purchase order.")
                continue
            ln["po_item"] = item
        per_item: dict[uuid.UUID, int] = {}
        for ln in lines:
            if "po_item" in ln:
                per_item[ln["po_item"]["id"]] = per_item.get(ln["po_item"]["id"], 0) + ln["received"]
        for ln in lines:
            it = ln.get("po_item")
            if it is not None and it["received_qty"] + per_item[it["id"]] > it["ordered_qty"]:
                pr.add(f"{ln['path']}.receivedQty", "EXCEEDS_ORDERED", f"This would receive more than the {it['ordered_qty']} ordered.")
    elif any(ln["po_item_id"] for ln in lines):
        pr.add("input.purchaseOrderId", "REQUIRED", "Give the purchase order when lines refer to order items.")

    seen: set[tuple[uuid.UUID, str]] = set()
    prods = {r["id"]: r for r in (await conn.execute(select(P.c.id, P.c.status).where(P.c.id.in_([ln["product_id"] for ln in lines])))).mappings().all()}
    for ln in lines:
        key = (ln["product_id"], ln["batch_no"])
        if key in seen:
            pr.add(f"{ln['path']}.batchNo", "DUPLICATE", "This batch appears twice on the receipt.")
        seen.add(key)
        if ln["product_id"] not in prods or prods[ln["product_id"]]["status"] != "ACTIVE":
            pr.add(f"{ln['path']}.productId", "PRODUCT_NOT_ACTIVE", "Only active products can be received.")
        if (ln["expiry"] - today).days < shelf_days:
            if override and p.role in ("ADMIN", "SUPER_ADMIN"):
                ln["override"] = override
            else:
                raise DomainError("SHELF_LIFE_TOO_SHORT", details={"path": ln["path"], "minimumDays": shelf_days, "remainingDays": (ln["expiry"] - today).days,
                                                                    "overrideRequiresAdmin": True})
    pr.raise_if_any()

    number = await next_number(conn, "GRN", prefix=f"GRN-{wh['code']}-", warehouse_id=wid)
    try:
        gr_id = (await conn.execute(GR.insert().values(grn_number=number, purchase_order_id=po["id"] if po else None, supplier_id=sid, warehouse_id=wid, supplier_invoice_no=inv_no,
                                                       supplier_invoice_date=inv_date, status="POSTED", received_by=p.user_id, posted_at=datetime.now(IST)).returning(GR.c.id))).scalar_one()
    except IntegrityError as exc:  # uq_goods_receipts_supplier_id_supplier_invoice_no
        raise DomainError("DUPLICATE", fields=[field_error("input.supplierInvoiceNo", "DUPLICATE", "This supplier invoice has already been posted.")]) from exc

    quarantined_units = 0
    for ln in sorted(lines, key=lambda x: (str(x["product_id"]), x["batch_no"])):
        batch = (await conn.execute(select(SB).where(SB.c.product_id == ln["product_id"], SB.c.batch_no == ln["batch_no"]).with_for_update())).mappings().first()
        if batch is None:
            bid = (await conn.execute(SB.insert().values(product_id=ln["product_id"], batch_no=ln["batch_no"], manufactured_on=ln["mfg"], expiry_date=ln["expiry"], mrp=ln["mrp"],
                                                         supplier_id=sid).returning(SB.c.id))).scalar_one()
        else:
            if batch["expiry_date"] != ln["expiry"] or batch["mrp"] != ln["mrp"] or (ln["mfg"] and batch["manufactured_on"] and batch["manufactured_on"] != ln["mfg"]):
                raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{ln['path']}.batchNo", "BATCH_CONFLICT", "This batch number exists with a different expiry date, manufacturing date or MRP.")])
            if batch["supplier_id"] == sid:
                raise DomainError("DUPLICATE", fields=[field_error(f"{ln['path']}.batchNo", "DUPLICATE", "This supplier has already delivered this batch.")])
            bid = batch["id"]
        ln["batch_id"] = bid
        item_id = (await conn.execute(GRI.insert().values(
            goods_receipt_id=gr_id, po_item_id=ln["po_item"]["id"] if "po_item" in ln else None, product_id=ln["product_id"], batch_id=bid, received_qty=ln["received"],
            accepted_qty=ln["accepted"], rejected_qty=ln["rejected"], unit_cost=ln["cost"], note=ln["note"]).returning(GRI.c.id))).scalar_one()
        await stock.post_movement(conn, ctx, warehouse_id=wid, batch_id=bid, product_id=ln["product_id"], movement_type="RECEIPT", on_hand=ln["received"],
                                  reference_type="goods_receipt", reference_id=gr_id, reason_code=ln.get("override") and "SHELF_LIFE_OVERRIDE")
        if ln["rejected"]:  # rejected units are physically here but never saleable: they enter as quarantined stock awaiting return to the supplier (FR-PRC-05)
            hid = (await conn.execute(T.quarantine_holds.insert().values(warehouse_id=wid, batch_id=bid, quantity=ln["rejected"], reason="INSPECTION", placed_by=p.user_id,
                                                                         note=f"Rejected at goods receipt {number}").returning(T.quarantine_holds.c.id))).scalar_one()
            await stock.post_movement(conn, ctx, warehouse_id=wid, batch_id=bid, product_id=ln["product_id"], movement_type="QUARANTINE", quarantined=ln["rejected"],
                                      reference_type="quarantine_hold", reference_id=hid, reason_code="RECEIPT_REJECTED")
            quarantined_units += ln["rejected"]
        ln["item_id"] = item_id
    if po is not None:
        for it_id, extra in per_item.items():
            await conn.execute(update(POI).where(POI.c.id == it_id).values(received_qty=po_items[it_id]["received_qty"] + extra))
        totals = (await conn.execute(select(func.bool_and(POI.c.received_qty >= POI.c.ordered_qty)).where(POI.c.purchase_order_id == po["id"]))).scalar_one()
        await conn.execute(update(PO).where(PO.c.id == po["id"]).values(status="RECEIVED" if totals else "PARTIALLY_RECEIVED"))
    await write_audit(conn, ctx, action="goods_receipt.post", entity_type="goods_receipt", entity_id=gr_id, warehouse_id=wid,
                      after={"number": number, "supplierId": sid, "invoiceNo": inv_no, "lines": len(lines), "receivedUnits": sum(ln["received"] for ln in lines),
                             "quarantinedUnits": quarantined_units, "purchaseOrderId": po["id"] if po else None},
                      reason="; ".join(f"{ln['path']}: shelf-life override: {ln['override']}" for ln in lines if ln.get("override")) or None)
    await emit_event(conn, ctx, aggregate_type="goods_receipt", aggregate_id=gr_id, event_type="GoodsReceiptPosted",
                     data={"goodsReceiptId": gr_id, "warehouseId": wid, "supplierId": sid, "lineCount": len(lines)})
    return to_gql((await conn.execute(select(GR).where(GR.c.id == gr_id))).mappings().one())


async def record_discrepancy(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    qty = pr.integer(input.get("quantity"), "input.quantity", 1, MAX_QTY, required=True)
    note = pr.text(input.get("note"), "input.note", maxlen=500)
    kind = input["discrepancyType"]
    pr.raise_if_any()
    gr = (await conn.execute(select(GR).where(GR.c.id == parse_uuid(input["goodsReceiptId"], "input.goodsReceiptId")).with_for_update())).mappings().first()
    if gr is None or not p.can_see_warehouse(gr["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    if gr["status"] != "POSTED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": gr["status"], "to": "discrepancy"})
    item_id = None
    if input.get("goodsReceiptItemId"):
        item = (await conn.execute(select(GRI).where(GRI.c.id == parse_uuid(input["goodsReceiptItemId"], "input.goodsReceiptItemId"), GRI.c.goods_receipt_id == gr["id"]))).mappings().first()
        if item is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.goodsReceiptItemId", "NOT_ON_RECEIPT", "This line is not on the receipt.")])
        item_id = item["id"]
        if kind in ("DAMAGED", "WRONG_ITEM", "NEAR_EXPIRY") and qty > item["received_qty"]:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.quantity", "EXCEEDS_RECEIVED", f"Only {item['received_qty']} units were received on this line.")])
    elif kind in ("DAMAGED", "WRONG_ITEM", "NEAR_EXPIRY"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.goodsReceiptItemId", "REQUIRED", "Say which line is affected.")])
    rid = (await conn.execute(RD.insert().values(goods_receipt_id=gr["id"], goods_receipt_item_id=item_id, discrepancy_type=kind, quantity=qty, note=note).returning(RD.c.id))).scalar_one()
    await write_audit(conn, ctx, action="receipt_discrepancy.record", entity_type="receipt_discrepancy", entity_id=rid, warehouse_id=gr["warehouse_id"],
                      after={"goodsReceiptId": gr["id"], "type": kind, "quantity": qty}, reason=note)
    await emit_event(conn, ctx, aggregate_type="goods_receipt", aggregate_id=gr["id"], event_type="ReceiptDiscrepancyRecorded",
                     data={"goodsReceiptId": gr["id"], "discrepancyId": rid, "discrepancyType": kind, "quantity": qty})
    return to_gql((await conn.execute(select(RD).where(RD.c.id == rid))).mappings().one())


# ===================================================================================================================== report
async def purchase_report(ctx: RequestContext, *, dateFrom: date, dateTo: date, warehouseId: str | None, supplierId: str | None) -> dict[str, Any]:
    """Spend per supplier and product from POSTED receipts only (FR-PRC-06). Amount = received units x purchase rate, ex tax."""
    p, conn = ctx.principal, ctx.tx
    lo, hi = day_range(dateFrom, dateTo, path="")  # path "" -> error path "dateTo"
    wid = visible_warehouse(p, warehouseId, "warehouseId")
    amount = func.coalesce(func.sum(GRI.c.received_qty * GRI.c.unit_cost), 0)
    q = (select(SUP.c.code.label("supplier_code"), SUP.c.name.label("supplier_name"), P.c.sku, P.c.name.label("product_name"), func.sum(GRI.c.received_qty).label("received"),
                func.sum(GRI.c.accepted_qty).label("accepted"), func.sum(GRI.c.rejected_qty).label("rejected"), amount.label("amount"))
         .select_from(GRI.join(GR, GR.c.id == GRI.c.goods_receipt_id).join(SUP, SUP.c.id == GR.c.supplier_id).join(P, P.c.id == GRI.c.product_id))
         .where(GR.c.status == "POSTED", GR.c.posted_at >= lo, GR.c.posted_at < hi)
         .group_by(SUP.c.code, SUP.c.name, P.c.sku, P.c.name).order_by(SUP.c.name, P.c.name, P.c.sku).limit(MAX_REPORT_ROWS + 1))
    if wid:
        q = q.where(GR.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, GR.c.warehouse_id)) is not None:
        q = q.where(flt)
    if supplierId:
        q = q.where(GR.c.supplier_id == parse_uuid(supplierId, "supplierId"))
    rows = (await conn.execute(q)).mappings().all()
    truncated = len(rows) > MAX_REPORT_ROWS
    cols = [("supplierCode", "Supplier code", "string"), ("supplierName", "Supplier", "string"), ("sku", "SKU", "string"), ("productName", "Product", "string"),
            ("receivedQty", "Received", "integer"), ("acceptedQty", "Accepted", "integer"), ("rejectedQty", "Rejected", "integer"), ("amount", "Amount (INR, ex tax)", "decimal")]
    data = [{"supplierCode": r["supplier_code"], "supplierName": r["supplier_name"], "sku": r["sku"], "productName": r["product_name"], "receivedQty": int(r["received"]),
             "acceptedQty": int(r["accepted"]), "rejectedQty": int(r["rejected"]), "amount": format(_q(Decimal(r["amount"])), "f")} for r in rows[:MAX_REPORT_ROWS]]
    return {"columns": [{"key": k, "label": lbl, "type": t} for k, lbl, t in cols], "rows": data, "generatedAt": datetime.now(IST), "truncated": truncated}
