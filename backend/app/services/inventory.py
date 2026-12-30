"""Stock visibility and control (FR-INV-02/04/05/06/09): summaries, FEFO listing, ledger, adjustments, quarantine, reservations, reorder floors.

All quantities change through `stock.post_movement`. Scope is enforced here, not by the caller: writes outside the caller's warehouses raise
SCOPE_VIOLATION, reads of invisible records raise NOT_FOUND.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import case, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import stock
from app.services.audit import emit_event, write_audit
from app.services.numbering import IST, next_number, today_ist
from app.services.pagination import paginate
from app.services.policy import require_warehouse, warehouse_filter
from app.services.shops import parse_uuid
from app.services.validate import Problems, like_pattern

ADJ, QH, RES = T.stock_adjustments, T.quarantine_holds, T.stock_reservations
B, M, SB, P = T.stock_balances, T.stock_movements, T.stock_batches, T.products
SETTING_ADJUSTMENT_THRESHOLD = "inventory.adjustment_approval_value"  # seeded as NULL (OQ-06): until set, every adjustment needs approval
MAX_RANGE_DAYS = 366
_INCREASE_ONLY, _DECREASE_ONLY = {"FOUND"}, {"DAMAGE", "EXPIRY", "THEFT"}


# ------------------------------------------------------------------------------------------------------------------ helpers
def day_range(date_from: date | None, date_to: date | None, *, path: str = "filter") -> tuple[datetime | None, datetime | None]:
    """[from 00:00 IST, to + 1 day 00:00 IST). Both optional; the span is capped so a report cannot scan the whole ledger by accident."""
    if date_from and date_to and (date_to < date_from or (date_to - date_from).days > MAX_RANGE_DAYS):
        raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.dateTo" if path else "dateTo", "RANGE", f"Use an end date on or after the start date, within {MAX_RANGE_DAYS} days.")])
    lo = datetime.combine(date_from, time.min, IST) if date_from else None
    hi = datetime.combine(date_to + timedelta(days=1), time.min, IST) if date_to else None
    return lo, hi


def visible_warehouse(p, raw: str | None, path: str) -> uuid.UUID | None:
    """A warehouse filter given by the caller must be one they can see; otherwise it does not exist for them."""
    if raw is None:
        return None
    wid = parse_uuid(raw, path)
    if not p.can_see_warehouse(wid):
        raise DomainError("NOT_FOUND")
    return wid


async def _batch(conn, batch_id: uuid.UUID) -> Any:
    row = (await conn.execute(select(SB).where(SB.c.id == batch_id))).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    return row


async def active_warehouse(conn, wid: uuid.UUID) -> None:
    status = (await conn.execute(select(T.warehouses.c.status).where(T.warehouses.c.id == wid))).scalar_one_or_none()
    if status is None:
        raise DomainError("NOT_FOUND")
    if status != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("warehouseId", "WAREHOUSE_NOT_ACTIVE", "This warehouse is not active.")])


async def _setting_decimal(conn, key: str) -> Decimal | None:
    v = (await conn.execute(select(T.system_settings.c.value).where(T.system_settings.c.key == key))).scalar_one_or_none()
    return None if v in (None, "") else Decimal(str(v))


# --------------------------------------------------------------------------------------------------------------- stock views
async def summary(ctx: RequestContext, *, warehouseId: str, search: str | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    wid = parse_uuid(warehouseId, "warehouseId")
    require_warehouse(p, wid, read=True)
    near_days = (await conn.execute(select(T.warehouse_policies.c.near_expiry_days).where(T.warehouse_policies.c.warehouse_id == wid))).scalar_one_or_none() or 0
    horizon = today_ist() + timedelta(days=near_days)
    avail = B.c.qty_on_hand - B.c.qty_reserved - B.c.qty_quarantined
    q = (select(P.c.id.label("id"), P.c.name.label("name"), func.sum(B.c.qty_on_hand).label("on_hand"), func.sum(B.c.qty_reserved).label("reserved"),
                func.sum(B.c.qty_quarantined).label("quarantined"), func.sum(avail).label("available"),
                func.coalesce(func.sum(case((SB.c.expiry_date <= horizon, avail), else_=0)), 0).label("near_expiry_qty"))
         .select_from(B.join(P, P.c.id == B.c.product_id).join(SB, SB.c.id == B.c.batch_id))
         .where(B.c.warehouse_id == wid).group_by(P.c.id, P.c.name).having(func.sum(B.c.qty_on_hand) > 0))
    if search and search.strip():
        if len(search.strip()) > 100:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("search", "LENGTH", "Use at most 100 characters.")])
        q = q.where(func.lower(P.c.name).like(like_pattern(search.strip()), escape="\\"))
    return await paginate(conn, q, [P.c.name, P.c.id], lambda r: {"productId": r["id"], "onHand": r["on_hand"], "reserved": r["reserved"], "quarantined": r["quarantined"],
                                                                  "available": r["available"], "nearExpiryQty": r["near_expiry_qty"]}, first=first, after=after)


async def batches_fefo(ctx: RequestContext, *, warehouseId: str, productId: str) -> list[dict[str, Any]]:
    """Eligible batches, earliest expiry first, then first received date, then batch id (FR-INV-03). Excluded: expired batches, batches with less remaining
    shelf life than the product's minimum dispatch shelf life, and batches with nothing available (quarantined and reserved units never count)."""
    p, conn = ctx.principal, ctx.tx
    wid, pid = parse_uuid(warehouseId, "warehouseId"), parse_uuid(productId, "productId")
    require_warehouse(p, wid, read=True)
    today = today_ist()
    min_days = (await conn.execute(select(P.c.min_dispatch_shelf_life_days).where(P.c.id == pid))).scalar_one_or_none()
    if min_days is None:
        raise DomainError("NOT_FOUND")
    rows = (await conn.execute(
        select(B).join(SB, SB.c.id == B.c.batch_id)
        .where(B.c.warehouse_id == wid, B.c.product_id == pid, SB.c.expiry_date > today, SB.c.expiry_date >= today + timedelta(days=min_days),
               B.c.qty_on_hand - B.c.qty_reserved - B.c.qty_quarantined > 0)
        .order_by(SB.c.expiry_date, SB.c.first_received_on, SB.c.id))).mappings().all()
    return [stock.balance_record(r) for r in rows]


