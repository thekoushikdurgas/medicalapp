"""Delivery challans and GST invoices (FR-FIN-01, FR-FIN-02, FR-FIN-05 for the invoice debit).

A challan lists what is packed, batch by batch, and travels with the goods. An invoice bills what is packed, less any units the shop rejected at the door, and is issued
after packing or after delivery. Both are immutable once issued (the database refuses UPDATE and DELETE) and both are issued once per order: asking again returns the
document that exists.

How an invoice is priced
- Lines come from the packed cartons, one line per order line and batch, in FEFO order. Units packed fill the paid quantity first; any remainder is bonus (free) units.
- Free units are shown as part of the line quantity and as an equal discount, so a line's taxable value is always paid units x price less the scheme discount
  (the table constraint `taxable_value = quantity x unit_price - discount_amount` holds). The scheme's percentage discount is scaled to the paid units billed and the
  paisa remainder goes to the last batch, so the parts always add up.
- GST is taken per line at the rate captured on the order, rounded to the paisa half-up, and split CGST/SGST for a delivery in the warehouse's state, IGST otherwise.
  The total is rounded to the whole rupee and the difference is `round_off`, exactly as the order was priced.
- Posting: the shop's credit account is locked, the invoice total is added to what the shop owes, the order's reserved credit exposure is released, and one ledger debit
  is written with the new balance, all in the invoice's transaction.
"""
from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy import func, insert, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import credit
from app.services.audit import emit_event, write_audit
from app.services.inventory import day_range, visible_warehouse
from app.services.numbering import next_number, today_ist
from app.services.orders import _order_for
from app.services.pagination import paginate
from app.services.policy import require_warehouse, warehouse_filter
from app.services.pricing import CENT, fmt, q2, split_tax
from app.services.shops import parse_uuid
from app.services.validate import like_pattern, search_term

ORD, OI, PK, PI, SB, PR = T.orders, T.order_items, T.packages, T.package_items, T.stock_batches, T.products
CH, CL, INV, IL, IB, LE = T.challans, T.challan_lines, T.invoices, T.invoice_lines, T.invoice_balances, T.ledger_entries
DS, DSI, DT = T.delivery_stops, T.delivery_stop_items, T.delivery_trips
RUPEE = Decimal("1")
INVOICEABLE = ("PACKED", "DISPATCHED", "DELIVERED", "PARTIALLY_DELIVERED")


def _dec(value: Any) -> Decimal:
    try:
        return Decimal(str(value)) if value not in (None, "") else Decimal("0.00")
    except Exception:
        return Decimal("0.00")


async def _packed(conn, order_id: uuid.UUID) -> list[Any]:
    """Units in the order's cartons per order line and batch, with the batch's number and expiry, in FEFO order."""
    q = (select(PI.c.order_item_id, PI.c.batch_id, func.sum(PI.c.quantity).label("quantity"), SB.c.batch_no, SB.c.expiry_date, SB.c.product_id)
         .select_from(PI.join(PK, PK.c.id == PI.c.package_id).join(SB, SB.c.id == PI.c.batch_id))
         .where(PK.c.order_id == order_id).group_by(PI.c.order_item_id, PI.c.batch_id, SB.c.batch_no, SB.c.expiry_date, SB.c.product_id)
         .order_by(PI.c.order_item_id, SB.c.expiry_date, PI.c.batch_id))
    return list((await conn.execute(q)).mappings().all())


async def link_stops(conn, order_id: uuid.UUID, *, challan_id: uuid.UUID | None = None, invoice_id: uuid.UUID | None = None) -> None:
    """A stop for this order on a trip that is still live shows its documents."""
    live = select(DS.c.id).join(DT, DT.c.id == DS.c.trip_id).where(DS.c.order_id == order_id, DT.c.status != "CANCELLED")
    if challan_id:
        await conn.execute(update(DS).where(DS.c.id.in_(live), DS.c.challan_id.is_(None)).values(challan_id=challan_id))
    if invoice_id:
        await conn.execute(update(DS).where(DS.c.id.in_(live), DS.c.invoice_id.is_(None)).values(invoice_id=invoice_id))


async def _warehouse(conn, wid: uuid.UUID) -> Any:
    return (await conn.execute(select(T.warehouses).where(T.warehouses.c.id == wid))).mappings().one()


