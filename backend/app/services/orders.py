"""Orders (FR-ORD-05..09, FR-CRD-03).

Placement is one transaction: quote check, trade access, credit check and exposure reservation, FEFO stock reservation, order, lines, history, events.
An order that cannot be confirmed straight away (credit blocked or stock short) is saved ON_HOLD with an exception for a person to resolve; nothing is reserved
for it. `confirmOrder` reserves the stock and the credit exposure once the exceptions are resolved. Cancelling or amending releases both again.

Statuses used here: PLACED (momentary), CONFIRMED, ON_HOLD, CANCELLED. PICKING and later belong to the pick/pack and delivery slices; until they exist an
order past CONFIRMED cannot be cancelled or amended.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import allocation, credit
from app.services.audit import emit_event, write_audit
from app.services.cart import CI, QL, C, Q, credit_view, delivery_address, open_cart, resolve_shop, serving_warehouse, shortages, snapshot_of, store_quote
from app.services.inventory import day_range, visible_warehouse
from app.services.numbering import next_number
from app.services.pagination import paginate
from app.services.policy import warehouse_filter
from app.services.pricing import PricedLine, fmt, price_items, price_line, totals_of
from app.services.shops import parse_uuid
from app.services.validate import Problems, like_pattern, search_term

ORD, OI, OSH, OE, SCH, P = T.orders, T.order_items, T.order_status_history, T.order_exceptions, T.trade_schemes, T.products
CANCELLABLE = ("PLACED", "CONFIRMED", "ON_HOLD")
MAX_QTY = 100_000


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _dec(value: Any) -> Decimal:
    return Decimal(str(value)) if value not in (None, "") else Decimal("0.00")


async def _history(conn, order_id: uuid.UUID, from_status: str | None, to_status: str, actor: uuid.UUID | None, reason: str | None = None) -> None:
    # clock_timestamp(), not now(): several transitions in one transaction must still sort in the order they happened
    await conn.execute(OSH.insert().values(order_id=order_id, from_status=from_status, to_status=to_status, actor_user_id=actor, reason=reason, created_at=func.clock_timestamp()))


async def open_exception(conn, ctx: RequestContext, order: Any, kind: str, detail: str) -> uuid.UUID:
    eid = (await conn.execute(OE.insert().values(order_id=order["id"], exception_type=kind, status="OPEN", detail=detail, opened_by=ctx.principal.user_id).returning(OE.c.id))).scalar_one()
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=order["id"], event_type="OrderExceptionOpened", data={"orderId": order["id"], "exceptionId": eid, "exceptionType": kind})
    return eid


async def _order_for(ctx: RequestContext, raw: str, *, lock: bool = True) -> Any:
    """An order the caller may act on. Anything else does not exist for them."""
    p, conn = ctx.principal, ctx.tx
    q = select(ORD).where(ORD.c.id == parse_uuid(raw, "orderId"))
    o = (await conn.execute(q.with_for_update() if lock else q)).mappings().first()
    if o is None:
        raise DomainError("NOT_FOUND")
    visible = o["shop_id"] in p.shop_ids if p.role == "SHOPKEEPER" else p.can_see_warehouse(o["warehouse_id"])
    if not visible:
        raise DomainError("NOT_FOUND")
    return o


async def _items(conn, order_id: uuid.UUID, *, live_only: bool = True) -> list[Any]:
    q = select(OI).where(OI.c.order_id == order_id).order_by(OI.c.line_no)
    if live_only:
        q = q.where(OI.c.status != "CANCELLED")
    return list((await conn.execute(q)).mappings().all())


async def _policy_partial(conn, warehouse_id: uuid.UUID) -> bool:
    return bool((await conn.execute(select(T.warehouse_policies.c.allow_partial_fulfilment).where(T.warehouse_policies.c.warehouse_id == warehouse_id))).scalar_one_or_none())


async def _allocate(conn, ctx: RequestContext, order: Any, items: list[Any], *, partial: bool) -> list[dict]:
    """Reserve FEFO stock for every live line. Without `partial` it is all or nothing (a shortage undoes every reservation made here and nothing is allocated).
    Returns the shortages: [{productId, requested, available}]."""
    expires = _now() + await allocation.reservation_timeout(conn, order["warehouse_id"])
    short: list[dict] = []

    async def run() -> None:
        for it in sorted(items, key=lambda i: str(i["product_id"])):  # one fixed locking order for all orders
            need = it["ordered_qty"] + it["bonus_qty"]
            got = await allocation.reserve(conn, ctx, order_item=it, warehouse_id=order["warehouse_id"], quantity=need, expires_at=expires)
            await conn.execute(update(OI).where(OI.c.id == it["id"]).values(allocated_qty=got, status="ALLOCATED" if got == need else "SHORT"))
            if got < need:
                short.append({"productId": str(it["product_id"]), "requested": need, "available": got})
        if short and not partial:
            raise _Shortage

    try:
        async with conn.begin_nested():
            await run()
    except _Shortage:
        # the savepoint is rolled back: no reservation exists and the lines are untouched; mark the short ones for the people resolving the exception
        for s in short:
            await conn.execute(update(OI).where(OI.c.order_id == order["id"], OI.c.product_id == uuid.UUID(s["productId"])).values(status="SHORT"))
    return short


class _Shortage(Exception):
    pass


# ====================================================================================================================== place
def _rows_from_totals(totals) -> list[dict]:
    return [{"product_id": ln.product_id, "quantity": ln.quantity, "bonus_qty": ln.bonus_qty, "unit_price": ln.unit_price, "scheme_id": ln.scheme_id, "discount": ln.discount,
             "taxable": ln.taxable, "tax_rate": ln.tax_rate, "tax": ln.tax, "total": ln.total} for ln in totals.lines]


async def place_order(ctx: RequestContext, *, input: dict, idempotencyKey: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    reason = pr.text(input.get("onBehalfReason"), "input.onBehalfReason", maxlen=300)
    notes = pr.text(input.get("notes"), "input.notes", maxlen=500)
    if p.role == "SHOPKEEPER" and reason:
        pr.add("input.onBehalfReason", "NOT_ALLOWED", "Only staff place orders on behalf of a shop.")
    if p.role != "SHOPKEEPER" and not reason:
        pr.add("input.onBehalfReason", "REQUIRED", "Give the reason for ordering on behalf of the shop.")
    pr.raise_if_any()
    shop = await resolve_shop(ctx, input.get("shopId"), write=True)
    mode = input["paymentMode"]
    quote = (await conn.execute(select(Q).where(Q.c.id == parse_uuid(input["quoteId"], "input.quoteId"), Q.c.shop_id == shop["id"]).with_for_update())).mappings().first()
    if quote is None:
        raise DomainError("NOT_FOUND")
    if quote["status"] == "CONSUMED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": "CONSUMED", "to": "ORDERED"})
    snap = quote["pricing_snapshot"] or {}
    if snap.get("paymentMode") != mode or snap.get("deliveryAddressId") != str(input["deliveryAddressId"]):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.quoteId", "QUOTE_MISMATCH", "The payment mode and address must be the ones this quote was made for.")])
    address = await delivery_address(conn, shop["id"], input["deliveryAddressId"])
    warehouse = await serving_warehouse(conn, shop, address)
    if warehouse["id"] != quote["warehouse_id"]:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.quoteId", "QUOTE_MISMATCH", "The serving warehouse changed; ask for a new quote.")])

    position = await credit.credit_position(conn, shop["id"], lock=mode == "CREDIT")  # locked: two orders for one shop check and reserve one after the other
    info = credit_view(position, mode, quote["grand_total"])
    totals_row = {"subtotal": quote["subtotal"], "discount": quote["discount_total"], "tax": quote["tax_total"], "round_off": quote["round_off"], "grand": quote["grand_total"]}
    quote_id = quote["id"]
    if quote["status"] == "EXPIRED" or quote["expires_at"] <= _now():  # re-price now; the buyer must accept a changed total
        qlines = (await conn.execute(select(QL.c.product_id, QL.c.quantity).where(QL.c.quote_id == quote["id"]))).all()
        fresh = await price_items(conn, warehouse_id=warehouse["id"], intra_state=address["state_code"] == warehouse["state_code"], items=[(r[0], r[1]) for r in qlines], now=_now())
        if fresh.grand != quote["grand_total"] and not input.get("acceptChangedTotals"):
            raise DomainError("QUOTE_EXPIRED", details={"oldGrandTotal": fmt(quote["grand_total"]), "newGrandTotal": fmt(fresh.grand)})
        info = credit_view(position, mode, fresh.grand)
        snap2 = snapshot_of(fresh, payment_mode=mode, address=address, warehouse=warehouse, credit_info=info, short=await shortages(conn, warehouse["id"], fresh))
        await conn.execute(update(Q).where(Q.c.id == quote["id"]).values(status="EXPIRED"))
        quote_id = await store_quote(conn, shop=shop, cart_id=quote["cart_id"], warehouse=warehouse, totals=fresh, snapshot=snap2, credit_info=info, position=position, actor=p.user_id,
                                     status="ACTIVE")
        rows = _rows_from_totals(fresh)
        totals_row = {"subtotal": fresh.subtotal, "discount": fresh.discount, "tax": fresh.tax, "round_off": fresh.round_off, "grand": fresh.grand}
    else:
        qrows = (await conn.execute(select(QL, P.c.sku).join(P, P.c.id == QL.c.product_id).where(QL.c.quote_id == quote["id"]).order_by(P.c.sku, QL.c.product_id))).mappings().all()
        rows = [{"product_id": r["product_id"], "quantity": r["quantity"], "bonus_qty": r["bonus_qty"], "unit_price": r["unit_price"], "scheme_id": r["scheme_id"],
                 "discount": r["discount_amount"], "taxable": r["taxable_value"], "tax_rate": r["tax_rate"], "tax": r["tax_amount"], "total": r["line_total"]} for r in qrows]
    grand = totals_row["grand"]

    number = await next_number(conn, "ORDER", prefix=f"ORD-{warehouse['code']}-", warehouse_id=warehouse["id"])
    address_snapshot = {k: (fmt(v) if isinstance(v, Decimal) else (str(v) if isinstance(v, uuid.UUID) else v)) for k, v in dict(address).items()
                        if k in ("id", "address_type", "line1", "line2", "landmark", "city", "state_code", "pincode", "latitude", "longitude")}
    try:
        oid = (await conn.execute(ORD.insert().values(
            order_number=number, shop_id=shop["id"], placed_by=p.user_id, on_behalf=p.role != "SHOPKEEPER", on_behalf_reason=reason, warehouse_id=warehouse["id"], quote_id=quote_id,
            status="PLACED", payment_mode=mode, subtotal=totals_row["subtotal"], discount_total=totals_row["discount"], tax_total=totals_row["tax"], round_off=totals_row["round_off"],
            grand_total=grand, delivery_address_id=address["id"], delivery_address_snapshot=address_snapshot, placement_key=idempotencyKey, notes=notes).returning(ORD.c.id))).scalar_one()
    except IntegrityError as exc:
        raise DomainError("IDEMPOTENCY_KEY_REUSED", "This key has already placed an order for this shop.") from exc
    for n, r in enumerate(rows, start=1):
        await conn.execute(OI.insert().values(order_id=oid, line_no=n, product_id=r["product_id"], ordered_qty=r["quantity"], bonus_qty=r["bonus_qty"], unit_price=r["unit_price"],
                                              scheme_id=r["scheme_id"], discount_amount=r["discount"], taxable_value=r["taxable"], tax_rate=r["tax_rate"], tax_amount=r["tax"],
                                              line_total=r["total"], status="OPEN"))
    await _history(conn, oid, None, "PLACED", p.user_id, reason)
    order = (await conn.execute(select(ORD).where(ORD.c.id == oid))).mappings().one()
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=oid, event_type="OrderPlaced",
                     data={"orderId": oid, "shopId": shop["id"], "warehouseId": warehouse["id"], "grandTotal": fmt(grand), "paymentMode": mode})

    blocked = info["decision"] in ("NO_TERMS", "CREDIT_HOLD", "LIMIT_EXCEEDED")
    items = await _items(conn, oid)
    short: list[dict] = []
    if blocked:
        await open_exception(conn, ctx, order, "CREDIT_HOLD", f"Credit check: {info['decision']} (available {info['available']}, needed {info['required']}).")
    else:
        short = await _allocate(conn, ctx, order, items, partial=False)
        if short:
            await open_exception(conn, ctx, order, "SHORT_STOCK", "Not enough stock for: " + ", ".join(f"{s['productId']} (need {s['requested']}, have {s['available']})" for s in short))
    exposure = Decimal("0.00")
    status = "ON_HOLD"
    values: dict[str, Any] = {}
    if not blocked and not short:
        status = "CONFIRMED"
        values["confirmed_at"] = _now()
        if mode == "CREDIT":
            exposure = grand
            await credit.adjust_exposure(conn, shop["id"], grand)
    await conn.execute(update(ORD).where(ORD.c.id == oid).values(status=status, credit_check={**info, "exposureReserved": fmt(exposure), "short": short}, **values))
    await _history(conn, oid, "PLACED", status, p.user_id, None if status == "CONFIRMED" else "Waiting for an exception to be resolved")
    if status == "CONFIRMED":
        await emit_event(conn, ctx, aggregate_type="order", aggregate_id=oid, event_type="OrderConfirmed", data={"orderId": oid, "shopId": shop["id"], "warehouseId": warehouse["id"]})
    await conn.execute(update(Q).where(Q.c.id == quote_id).values(status="CONSUMED"))
    if quote["cart_id"]:
        await conn.execute(update(C).where(C.c.id == quote["cart_id"], C.c.status == "OPEN").values(status="CHECKED_OUT"))
    await write_audit(conn, ctx, action="order.place", entity_type="order", entity_id=oid, warehouse_id=warehouse["id"], reason=reason,
                      after={"number": number, "status": status, "grandTotal": grand, "paymentMode": mode, "onBehalf": p.role != "SHOPKEEPER", "creditDecision": info["decision"],
                             "exposureReserved": exposure, "short": short})
    return to_gql((await conn.execute(select(ORD).where(ORD.c.id == oid))).mappings().one())


# ======================================================================================================================= list
async def list_orders(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(ORD)
    if p.role == "SHOPKEEPER":
        q = q.where(ORD.c.shop_id.in_(list(p.shop_ids)) if p.shop_ids else False)
        if f.get("shopId"):
            sid = parse_uuid(f["shopId"], "filter.shopId")
            if sid not in p.shop_ids:
                raise DomainError("NOT_FOUND")
            q = q.where(ORD.c.shop_id == sid)
        if f.get("warehouseId"):
            q = q.where(ORD.c.warehouse_id == parse_uuid(f["warehouseId"], "filter.warehouseId"))
    else:
        wid = visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
        if wid:
            q = q.where(ORD.c.warehouse_id == wid)
        elif (flt := warehouse_filter(p, ORD.c.warehouse_id)) is not None:
            q = q.where(flt)
        if f.get("shopId"):
            q = q.where(ORD.c.shop_id == parse_uuid(f["shopId"], "filter.shopId"))
    if f.get("statuses"):
        q = q.where(ORD.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(ORD.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if term := search_term(f):
        q = q.where(func.lower(ORD.c.order_number).like(like_pattern(term), escape="\\"))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(ORD.c.placed_at >= lo)
    if hi:
        q = q.where(ORD.c.placed_at < hi)
    return await paginate(ctx.tx, q, [ORD.c.placed_at, ORD.c.id], to_gql, first=first, after=after)


# ==================================================================================================================== confirm
async def confirm_order(ctx: RequestContext, *, orderId: str, note: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    if o["status"] == "CONFIRMED":
        return to_gql(o)  # confirming again changes nothing
    if o["status"] not in ("ON_HOLD", "PLACED"):
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "CONFIRMED"})
    pr = Problems()
    why = pr.text(note, "note", maxlen=300)
    pr.raise_if_any()
    exceptions = (await conn.execute(select(OE.c.exception_type, OE.c.status).where(OE.c.order_id == o["id"]))).all()
    open_types = sorted(t for t, s in exceptions if s == "OPEN")
    if open_types:
        raise DomainError("INVALID_STATE_TRANSITION", "Resolve the open exceptions first.", details={"openExceptions": open_types})
    overridden = any(t == "CREDIT_HOLD" for t, _ in exceptions)  # a person looked at the credit block and resolved it
    exposure = Decimal("0.00")
    check = dict(o["credit_check"] or {})
    if o["payment_mode"] == "CREDIT":
        position = await credit.credit_position(conn, o["shop_id"], lock=True)
        info = credit_view(position, "CREDIT", o["grand_total"])
        if info["decision"] != "OK" and not overridden:
            raise DomainError("CREDIT_HOLD" if info["decision"] == "CREDIT_HOLD" else "CREDIT_LIMIT_EXCEEDED", details=info)
        exposure = o["grand_total"]
        check.update({"confirmedPosition": info, "overridden": info["decision"] != "OK"})
    items = await _items(conn, o["id"])
    partial = await _policy_partial(conn, o["warehouse_id"])
    short = await _allocate(conn, ctx, o, items, partial=partial)
    if short and (not partial or all(s["available"] == 0 for s in short) and len(short) == len(items)):
        raise DomainError("INSUFFICIENT_STOCK", details={"short": short})  # nothing can be reserved for this order yet
    if exposure:
        await credit.adjust_exposure(conn, o["shop_id"], exposure)
    check.update({"exposureReserved": fmt(exposure), "short": short})
    await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(status="CONFIRMED", confirmed_at=_now(), credit_check=check))
    await _history(conn, o["id"], o["status"], "CONFIRMED", p.user_id, why)
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="OrderConfirmed", data={"orderId": o["id"], "shopId": o["shop_id"], "warehouseId": o["warehouse_id"]})
    await write_audit(conn, ctx, action="order.confirm", entity_type="order", entity_id=o["id"], warehouse_id=o["warehouse_id"], reason=why,
                      before={"status": o["status"]}, after={"status": "CONFIRMED", "exposureReserved": exposure, "short": short, "creditOverride": check.get("overridden", False)})
    return to_gql((await conn.execute(select(ORD).where(ORD.c.id == o["id"]))).mappings().one())


async def resolve_exception(ctx: RequestContext, *, exceptionId: str, resolution: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    ex = (await conn.execute(select(OE).where(OE.c.id == parse_uuid(exceptionId, "exceptionId")).with_for_update())).mappings().first()
    if ex is None:
        raise DomainError("NOT_FOUND")
    o = await _order_for(ctx, str(ex["order_id"]), lock=False)
    if p.role == "WAREHOUSE" and ex["exception_type"] != "SHORT_STOCK":
        raise DomainError("FORBIDDEN", "Warehouse staff resolve stock shortages only.")
    pr = Problems()
    text = pr.text(resolution, "resolution", required=True, maxlen=500)
    pr.raise_if_any()
    if ex["status"] == "RESOLVED":
        return to_gql(ex)  # resolving twice changes nothing
    await conn.execute(update(OE).where(OE.c.id == ex["id"]).values(status="RESOLVED", resolved_by=p.user_id, resolved_at=_now(), resolution=text))
    await write_audit(conn, ctx, action="order_exception.resolve", entity_type="order_exception", entity_id=ex["id"], warehouse_id=o["warehouse_id"], reason=text,
                      before={"status": "OPEN", "type": ex["exception_type"]}, after={"status": "RESOLVED"})
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="OrderExceptionResolved", data={"orderId": o["id"], "exceptionId": ex["id"]})
    return to_gql((await conn.execute(select(OE).where(OE.c.id == ex["id"]))).mappings().one())


# ===================================================================================================================== cancel
async def _release_order(conn, ctx: RequestContext, o: Any, reason: str) -> int:
    released = 0
    for it in await _items(conn, o["id"], live_only=False):
        released += await allocation.release(conn, ctx, order_item_id=it["id"], quantity=None, reason=reason)
    return released


async def cancel_order(ctx: RequestContext, *, orderId: str, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    pr = Problems()
    why = pr.text(reason, "reason", required=True, maxlen=300, minlen=3)
    pr.raise_if_any()
    if o["status"] == "CANCELLED":
        return to_gql(o)  # cancelling again changes nothing
    picking = o["status"] == "PICKING" and p.role in ("ADMIN", "SUPER_ADMIN")  # once picking has started only an administrator may cancel (FR-ORD-07)
    if o["status"] not in CANCELLABLE and not picking:
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "CANCELLED"})
    released = await _release_order(conn, ctx, o, "ORDER_CANCELLED")
    if picking:
        await conn.execute(update(T.pick_lists).where(T.pick_lists.c.order_id == o["id"], T.pick_lists.c.status.in_(("OPEN", "IN_PROGRESS"))).values(status="CANCELLED"))
    check = dict(o["credit_check"] or {})
    exposure = _dec(check.get("exposureReserved"))
    if exposure:
        await credit.credit_position(conn, o["shop_id"], lock=True)
        await credit.adjust_exposure(conn, o["shop_id"], -exposure)
    check["exposureReserved"] = "0.00"
    await conn.execute(update(OI).where(OI.c.order_id == o["id"]).values(status="CANCELLED", allocated_qty=0))
    await conn.execute(update(OE).where(OE.c.order_id == o["id"], OE.c.status == "OPEN").values(status="RESOLVED", resolved_by=p.user_id, resolved_at=_now(), resolution="ORDER_CANCELLED"))
    await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(status="CANCELLED", cancelled_at=_now(), cancel_reason=why, credit_check=check))
    await _history(conn, o["id"], o["status"], "CANCELLED", p.user_id, why)
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="OrderCancelled", data={"orderId": o["id"], "shopId": o["shop_id"], "reason": why, "cancelledBy": p.user_id})
    await write_audit(conn, ctx, action="order.cancel", entity_type="order", entity_id=o["id"], warehouse_id=o["warehouse_id"], reason=why,
                      before={"status": o["status"]}, after={"status": "CANCELLED", "releasedUnits": released, "exposureReleased": exposure})
    return to_gql((await conn.execute(select(ORD).where(ORD.c.id == o["id"]))).mappings().one())


# ===================================================================================================================== amend
async def amend_order(ctx: RequestContext, *, orderId: str, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId)
    pr = Problems()
    why = pr.text(input.get("reason"), "input.reason", required=True, maxlen=300, minlen=3)
    pr.raise_if_any()
    if o["version"] != input["expectedVersion"]:
        raise DomainError("VERSION_CONFLICT", details={"currentVersion": o["version"]})
    if o["status"] not in CANCELLABLE:
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": o["status"], "to": "AMENDED"})
    items = {i["id"]: i for i in await _items(conn, o["id"], live_only=False)}
    wanted: dict[uuid.UUID, int] = {}
    for k, ln in enumerate(input.get("lines") or []):
        path = f"input.lines[{k}]"
        iid = parse_uuid(ln["orderItemId"], f"{path}.orderItemId")
        qty = pr.integer(ln.get("newQuantity"), f"{path}.newQuantity", 0, MAX_QTY, required=True)
        it = items.get(iid)
        if it is None:
            pr.add(f"{path}.orderItemId", "NOT_ON_ORDER", "This line is not on the order.")
        elif iid in wanted:
            pr.add(f"{path}.orderItemId", "DUPLICATE", "Each line can appear once.")
        elif it["status"] == "CANCELLED":
            pr.add(f"{path}.orderItemId", "LINE_CANCELLED", "This line was already removed.")
        elif qty is not None and qty > it["ordered_qty"]:
            pr.add(f"{path}.newQuantity", "INCREASE_NOT_ALLOWED", f"An order can only be reduced (now {it['ordered_qty']}); place a new order for more.")
        if qty is not None:
            wanted[iid] = qty
    if not wanted:
        pr.add("input.lines", "REQUIRED", "Say which lines to change.")
    pr.raise_if_any()
    schemes = {r["id"]: r for r in (await conn.execute(select(SCH).where(SCH.c.id.in_([i["scheme_id"] for i in items.values() if i["scheme_id"]])))).mappings().all()}
    changes = {iid: q for iid, q in wanted.items() if q != items[iid]["ordered_qty"]}
    if not changes:
        return to_gql(o)  # nothing would change
    live_after = {iid: (changes.get(iid, it["ordered_qty"])) for iid, it in items.items() if it["status"] != "CANCELLED"}
    if all(q == 0 for q in live_after.values()):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.lines", "ALL_LINES_REMOVED", "Cancel the order instead of removing every line.")])
    released = 0
    for iid, qty in changes.items():
        it = items[iid]
        if qty == 0:
            released += await allocation.release(conn, ctx, order_item_id=iid, quantity=None, reason="ORDER_AMENDED")
            await conn.execute(update(OI).where(OI.c.id == iid).values(status="CANCELLED", allocated_qty=0))
            continue
        priced = price_line(product={"id": it["product_id"], "sku": "", "hsn_code": ""}, quantity=qty, unit_price=it["unit_price"], tax_rate=it["tax_rate"],
                            scheme=schemes.get(it["scheme_id"]), intra_state=True)
        keep = min(it["allocated_qty"], qty + priced.bonus_qty)
        if it["allocated_qty"] > keep:
            released += await allocation.release(conn, ctx, order_item_id=iid, quantity=it["allocated_qty"] - keep, reason="ORDER_AMENDED")
        await conn.execute(update(OI).where(OI.c.id == iid).values(ordered_qty=qty, bonus_qty=priced.bonus_qty, allocated_qty=keep, discount_amount=priced.discount, taxable_value=priced.taxable,
                                                                   tax_amount=priced.tax, line_total=priced.total, scheme_id=priced.scheme_id))
    fresh = {i["id"]: i for i in await _items(conn, o["id"])}
    lines = [PricedLine(product_id=i["product_id"], sku="", hsn_code="", quantity=i["ordered_qty"], unit_price=i["unit_price"], scheme_id=i["scheme_id"], scheme_code=None, bonus_qty=i["bonus_qty"],
                        discount=i["discount_amount"], taxable=i["taxable_value"], tax_rate=i["tax_rate"], tax=i["tax_amount"], total=i["line_total"]) for i in fresh.values()]
    t = totals_of(lines)
    check = dict(o["credit_check"] or {})
    exposure = _dec(check.get("exposureReserved"))
    new_exposure = exposure
    if exposure:
        await credit.credit_position(conn, o["shop_id"], lock=True)
        new_exposure = t.grand
        await credit.adjust_exposure(conn, o["shop_id"], new_exposure - exposure)
        check["exposureReserved"] = fmt(new_exposure)
    await conn.execute(update(ORD).where(ORD.c.id == o["id"]).values(subtotal=t.subtotal, discount_total=t.discount, tax_total=t.tax, round_off=t.round_off, grand_total=t.grand, credit_check=check))
    await _history(conn, o["id"], o["status"], o["status"], p.user_id, f"Amended: {why}")
    await emit_event(conn, ctx, aggregate_type="order", aggregate_id=o["id"], event_type="OrderAmended", data={"orderId": o["id"], "shopId": o["shop_id"], "reason": why})
    await write_audit(conn, ctx, action="order.amend", entity_type="order", entity_id=o["id"], warehouse_id=o["warehouse_id"], reason=why,
                      before={"grandTotal": o["grand_total"], "exposureReserved": exposure}, after={"grandTotal": t.grand, "exposureReserved": new_exposure, "releasedUnits": released,
                                                                                                         "lines": {str(k): v for k, v in changes.items()}})
    return to_gql((await conn.execute(select(ORD).where(ORD.c.id == o["id"]))).mappings().one())


# ==================================================================================================================== reorder
async def reorder(ctx: RequestContext, *, orderId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    o = await _order_for(ctx, orderId, lock=False)
    shop = await resolve_shop(ctx, str(o["shop_id"]), write=True)
    cart = await open_cart(conn, shop["id"], p.user_id, lock=True)
    have = {r["product_id"]: r for r in (await conn.execute(select(CI).where(CI.c.cart_id == cart["id"]))).mappings().all()}
    # Old prices are never reused: only products and quantities are copied; the next quote prices them again. Products that can no longer be sold stay in the
    # cart, so the quote names them instead of silently dropping them.
    for it in await _items(conn, o["id"]):
        cur = have.get(it["product_id"])
        if cur is None:
            if len(have) >= 200:
                raise DomainError("VALIDATION_FAILED", fields=[field_error("orderId", "CART_FULL", "The cart cannot hold more products.")])
            await conn.execute(CI.insert().values(cart_id=cart["id"], product_id=it["product_id"], quantity=min(it["ordered_qty"], MAX_QTY)))
            have[it["product_id"]] = {"product_id": it["product_id"]}
        else:
            await conn.execute(update(CI).where(CI.c.id == cur["id"]).values(quantity=min(cur["quantity"] + it["ordered_qty"], MAX_QTY)))
    await conn.execute(update(C).where(C.c.id == cart["id"]).values(updated_at=func.now()))
    return to_gql((await conn.execute(select(C).where(C.c.id == cart["id"]))).mappings().one())