async def list_movements(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(M)
    wid = visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(M.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, M.c.warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("productId"):
        q = q.where(M.c.product_id == parse_uuid(f["productId"], "filter.productId"))
    if f.get("ids"):
        q = q.where(M.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(M.c.movement_type.in_(f["statuses"]))  # the shared filter has no movement-type field; `statuses` carries it here
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(M.c.created_at >= lo)
    if hi:
        q = q.where(M.c.created_at < hi)
    return await paginate(ctx.tx, q, [M.c.created_at, M.c.id], to_gql, first=first, after=after)


# ------------------------------------------------------------------------------------------------------------------ adjustments
async def create_adjustment(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    qty = pr.integer(input.get("quantity"), "input.quantity", 1, 1_000_000, required=True)
    note = pr.text(input.get("note"), "input.note", maxlen=500)
    direction, reason = input["direction"], input["reasonCode"]
    if reason in _INCREASE_ONLY and direction != "INCREASE":
        pr.add("input.direction", "REASON_MISMATCH", f"{reason} can only increase stock.")
    if reason in _DECREASE_ONLY and direction != "DECREASE":
        pr.add("input.direction", "REASON_MISMATCH", f"{reason} can only decrease stock.")
    if reason == "OTHER" and not note:
        pr.add("input.note", "REQUIRED", "Explain the adjustment when the reason is OTHER.")
    pr.raise_if_any()
    wid, bid = parse_uuid(input["warehouseId"], "input.warehouseId"), parse_uuid(input["batchId"], "input.batchId")
    require_warehouse(p, wid)
    await active_warehouse(conn, wid)
    batch = await _batch(conn, bid)
    if direction == "DECREASE":
        bal = (await conn.execute(select(B).where(B.c.warehouse_id == wid, B.c.batch_id == bid))).mappings().first()
        if bal is None or stock.available(bal) < qty:
            raise DomainError("INSUFFICIENT_STOCK", details={"available": stock.available(bal) if bal else 0})
    price = batch["mrp"] or (await conn.execute(select(P.c.mrp).where(P.c.id == batch["product_id"]))).scalar_one()
    value = (price * qty).quantize(Decimal("0.01"))
    threshold = await _setting_decimal(conn, SETTING_ADJUSTMENT_THRESHOLD)
    immediate = threshold is not None and value <= threshold  # no threshold configured (OQ-06): every adjustment waits for approval
    code = (await conn.execute(select(T.warehouses.c.code).where(T.warehouses.c.id == wid))).scalar_one()
    number = await next_number(conn, "ADJUSTMENT", prefix=f"ADJ-{code}-", warehouse_id=wid)
    aid = (await conn.execute(ADJ.insert().values(adjustment_number=number, warehouse_id=wid, batch_id=bid, product_id=batch["product_id"], direction=direction, quantity=qty,
                                                  reason_code=reason, note=note, status="PENDING_APPROVAL", requested_by=p.user_id).returning(ADJ.c.id))).scalar_one()
    await write_audit(conn, ctx, action="stock_adjustment.create", entity_type="stock_adjustment", entity_id=aid, warehouse_id=wid,
                      after={"number": number, "direction": direction, "quantity": qty, "reasonCode": reason, "value": value, "autoPosted": immediate})
    if immediate:
        await post_adjustment(ctx, (await conn.execute(select(ADJ).where(ADJ.c.id == aid))).mappings().one(), approver=None)
    return to_gql((await conn.execute(select(ADJ).where(ADJ.c.id == aid))).mappings().one())


async def post_adjustment(ctx: RequestContext, adj: Any, *, approver: uuid.UUID | None) -> None:
    conn = ctx.tx
    delta = adj["quantity"] if adj["direction"] == "INCREASE" else -adj["quantity"]
    mv = await stock.post_movement(conn, ctx, warehouse_id=adj["warehouse_id"], batch_id=adj["batch_id"], product_id=adj["product_id"],
                                   movement_type="ADJUSTMENT_IN" if delta > 0 else "ADJUSTMENT_OUT", on_hand=delta, reference_type="stock_adjustment",
                                   reference_id=adj["id"], reason_code=adj["reason_code"])
    values: dict[str, Any] = {"status": "POSTED", "posted_movement_id": mv["id"]}
    if approver is not None:
        values.update(approved_by=approver, approved_at=datetime.now(IST))
    await conn.execute(update(ADJ).where(ADJ.c.id == adj["id"]).values(**values))
    await write_audit(conn, ctx, action="stock_adjustment.post", entity_type="stock_adjustment", entity_id=adj["id"], warehouse_id=adj["warehouse_id"],
                      before={"status": adj["status"]}, after={"status": "POSTED", "qtyDelta": delta, "movementId": mv["id"], "onHandAfter": mv["on_hand_after"]})
    await emit_event(conn, ctx, aggregate_type="stock_adjustment", aggregate_id=adj["id"], event_type="StockAdjusted",
                     data={"adjustmentId": adj["id"], "warehouseId": adj["warehouse_id"], "batchId": adj["batch_id"], "qtyDelta": delta, "reasonCode": adj["reason_code"]})


async def decide_adjustment(ctx: RequestContext, *, adjustmentId: str, decision: str, reason: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    adj = (await conn.execute(select(ADJ).where(ADJ.c.id == parse_uuid(adjustmentId, "adjustmentId")).with_for_update())).mappings().first()
    if adj is None or not p.can_see_warehouse(adj["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    target = "POSTED" if decision == "APPROVE" else "REJECTED"
    if adj["status"] == target and adj["approved_by"] == p.user_id:
        return to_gql(adj)  # the same decision by the same approver again changes nothing
    if adj["status"] != "PENDING_APPROVAL":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": adj["status"], "to": target})
    if adj["requested_by"] == p.user_id:
        raise DomainError("SEPARATION_OF_DUTIES")
    why = (reason or "").strip() or None
    if decision == "REJECT":
        if not why:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("reason", "REQUIRED", "Give a reason for rejecting.")])
        await conn.execute(update(ADJ).where(ADJ.c.id == adj["id"]).values(status="REJECTED", approved_by=p.user_id, approved_at=datetime.now(IST)))
        await write_audit(conn, ctx, action="stock_adjustment.reject", entity_type="stock_adjustment", entity_id=adj["id"], warehouse_id=adj["warehouse_id"],
                          before={"status": "PENDING_APPROVAL"}, after={"status": "REJECTED"}, reason=why)
    else:
        await post_adjustment(ctx, adj, approver=p.user_id)
    return to_gql((await conn.execute(select(ADJ).where(ADJ.c.id == adj["id"]))).mappings().one())


# ------------------------------------------------------------------------------------------------------------------- quarantine
async def quarantine(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    qty = pr.integer(input.get("quantity"), "input.quantity", 1, 1_000_000, required=True)
    note = pr.text(input.get("note"), "input.note", maxlen=500)
    pr.raise_if_any()
    wid, bid = parse_uuid(input["warehouseId"], "input.warehouseId"), parse_uuid(input["batchId"], "input.batchId")
    require_warehouse(p, wid)
    batch = await _batch(conn, bid)
    bal = await stock.lock_balance(conn, wid, bid, batch["product_id"], create=False)
    if bal is None or stock.available(bal) < qty:
        raise DomainError("INSUFFICIENT_STOCK", details={"available": stock.available(bal) if bal else 0})
    hid = (await conn.execute(QH.insert().values(warehouse_id=wid, batch_id=bid, quantity=qty, reason=input["reason"], placed_by=p.user_id, note=note).returning(QH.c.id))).scalar_one()
    await stock.post_movement(conn, ctx, warehouse_id=wid, batch_id=bid, product_id=batch["product_id"], movement_type="QUARANTINE", quarantined=qty,
                              reference_type="quarantine_hold", reference_id=hid, reason_code=input["reason"])
    await write_audit(conn, ctx, action="quarantine.place", entity_type="quarantine_hold", entity_id=hid, warehouse_id=wid,
                      after={"batchId": bid, "quantity": qty, "reason": input["reason"]}, reason=note)
    await emit_event(conn, ctx, aggregate_type="quarantine_hold", aggregate_id=hid, event_type="StockQuarantined",
                     data={"holdId": hid, "warehouseId": wid, "batchId": bid, "quantity": qty, "reason": input["reason"]})
    return to_gql((await conn.execute(select(QH).where(QH.c.id == hid))).mappings().one())


async def release_quarantine(ctx: RequestContext, *, holdId: str, outcome: str, note: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    hold = (await conn.execute(select(QH).where(QH.c.id == parse_uuid(holdId, "holdId")).with_for_update())).mappings().first()
    if hold is None or not p.can_see_warehouse(hold["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    if hold["status"] != "ACTIVE":
        if hold["outcome"] == outcome:
            return to_gql(hold)  # a repeat of the same decision
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": hold["status"], "to": outcome})
    pr = Problems()
    why = pr.text(note, "note", maxlen=500, required=outcome != "RELEASE")
    pr.raise_if_any()
    batch = await _batch(conn, hold["batch_id"])
    qty, ref = hold["quantity"], dict(warehouse_id=hold["warehouse_id"], batch_id=hold["batch_id"], product_id=batch["product_id"], reference_type="quarantine_hold", reference_id=hold["id"])
    if outcome == "RELEASE":
        if batch["expiry_date"] <= today_ist():
            raise DomainError("BATCH_EXPIRED", details={"expiryDate": batch["expiry_date"].isoformat()})
        await stock.post_movement(conn, ctx, movement_type="RELEASE_QUARANTINE", quarantined=-qty, reason_code="RELEASE", **ref)
        status = "RELEASED"
    else:  # DESTROY or RETURN_TO_SUPPLIER: the units leave the warehouse
        await stock.post_movement(conn, ctx, movement_type="WRITE_OFF", on_hand=-qty, quarantined=-qty, reason_code=outcome, **ref)
        status = "DISPOSED"
    await conn.execute(update(QH).where(QH.c.id == hold["id"]).values(status=status, outcome=outcome, closed_by=p.user_id, closed_at=datetime.now(IST),
                                                                       note=why or hold["note"]))
    await write_audit(conn, ctx, action="quarantine.close", entity_type="quarantine_hold", entity_id=hold["id"], warehouse_id=hold["warehouse_id"],
                      before={"status": "ACTIVE"}, after={"status": status, "outcome": outcome, "quantity": qty}, reason=why)
    await emit_event(conn, ctx, aggregate_type="quarantine_hold", aggregate_id=hold["id"], event_type="StockQuarantineReleased",
                     data={"holdId": hold["id"], "warehouseId": hold["warehouse_id"], "batchId": hold["batch_id"], "outcome": outcome})
    return to_gql((await conn.execute(select(QH).where(QH.c.id == hold["id"]))).mappings().one())


async def list_holds(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(QH)
    wid = visible_warehouse(p, f.get("warehouseId"), "filter.warehouseId")
    if wid:
        q = q.where(QH.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, QH.c.warehouse_id)) is not None:
        q = q.where(flt)
    if f.get("statuses"):
        q = q.where(QH.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(QH.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if f.get("productId"):
        q = q.where(QH.c.batch_id.in_(select(SB.c.id).where(SB.c.product_id == parse_uuid(f["productId"], "filter.productId"))))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(QH.c.created_at >= lo)
    if hi:
        q = q.where(QH.c.created_at < hi)
    return await paginate(ctx.tx, q, [QH.c.created_at, QH.c.id], to_gql, first=first, after=after)


# ---------------------------------------------------------------------------------------------------------------- reservations
async def release_reservation(ctx: RequestContext, *, reservationId: str, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    why = pr.text(reason, "reason", required=True, maxlen=300)
    pr.raise_if_any()
    res = (await conn.execute(select(RES).where(RES.c.id == parse_uuid(reservationId, "reservationId")).with_for_update())).mappings().first()
    if res is None or not p.can_see_warehouse(res["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    if res["status"] == "RELEASED":
        return to_gql(res)
    if res["status"] != "ACTIVE":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": res["status"], "to": "RELEASED"})
    await stock.post_movement(conn, ctx, warehouse_id=res["warehouse_id"], batch_id=res["batch_id"], product_id=res["product_id"], movement_type="RELEASE_RESERVATION",
                              reserved=-res["quantity"], reference_type="stock_reservation", reference_id=res["id"], reason_code="MANUAL_RELEASE")
    await conn.execute(update(RES).where(RES.c.id == res["id"]).values(status="RELEASED", released_reason=why))
    await write_audit(conn, ctx, action="reservation.release", entity_type="stock_reservation", entity_id=res["id"], warehouse_id=res["warehouse_id"],
                      before={"status": "ACTIVE"}, after={"status": "RELEASED", "quantity": res["quantity"]}, reason=why)
    return to_gql((await conn.execute(select(RES).where(RES.c.id == res["id"]))).mappings().one())


# ------------------------------------------------------------------------------------------------------------------ reorder floors
async def set_floor(ctx: RequestContext, *, warehouseId: str, productId: str, floorQty: int, targetQty: int | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    floor = pr.integer(floorQty, "floorQty", 0, 1_000_000, required=True)
    target = pr.integer(targetQty, "targetQty", 0, 10_000_000)
    if floor is not None and target is not None and target < floor:
        pr.add("targetQty", "BELOW_FLOOR", "The target cannot be lower than the floor.")
    pr.raise_if_any()
    wid, pid = parse_uuid(warehouseId, "warehouseId"), parse_uuid(productId, "productId")
    require_warehouse(p, wid)
    await active_warehouse(conn, wid)
    if (await conn.execute(select(P.c.id).where(P.c.id == pid))).first() is None:
        raise DomainError("NOT_FOUND")
    F = T.reorder_floors
    created = (await conn.execute(pg_insert(F).values(warehouse_id=wid, product_id=pid, floor_qty=floor, target_qty=target)
                                  .on_conflict_do_nothing(index_elements=["warehouse_id", "product_id"]).returning(F.c.id))).first() is not None
    row = (await conn.execute(select(F).where(F.c.warehouse_id == wid, F.c.product_id == pid).with_for_update())).mappings().one()
    after = {"floorQty": floor, "targetQty": target}
    if created:
        await write_audit(conn, ctx, action="reorder_floor.set", entity_type="reorder_floor", entity_id=row["id"], warehouse_id=wid, after=after)
    elif row["floor_qty"] != floor or row["target_qty"] != target:  # the same call again is not a change
        await conn.execute(update(F).where(F.c.id == row["id"]).values(floor_qty=floor, target_qty=target))
        await write_audit(conn, ctx, action="reorder_floor.set", entity_type="reorder_floor", entity_id=row["id"], warehouse_id=wid,
                          before={"floorQty": row["floor_qty"], "targetQty": row["target_qty"]}, after=after)
    return to_gql((await conn.execute(select(F).where(F.c.id == row["id"]))).mappings().one())


async def reorder_status(ctx: RequestContext, *, warehouseId: str, onlyBelowFloor: bool | None) -> list[dict[str, Any]]:
    p, conn = ctx.principal, ctx.tx
    wid = parse_uuid(warehouseId, "warehouseId")
    require_warehouse(p, wid, read=True)
    F = T.reorder_floors
    avail = func.coalesce(select(func.sum(B.c.qty_on_hand - B.c.qty_reserved - B.c.qty_quarantined)).where(B.c.warehouse_id == wid, B.c.product_id == F.c.product_id).scalar_subquery(), 0)
    rows = (await conn.execute(select(F, avail.label("available"), P.c.name).join(P, P.c.id == F.c.product_id).where(F.c.warehouse_id == wid).order_by(P.c.name, F.c.id))).mappings().all()
    out = []
    for r in rows:
        below = r["available"] <= r["floor_qty"]  # FR-INV-09: alert when available <= floor, clears when above
        if onlyBelowFloor and not below:
            continue
        out.append({"floor": to_gql({k: r[k] for k in F.c.keys()}), "productId": r["product_id"], "available": int(r["available"]), "belowFloor": below})
    return out