# ====================================================================================================================== challan
async def generate_challan(ctx: RequestContext, *, orderId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    require_warehouse(p, o["warehouse_id"])
    existing = (await conn.execute(select(CH).where(CH.c.order_id == o["id"]))).mappings().first()
    if existing is not None:
        return to_gql(existing)  # issuing again returns the challan that exists
    if o["status"] != "PACKED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "CHALLAN_ISSUED"})
    lines = await _packed(conn, o["id"])
    if not lines:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("orderId", "NOTHING_PACKED", "The order has no packed items.")])
    wh = await _warehouse(conn, o["warehouse_id"])
    number = await next_number(conn, "CHALLAN", prefix=f"CH-{wh['code']}-", warehouse_id=wh["id"])
    cid = (await conn.execute(insert(CH).values(challan_number=number, order_id=o["id"], shop_id=o["shop_id"], warehouse_id=o["warehouse_id"], issued_by=p.user_id)
                              .returning(CH.c.id))).scalar_one()
    for ln in lines:
        await conn.execute(insert(CL).values(challan_id=cid, order_item_id=ln["order_item_id"], product_id=ln["product_id"], batch_id=ln["batch_id"], batch_no=ln["batch_no"],
                                             expiry_date=ln["expiry_date"], quantity=int(ln["quantity"])))
    await link_stops(conn, o["id"], challan_id=cid)
    await emit_event(conn, ctx, aggregate_type="challan", aggregate_id=cid, event_type="ChallanGenerated",
                     data={"challanId": cid, "orderId": o["id"], "shopId": o["shop_id"], "challanNumber": number})
    await write_audit(conn, ctx, action="challan.issue", entity_type="challan", entity_id=cid, warehouse_id=o["warehouse_id"], shop_id=o["shop_id"],
                      after={"number": number, "orderId": o["id"], "lines": len(lines), "units": sum(int(x["quantity"]) for x in lines)})
    return to_gql((await conn.execute(select(CH).where(CH.c.id == cid))).mappings().one())


# ===================================================================================================================== invoice
def _split_paid(units: list[int], paid: int) -> list[tuple[int, int]]:
    """Share an item's paid units over its batches in order: (paid, bonus) per batch. Paid units are used up first."""
    out, left = [], paid
    for u in units:
        take = min(u, left)
        out.append((take, u - take))
        left -= take
    return out


async def _billable(conn, order_id: uuid.UUID) -> dict[tuple[uuid.UUID, uuid.UUID], int]:
    """Units to bill per (order line, batch): what was packed less what the shop rejected at the door."""
    rejected: dict[tuple[uuid.UUID, uuid.UUID], int] = defaultdict(int)
    for r in (await conn.execute(select(DSI.c.order_item_id, DSI.c.batch_id, func.sum(DSI.c.qty_rejected)).join(DS, DS.c.id == DSI.c.stop_id)
                                 .where(DS.c.order_id == order_id).group_by(DSI.c.order_item_id, DSI.c.batch_id))).all():
        rejected[(r[0], r[1])] = int(r[2] or 0)
    return {(ln["order_item_id"], ln["batch_id"]): int(ln["quantity"]) - rejected.get((ln["order_item_id"], ln["batch_id"]), 0) for ln in await _packed(conn, order_id)}


async def generate_invoice(ctx: RequestContext, *, orderId: str, stopId: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    require_warehouse(p, o["warehouse_id"])
    if stopId is not None:
        stop = (await conn.execute(select(DS.c.id).where(DS.c.id == parse_uuid(stopId, "stopId"), DS.c.order_id == o["id"]))).first()
        if stop is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("stopId", "STOP_NOT_ON_ORDER", "That stop is not for this order.")])
    existing = (await conn.execute(select(INV).where(INV.c.order_id == o["id"]))).mappings().first()
    if existing is not None:
        return to_gql(existing)  # FR-FIN-01 AC2: one invoice per order
    if o["status"] not in INVOICEABLE:
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "INVOICED"})
    wh = await _warehouse(conn, o["warehouse_id"])
    reg = (await conn.execute(select(T.gst_registrations).where(T.gst_registrations.c.id == wh["gst_registration_id"]))).mappings().one()
    shop = (await conn.execute(select(T.shops).where(T.shops.c.id == o["shop_id"]))).mappings().one()
    problems = []
    if not reg["is_active"] or not reg["gstin"]:
        problems.append(field_error("orderId", "SELLER_GSTIN_MISSING", "The warehouse has no active GST registration."))
    if not shop["gstin"]:
        problems.append(field_error("orderId", "BUYER_GSTIN_MISSING", "The shop has no GSTIN on record, so a tax invoice cannot be issued."))
    if problems:
        raise DomainError("VALIDATION_FAILED", fields=problems)
    address = o["delivery_address_snapshot"] or {}
    pos_state = address.get("state_code") or wh["state_code"]
    intra = pos_state == wh["state_code"]
    billable = await _billable(conn, o["id"])
    items = {r["id"]: r for r in (await conn.execute(select(OI).where(OI.c.order_id == o["id"]).order_by(OI.c.line_no))).mappings().all()}
    packed = {(ln["order_item_id"], ln["batch_id"]): ln for ln in await _packed(conn, o["id"])}
    names = {r["id"]: r for r in (await conn.execute(select(PR.c.id, PR.c.name, PR.c.hsn_code).where(PR.c.id.in_({i["product_id"] for i in items.values()})))).mappings().all()}

    rows: list[dict[str, Any]] = []
    for item in items.values():
        batches = [(k[1], u) for k, u in sorted(billable.items(), key=lambda kv: (packed[kv[0]]["expiry_date"], str(kv[0][1]))) if k[0] == item["id"] and u > 0]
        if not batches:
            continue
        total_units = sum(u for _, u in batches)
        paid_total = min(total_units, item["ordered_qty"])
        split = _split_paid([u for _, u in batches], paid_total)
        scheme_discount = q2(item["discount_amount"] * paid_total / item["ordered_qty"]) if item["ordered_qty"] else Decimal("0.00")
        given = Decimal("0.00")
        for idx, ((batch_id, units), (paid_b, bonus_b)) in enumerate(zip(batches, split, strict=True)):
            last = idx == len(batches) - 1
            share = (scheme_discount - given) if last else (q2(scheme_discount * paid_b / paid_total) if paid_total else Decimal("0.00"))
            given += share
            price = item["unit_price"]
            taxable = paid_b * price - share
            tax = q2(taxable * item["tax_rate"] / 100)
            cgst, sgst, igst = split_tax(tax, intra)
            half = (item["tax_rate"] / 2).quantize(CENT, rounding=ROUND_HALF_UP)
            pk = packed[(item["id"], batch_id)]
            rows.append(dict(order_item_id=item["id"], product_id=item["product_id"], batch_id=batch_id, description=names[item["product_id"]]["name"], hsn_code=names[item["product_id"]]["hsn_code"],
                             batch_no=pk["batch_no"], expiry_date=pk["expiry_date"], quantity=units, unit_price=price, discount_amount=bonus_b * price + share, taxable_value=taxable,
                             cgst_rate=half if intra else Decimal("0.00"), sgst_rate=half if intra else Decimal("0.00"), igst_rate=Decimal("0.00") if intra else item["tax_rate"],
                             cgst_amount=cgst, sgst_amount=sgst, igst_amount=igst, line_total=taxable + tax))
    if not rows:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("orderId", "NOTHING_TO_INVOICE", "No units are left to bill for this order.")])
    taxable_total = sum((r["taxable_value"] for r in rows), Decimal("0.00"))
    cgst_total, sgst_total, igst_total = (sum((r[k] for r in rows), Decimal("0.00")) for k in ("cgst_amount", "sgst_amount", "igst_amount"))
    exact = sum((r["line_total"] for r in rows), Decimal("0.00"))
    grand = exact.quantize(RUPEE, rounding=ROUND_HALF_UP).quantize(CENT)
    today = today_ist()

    acct = await credit.credit_position(conn, o["shop_id"], lock=True)  # the credit account is the lock for everything that changes what the shop owes
    mode_days = acct["terms"]["payment_terms_days"] if (o["payment_mode"] == "CREDIT" and acct["terms"]) else 0
    challan = (await conn.execute(select(CH.c.id).where(CH.c.order_id == o["id"]))).scalar_one_or_none()
    seller = {"gstin": reg["gstin"], "stateCode": reg["state_code"], "legalName": reg["legal_name"], "address": reg["address"],
              "warehouse": {"id": str(wh["id"]), "code": wh["code"], "name": wh["name"], "stateCode": wh["state_code"]}}
    buyer = {"shopId": str(shop["id"]), "code": shop["code"], "legalName": shop["legal_name"], "tradeName": shop["trade_name"], "gstin": shop["gstin"], "pan": shop["pan"],
             "phone": shop["phone"], "deliveryAddress": address}
    number = await next_number(conn, "INVOICE", prefix=f"INV-{wh['code']}-", warehouse_id=wh["id"])
    iid = (await conn.execute(insert(INV).values(
        invoice_number=number, order_id=o["id"], challan_id=challan, shop_id=o["shop_id"], warehouse_id=o["warehouse_id"], gst_registration_id=reg["id"], invoice_date=today,
        due_date=today + timedelta(days=mode_days), seller_snapshot=seller, buyer_snapshot=buyer, place_of_supply_state=pos_state, is_interstate=not intra, taxable_total=taxable_total,
        cgst_total=cgst_total, sgst_total=sgst_total, igst_total=igst_total, round_off=grand - exact, grand_total=grand, generated_by=p.user_id).returning(INV.c.id))).scalar_one()
    for n, r in enumerate(rows, start=1):
        await conn.execute(insert(IL).values(invoice_id=iid, line_no=n, **r))
    await conn.execute(insert(IB).values(invoice_id=iid, shop_id=o["shop_id"], invoice_total=grand))

    # the ledger: the shop owes the invoice; credit reserved for the open order is released
    balance = acct["outstanding"] + grand
    await conn.execute(update(T.credit_accounts).where(T.credit_accounts.c.shop_id == o["shop_id"]).values(outstanding_balance=balance))
    if grand > 0:  # a ledger line carries exactly one side; an all-free order owes nothing and posts nothing
        await conn.execute(insert(LE).values(shop_id=o["shop_id"], entry_type="INVOICE", entry_date=today, debit=grand, credit=Decimal("0.00"), balance_after=balance,
                                             reference_type="invoice", reference_id=iid, narration=f"Invoice {number}", created_by=p.user_id))
    check = dict(o["credit_check"] or {})
    reserved = _dec(check.get("exposureReserved"))
    if reserved:
        await credit.adjust_exposure(conn, o["shop_id"], -reserved)
        check["exposureReserved"] = "0.00"
        check["exposureReleasedOnInvoice"] = fmt(reserved)
        await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(credit_check=check))
    await link_stops(conn, o["id"], invoice_id=iid)
    await emit_event(conn, ctx, aggregate_type="invoice", aggregate_id=iid, event_type="InvoiceGenerated",
                     data={"invoiceId": iid, "orderId": o["id"], "shopId": o["shop_id"], "invoiceNumber": number, "grandTotal": grand})
    await write_audit(conn, ctx, action="invoice.issue", entity_type="invoice", entity_id=iid, warehouse_id=o["warehouse_id"], shop_id=o["shop_id"],
                      after={"number": number, "orderId": o["id"], "grandTotal": grand, "taxable": taxable_total, "lines": len(rows), "interstate": not intra, "balanceAfter": balance,
                             "exposureReleased": reserved})
    return to_gql((await conn.execute(select(INV).where(INV.c.id == iid))).mappings().one())


# ================================================================================================================================ lists
def _scoped(ctx: RequestContext, q, table, f: dict):
    """Documents visible to the caller: a shopkeeper's own shops, staff within their warehouses."""
    p = ctx.principal
    if p.role == "SHOPKEEPER":
        q = q.where(table.c.shop_id.in_(list(p.shop_ids)) if p.shop_ids else False)
        if f.get("shopId"):
            sid = parse_uuid(f["shopId"], "filter.shopId")
            if sid not in p.shop_ids:
                raise DomainError("NOT_FOUND")
            q = q.where(table.c.shop_id == sid)
        if f.get("warehouseId"):
            q = q.where(table.c.warehouse_id == parse_uuid(f["warehouseId"], "filter.warehouseId"))
        return q
    wid = visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(table.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, table.c.warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("shopId"):
        q = q.where(table.c.shop_id == parse_uuid(f["shopId"], "filter.shopId"))
    return q


async def list_invoices(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    f = filter or {}
    q = _scoped(ctx, select(INV), INV, f)
    if f.get("ids"):
        q = q.where(INV.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if term := search_term(f):
        q = q.where(func.lower(INV.c.invoice_number).like(like_pattern(term), escape="\\"))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(INV.c.invoice_date >= lo.date())
    if hi:
        q = q.where(INV.c.invoice_date < hi.date())
    return await paginate(ctx.tx, q, [INV.c.invoice_date, INV.c.id], to_gql, first=first, after=after, descending=True)


async def list_challans(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    f = filter or {}
    q = _scoped(ctx, select(CH), CH, f)
    if f.get("ids"):
        q = q.where(CH.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if term := search_term(f):
        q = q.where(func.lower(CH.c.challan_number).like(like_pattern(term), escape="\\"))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(CH.c.created_at >= lo)
    if hi:
        q = q.where(CH.c.created_at < hi)
    return await paginate(ctx.tx, q, [CH.c.created_at, CH.c.id], to_gql, first=first, after=after, descending=True)


async def documents_ready_for_dispatch(conn, order_ids: list[uuid.UUID]) -> dict[uuid.UUID, tuple[uuid.UUID | None, uuid.UUID | None]]:
    """(challan id, invoice id) per order; an order may travel only with one of them (FR-FIN-02)."""
    out: dict[uuid.UUID, list[uuid.UUID | None]] = {oid: [None, None] for oid in order_ids}
    for oid, cid in (await conn.execute(select(CH.c.order_id, CH.c.id).where(CH.c.order_id.in_(order_ids)))).all():
        out[oid][0] = cid
    for oid, iid in (await conn.execute(select(INV.c.order_id, INV.c.id).where(INV.c.order_id.in_(order_ids)))).all():
        out[oid][1] = iid
    return {k: (v[0], v[1]) for k, v in out.items()}
