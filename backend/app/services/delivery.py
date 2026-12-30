"""Delivery trips (FR-DLV-01..03): planning and assigning packed orders to a rider, rider duty and offers, warehouse handover.

Trip statuses used here: PLANNED (no rider yet, "the queue"), OFFERED (waiting for a rider's answer), ASSIGNED, HANDED_OVER. IN_PROGRESS and COMPLETED belong to the
milestone and proof-of-delivery operations. A rider who declines, or lets an offer lapse, sends the trip back to PLANNED. Stock leaves the warehouse at handover:
the reservations of the trip's orders are consumed by DISPATCH movements and the orders become DISPATCHED.
"""
from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import billing, stock
from app.services.audit import emit_event, write_audit
from app.services.auth import get_setting_int
from app.services.inventory import active_warehouse, day_range
from app.services.numbering import next_number, today_ist
from app.services.orders import _history
from app.services.pagination import paginate
from app.services.policy import require_warehouse, warehouse_filter
from app.services.shops import parse_uuid
from app.services.validate import Problems, like_pattern, search_term

DT, DS, DSI, TO, RP, RE = T.delivery_trips, T.delivery_stops, T.delivery_stop_items, T.trip_offers, T.rider_profiles, T.rider_earnings
ORD, OI, RES, PK, PI = T.orders, T.order_items, T.stock_reservations, T.packages, T.package_items
ACTIVE_TRIP = ("OFFERED", "ASSIGNED", "HANDED_OVER", "IN_PROGRESS")
MAX_STOPS = 50
MAX_PLAN_AHEAD_DAYS = 30
DEFAULT_MAX_ACTIVE_TRIPS = 3
DEFAULT_OFFER_MINUTES_MAX = 1440


def _now() -> datetime:
    return datetime.now(timezone.utc)


async def _trip_for(ctx: RequestContext, raw: str, *, lock: bool = True) -> Any:
    """A trip the caller may see. For a rider that is their own; for staff, one in their warehouse scope. Anything else does not exist for them."""
    p = ctx.principal
    q = select(DT).where(DT.c.id == parse_uuid(raw, "tripId"))
    t = (await ctx.tx.execute(q.with_for_update() if lock else q)).mappings().first()
    if t is None:
        raise DomainError("NOT_FOUND")
    if p.role == "DELIVERY":
        if t["rider_user_id"] != p.user_id:
            raise DomainError("TRIP_NOT_ASSIGNED")
    elif not p.can_see_warehouse(t["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    return t


async def _max_active(conn) -> int:
    return await get_setting_int(conn, "delivery.max_active_trips_per_rider", DEFAULT_MAX_ACTIVE_TRIPS)


async def _active_count(conn, rider_id: uuid.UUID, *, excluding: uuid.UUID | None = None) -> int:
    q = select(func.count()).select_from(DT).where(DT.c.rider_user_id == rider_id, DT.c.status.in_(ACTIVE_TRIP))
    if excluding:
        q = q.where(DT.c.id != excluding)
    return int((await conn.execute(q)).scalar_one())


async def _rider(conn, rider_id: uuid.UUID, warehouse_id: uuid.UUID, *, trip_id: uuid.UUID | None = None, path: str = "input.riderUserId") -> Any:
    """A rider who may take a trip from this warehouse right now: verified, on duty, serving the warehouse, below the active-trip limit. The profile row is locked,
    so two assignments for one rider are checked one after the other."""
    user = (await conn.execute(select(T.users.c.id, T.users.c.status, T.roles.c.code).join(T.roles, T.roles.c.id == T.users.c.role_id).where(T.users.c.id == rider_id))).first()
    if user is None or user[2] != "DELIVERY" or user[1] != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "NOT_A_RIDER", "This is not an active delivery rider.")])
    prof = (await conn.execute(select(RP).where(RP.c.user_id == rider_id).with_for_update())).mappings().first()
    if prof is None or prof["verification_status"] != "VERIFIED":
        raise DomainError("RIDER_NOT_VERIFIED")
    problems = Problems()
    if not prof["is_on_duty"]:
        problems.add(path, "RIDER_OFF_DUTY", "The rider is not on duty.")
    serves = prof["home_warehouse_id"] == warehouse_id or (await conn.execute(select(T.user_scope_assignments.c.id).where(
        T.user_scope_assignments.c.user_id == rider_id, T.user_scope_assignments.c.warehouse_id == warehouse_id, T.user_scope_assignments.c.is_active.is_(True)).limit(1))).first() is not None
    if not serves:
        problems.add(path, "RIDER_NOT_IN_WAREHOUSE", "The rider does not work from this warehouse.")
    limit = await _max_active(conn)
    if await _active_count(conn, rider_id, excluding=trip_id) >= limit:
        problems.add(path, "RIDER_AT_CAPACITY", f"The rider already has {limit} active trips.")
    problems.raise_if_any()
    return prof


async def sweep_offers(conn, ctx: RequestContext) -> int:
    """Offers whose time ran out are marked EXPIRED and their trips go back to the queue (FR-DLV-02 AC1). Called inside every operation that changes trips, so a
    lapsed offer never blocks a rider or a trip. There is no background job yet (CR-P3-37)."""
    rows = (await conn.execute(select(TO).where(TO.c.status == "OFFERED", TO.c.expires_at <= _now()).with_for_update())).mappings().all()
    for o in rows:
        await conn.execute(update(TO).where(TO.c.id == o["id"]).values(status="EXPIRED"))
        await conn.execute(update(DT).where(DT.c.id == o["trip_id"], DT.c.status == "OFFERED").values(status="PLANNED", rider_user_id=None))
        await write_audit(conn, ctx, action="trip_offer.expire", entity_type="trip_offer", entity_id=o["id"], reason="OFFER_TIMEOUT", before={"status": "OFFERED"}, after={"status": "EXPIRED"})
    return len(rows)


# ===================================================================================================================== assign
async def assign_trip(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    wid = parse_uuid(input["warehouseId"], "input.warehouseId")
    require_warehouse(p, wid)
    await active_warehouse(conn, wid)
    raw_ids = input.get("orderIds") or []
    if not raw_ids:
        pr.add("input.orderIds", "REQUIRED", "Choose at least one packed order.")
    if len(raw_ids) > MAX_STOPS:
        pr.add("input.orderIds", "TOO_MANY", f"At most {MAX_STOPS} orders on one trip.")
    ids = [parse_uuid(i, f"input.orderIds[{k}]") for k, i in enumerate(raw_ids[:MAX_STOPS])]
    if len(set(ids)) != len(ids):
        pr.add("input.orderIds", "DUPLICATE", "Each order can appear once.")
    planned: date | None = None
    try:
        planned = date.fromisoformat(str(input["plannedDate"]))
    except ValueError:
        pr.add("input.plannedDate", "INVALID_DATE", "Give a date as YYYY-MM-DD.")
    if planned and not today_ist() <= planned <= today_ist() + timedelta(days=MAX_PLAN_AHEAD_DAYS):
        pr.add("input.plannedDate", "OUT_OF_RANGE", f"Plan for today or up to {MAX_PLAN_AHEAD_DAYS} days ahead.")
    vehicle = pr.text(input.get("vehicleNumber"), "input.vehicleNumber", maxlen=20)
    offer_minutes = pr.integer(input.get("offerExpiresInMinutes"), "input.offerExpiresInMinutes", 1, DEFAULT_OFFER_MINUTES_MAX)
    rider_id = parse_uuid(input["riderUserId"], "input.riderUserId") if input.get("riderUserId") else None
    if offer_minutes and rider_id is None:
        pr.add("input.offerExpiresInMinutes", "NEEDS_RIDER", "Name the rider the offer is for.")
    pr.raise_if_any()
    await sweep_offers(conn, ctx)

    orders = {o["id"]: o for o in (await conn.execute(select(ORD).where(ORD.c.id.in_(ids)).order_by(ORD.c.id).with_for_update())).mappings().all()}
    # an order on a PLANNED trip (nobody holds it: the queue) may be planned again; any other live trip owns it
    busy = {r[0] for r in (await conn.execute(select(DS.c.order_id).join(DT, DT.c.id == DS.c.trip_id).where(
        DS.c.order_id.in_(ids), DT.c.status.notin_(("CANCELLED", "PLANNED")), DS.c.status.in_(("PENDING", "ARRIVED", "DELIVERED", "PARTIALLY_DELIVERED"))))).all()}
    for k, oid in enumerate(ids):
        o, path = orders.get(oid), f"input.orderIds[{k}]"
        if o is None or not p.can_see_warehouse(o["warehouse_id"]):
            pr.add(path, "NOT_FOUND", "This order does not exist.")
        elif o["warehouse_id"] != wid:
            pr.add(path, "WRONG_WAREHOUSE", "This order is served by another warehouse.")
        elif o["status"] != "PACKED":
            pr.add(path, "NOT_PACKED", f"This order is {o['status']}; only packed orders can go on a trip.")
        elif oid in busy:
            pr.add(path, "ALREADY_ON_TRIP", "This order is already on a trip.")
    pr.raise_if_any()

    status, trip_rider = "PLANNED", None
    if rider_id is not None:
        await _rider(conn, rider_id, wid)
        trip_rider, status = rider_id, "OFFERED" if offer_minutes else "ASSIGNED"
    # take the orders off the queue trips they sit on; a queue trip left with no stops is cancelled (the audit keeps what it held)
    queued = (await conn.execute(select(DS.c.id, DS.c.trip_id, DS.c.order_id).join(DT, DT.c.id == DS.c.trip_id).where(DS.c.order_id.in_(ids), DT.c.status == "PLANNED")
                                 .order_by(DS.c.id).with_for_update(of=DS))).all()
    for stop_id, _, _ in queued:
        await conn.execute(DSI.delete().where(DSI.c.stop_id == stop_id))
        await conn.execute(DS.delete().where(DS.c.id == stop_id))
    for old_trip in sorted({q[1] for q in queued}, key=str):
        if (await conn.execute(select(func.count()).select_from(DS).where(DS.c.trip_id == old_trip))).scalar_one() == 0:
            await conn.execute(update(DT).where(DT.c.id == old_trip).values(status="CANCELLED"))
            await write_audit(conn, ctx, action="trip.supersede", entity_type="delivery_trip", entity_id=old_trip, warehouse_id=wid, reason="ORDERS_REPLANNED",
                              before={"status": "PLANNED"}, after={"status": "CANCELLED", "orders": [q[2] for q in queued if q[1] == old_trip]})
    wh = (await conn.execute(select(T.warehouses.c.code).where(T.warehouses.c.id == wid))).scalar_one()
    number = await next_number(conn, "TRIP", prefix=f"TRP-{wh}-", warehouse_id=wid)
    tid = (await conn.execute(DT.insert().values(trip_number=number, warehouse_id=wid, rider_user_id=trip_rider, status=status, planned_date=planned, vehicle_number=vehicle,
                                                  created_by=p.user_id).returning(DT.c.id))).scalar_one()
    stop_units = 0
    for seq, oid in enumerate(ids, start=1):
        o = orders[oid]
        sid = (await conn.execute(DS.insert().values(trip_id=tid, order_id=oid, sequence=seq, status="PENDING", address_snapshot=o["delivery_address_snapshot"] or {}).returning(DS.c.id))).scalar_one()
        rows = (await conn.execute(select(PI.c.order_item_id, PI.c.batch_id, func.sum(PI.c.quantity)).join(PK, PK.c.id == PI.c.package_id).where(PK.c.order_id == oid)
                                   .group_by(PI.c.order_item_id, PI.c.batch_id).order_by(PI.c.order_item_id, PI.c.batch_id))).all()
        for item_id, batch_id, qty in rows:
            await conn.execute(DSI.insert().values(stop_id=sid, order_item_id=item_id, batch_id=batch_id, qty_dispatched=int(qty)))
            stop_units += int(qty)
    offer_expires = None
    if status == "OFFERED":
        offer_expires = _now() + timedelta(minutes=offer_minutes)
        await conn.execute(TO.insert().values(trip_id=tid, rider_user_id=rider_id, status="OFFERED", expires_at=offer_expires))
        await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=tid, event_type="TripOffered", data={"tripId": tid, "riderUserId": rider_id, "expiresAt": offer_expires})
    elif status == "ASSIGNED":
        await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=tid, event_type="TripAssigned",
                         data={"tripId": tid, "warehouseId": wid, "riderUserId": rider_id, "stopCount": len(ids)})
    await write_audit(conn, ctx, action="trip.plan", entity_type="delivery_trip", entity_id=tid, warehouse_id=wid,
                      after={"number": number, "status": status, "riderUserId": rider_id, "stops": len(ids), "units": stop_units, "offerExpiresAt": offer_expires})
    return to_gql((await conn.execute(select(DT).where(DT.c.id == tid))).mappings().one())


# ================================================================================================================================ list
async def list_trips(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(DT)
    if p.role == "DELIVERY":
        q = q.where(DT.c.rider_user_id == p.user_id)
    else:
        if (flt := warehouse_filter(p, DT.c.warehouse_id)) is not None:
            q = q.where(flt)
        if f.get("warehouseId"):
            wid = parse_uuid(f["warehouseId"], "filter.warehouseId")
            if not p.can_see_warehouse(wid):
                raise DomainError("NOT_FOUND")
            q = q.where(DT.c.warehouse_id == wid)
        if f.get("userId"):
            q = q.where(DT.c.rider_user_id == parse_uuid(f["userId"], "filter.userId"))
    if f.get("statuses"):
        q = q.where(DT.c.status.in_(f["statuses"]))
    if f.get("ids"):
        q = q.where(DT.c.id.in_([parse_uuid(i, "filter.ids") for i in f["ids"]]))
    if term := search_term(f):
        q = q.where(func.lower(DT.c.trip_number).like(like_pattern(term), escape="\\"))
    lo, hi = day_range(f.get("dateFrom"), f.get("dateTo"))
    if lo:
        q = q.where(DT.c.planned_date >= lo.date())
    if hi:
        q = q.where(DT.c.planned_date < hi.date())
    return await paginate(ctx.tx, q, [DT.c.planned_date, DT.c.id], to_gql, first=first, after=after)


async def rider_dashboard(ctx: RequestContext, *, dateFrom: str | None, dateTo: str | None) -> dict[str, Any]:
    """The rider's own offers, current trip and earnings. Only riders have these; staff get an empty dashboard (CR-P3-38)."""
    p, conn = ctx.principal, ctx.tx
    empty = {"profile": None, "offers": [], "currentTrip": None, "earnings": [], "totalAccrued": Decimal("0.00"), "totalPaid": Decimal("0.00")}
    if p.role != "DELIVERY":
        return empty
    prof = (await conn.execute(select(RP).where(RP.c.user_id == p.user_id))).mappings().first()
    offers = (await conn.execute(select(TO).where(TO.c.rider_user_id == p.user_id, TO.c.status == "OFFERED", TO.c.expires_at > _now()).order_by(TO.c.expires_at, TO.c.id))).mappings().all()
    current = (await conn.execute(select(DT).where(DT.c.rider_user_id == p.user_id, DT.c.status.in_(("ASSIGNED", "HANDED_OVER", "IN_PROGRESS")))
                                  .order_by(DT.c.planned_date, DT.c.id).limit(1))).mappings().first()
    q = select(RE).where(RE.c.rider_user_id == p.user_id)
    lo, hi = day_range(dateFrom, dateTo)
    if lo:
        q = q.where(RE.c.created_at >= lo)
    if hi:
        q = q.where(RE.c.created_at < hi)
    earnings = (await conn.execute(q.order_by(RE.c.created_at.desc(), RE.c.id))).mappings().all()

    def total(status: str) -> Decimal:
        return sum((e["amount"] for e in earnings if e["status"] == status), Decimal("0.00"))

    return {"profile": to_gql(prof) if prof else None, "offers": [to_gql(o) for o in offers], "currentTrip": to_gql(current) if current else None,
            "earnings": [to_gql(e) for e in earnings], "totalAccrued": total("ACCRUED"), "totalPaid": total("PAID")}


# ================================================================================================================================= duty
async def set_duty(ctx: RequestContext, *, onDuty: bool) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    prof = (await conn.execute(select(RP).where(RP.c.user_id == p.user_id).with_for_update())).mappings().first()
    if prof is None or prof["verification_status"] != "VERIFIED":
        raise DomainError("RIDER_NOT_VERIFIED")
    if prof["is_on_duty"] == onDuty:
        return to_gql(prof)  # nothing to change
    if not onDuty:
        carrying = await conn.execute(select(DT.c.id).where(DT.c.rider_user_id == p.user_id, DT.c.status.in_(("HANDED_OVER", "IN_PROGRESS"))).limit(1))
        if carrying.first() is not None:
            raise DomainError("INVALID_STATE_TRANSITION", "Finish the trip in progress before going off duty.", details={"from": "ON_DUTY", "to": "OFF_DUTY"})
    await conn.execute(update(RP).where(RP.c.id == prof["id"]).values(is_on_duty=onDuty, duty_changed_at=_now()))
    await write_audit(conn, ctx, action="rider.duty", entity_type="rider_profile", entity_id=prof["id"], before={"onDuty": prof["is_on_duty"]}, after={"onDuty": onDuty})
    return to_gql((await conn.execute(select(RP).where(RP.c.id == prof["id"]))).mappings().one())


# ================================================================================================================================ offers
async def respond_to_offer(ctx: RequestContext, *, offerId: str, response: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    await sweep_offers(conn, ctx)
    offer = (await conn.execute(select(TO).where(TO.c.id == parse_uuid(offerId, "offerId")).with_for_update())).mappings().first()
    if offer is None or offer["rider_user_id"] != p.user_id:
        raise DomainError("NOT_FOUND")  # another rider's offer does not exist for you
    trip = (await conn.execute(select(DT).where(DT.c.id == offer["trip_id"]).with_for_update())).mappings().one()
    target = "ACCEPTED" if response == "ACCEPT" else "DECLINED"
    if offer["status"] == target:
        return to_gql(trip)  # answering again with the same answer changes nothing
    if offer["status"] != "OFFERED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": offer["status"], "to": target})
    if target == "ACCEPTED":
        await _rider(conn, p.user_id, trip["warehouse_id"], trip_id=trip["id"], path="offerId")
        await conn.execute(update(DT).where(DT.c.id == trip["id"]).values(status="ASSIGNED"))
    else:
        await conn.execute(update(DT).where(DT.c.id == trip["id"]).values(status="PLANNED", rider_user_id=None))  # back to the queue
    await conn.execute(update(TO).where(TO.c.id == offer["id"]).values(status=target, responded_at=_now()))
    await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=trip["id"], event_type="TripOfferResponded",
                     data={"tripId": trip["id"], "riderUserId": p.user_id, "response": response})
    if target == "ACCEPTED":
        stops = (await conn.execute(select(func.count()).select_from(DS).where(DS.c.trip_id == trip["id"]))).scalar_one()
        await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=trip["id"], event_type="TripAssigned",
                         data={"tripId": trip["id"], "warehouseId": trip["warehouse_id"], "riderUserId": p.user_id, "stopCount": int(stops)})
    await write_audit(conn, ctx, action="trip_offer.respond", entity_type="trip_offer", entity_id=offer["id"], warehouse_id=trip["warehouse_id"],
                      before={"status": "OFFERED"}, after={"status": target, "tripId": trip["id"]})
    return to_gql((await conn.execute(select(DT).where(DT.c.id == trip["id"]))).mappings().one())


# =============================================================================================================================== handover
async def confirm_handover(ctx: RequestContext, *, tripId: str, checklist: Any, note: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    t = await _trip_for(ctx, tripId)
    require_warehouse(p, t["warehouse_id"])
    if t["status"] == "HANDED_OVER":
        return to_gql(t)  # confirming again changes nothing
    if t["status"] != "ASSIGNED":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": t["status"], "to": "HANDED_OVER"})
    pr = Problems()
    why = pr.text(note, "note", maxlen=300)
    stops = (await conn.execute(select(DS).where(DS.c.trip_id == t["id"]).order_by(DS.c.sequence))).mappings().all()
    order_ids = [s["order_id"] for s in stops]
    cartons = {r["id"]: r for r in (await conn.execute(select(PK.c.id, PK.c.barcode).where(PK.c.order_id.in_(order_ids)))).mappings().all()}
    check = checklist if isinstance(checklist, dict) else {}
    count = check.get("cartonCount")
    if not isinstance(count, int) or isinstance(count, bool):
        pr.add("checklist.cartonCount", "REQUIRED", "Count the cartons handed over and give the number.")
    elif count != len(cartons):
        pr.add("checklist.cartonCount", "CARTON_COUNT_MISMATCH", f"{count} cartons were counted but the trip has {len(cartons)}.")  # FR-DLV-03 AC1
    if "cartonIds" in check:
        given = {str(x) for x in (check["cartonIds"] if isinstance(check["cartonIds"], list) else [])}
        if given != {str(c) for c in cartons}:
            pr.add("checklist.cartonIds", "CARTON_MISMATCH", "The cartons handed over are not the cartons on this trip.")
    pr.raise_if_any()
    orders = {o["id"]: o for o in (await conn.execute(select(ORD).where(ORD.c.id.in_(order_ids)).order_by(ORD.c.id).with_for_update())).mappings().all()}
    for o in orders.values():
        if o["status"] != "PACKED":
            raise DomainError("INVALID_STATE_TRANSITION", details={"orderId": str(o["id"]), "from": o["status"], "to": "DISPATCHED"})
    docs = await billing.documents_ready_for_dispatch(conn, order_ids)  # FR-FIN-02: nothing travels without a challan or an invoice
    bare = sorted(orders[oid]["order_number"] for oid, (challan, invoice) in docs.items() if challan is None and invoice is None)
    if bare:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("tripId", "DOCUMENT_REQUIRED", f"Issue a challan or an invoice for: {', '.join(bare)}.")])
    # consume the reservations: the units leave the warehouse (DISPATCH takes them off both on-hand and reserved)
    res = (await conn.execute(select(RES, OI.c.order_id).join(OI, OI.c.id == RES.c.order_item_id).where(OI.c.order_id.in_(order_ids), RES.c.status == "ACTIVE")
                              .order_by(RES.c.batch_id, RES.c.id).with_for_update(of=RES))).mappings().all()
    reserved: dict[tuple[uuid.UUID, uuid.UUID], int] = defaultdict(int)
    for r in res:
        reserved[(r["order_item_id"], r["batch_id"])] += r["quantity"]
    manifest: dict[tuple[uuid.UUID, uuid.UUID], int] = defaultdict(int)
    for row in (await conn.execute(select(DSI.c.order_item_id, DSI.c.batch_id, DSI.c.qty_dispatched).join(DS, DS.c.id == DSI.c.stop_id).where(DS.c.trip_id == t["id"]))).all():
        manifest[(row[0], row[1])] += row[2]
    if dict(reserved) != dict(manifest):
        raise DomainError("STOCK_CONFLICT", "The reserved stock no longer matches what was packed for this trip.")
    units = 0
    for r in res:
        await stock.post_movement(conn, ctx, warehouse_id=r["warehouse_id"], batch_id=r["batch_id"], product_id=r["product_id"], movement_type="DISPATCH", on_hand=-r["quantity"],
                                  reserved=-r["quantity"], reference_type="delivery_trip", reference_id=t["id"])
        await conn.execute(update(RES).where(RES.c.id == r["id"]).values(status="CONSUMED"))
        units += r["quantity"]
    for oid in order_ids:
        await conn.execute(update(ORD).where(ORD.c.id == oid).values(status="DISPATCHED"))
        await _history(conn, oid, "PACKED", "DISPATCHED", p.user_id, f"Trip {t['trip_number']}")
        await billing.link_stops(conn, oid, challan_id=docs[oid][0], invoice_id=docs[oid][1])  # the stop shows the documents the rider carries
    await conn.execute(update(DT).where(DT.c.id == t["id"]).values(status="HANDED_OVER", handover_confirmed_at=_now(), handover_confirmed_by=p.user_id, handover_note=why))
    await emit_event(conn, ctx, aggregate_type="delivery_trip", aggregate_id=t["id"], event_type="TripHandedOver",
                     data={"tripId": t["id"], "warehouseId": t["warehouse_id"], "riderUserId": t["rider_user_id"]})
    await write_audit(conn, ctx, action="trip.handover", entity_type="delivery_trip", entity_id=t["id"], warehouse_id=t["warehouse_id"], reason=why, before={"status": "ASSIGNED"},
                      after={"status": "HANDED_OVER", "orders": len(order_ids), "cartons": len(cartons), "units": units, "riderUserId": t["rider_user_id"], "checklist": check})
    return to_gql((await conn.execute(select(DT).where(DT.c.id == t["id"]))).mappings().one())


async def acknowledge_handover(ctx: RequestContext, *, tripId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    t = await _trip_for(ctx, tripId)
    if t["rider_acknowledged_at"] is not None:
        return to_gql(t)  # acknowledging again changes nothing
    if t["status"] != "HANDED_OVER":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": t["status"], "to": "ACKNOWLEDGED"})
    await conn.execute(update(DT).where(DT.c.id == t["id"]).values(rider_acknowledged_at=_now()))
    await write_audit(conn, ctx, action="trip.acknowledge", entity_type="delivery_trip", entity_id=t["id"], warehouse_id=t["warehouse_id"], after={"riderUserId": p.user_id})
    return to_gql((await conn.execute(select(DT).where(DT.c.id == t["id"]))).mappings().one())


# ============================================================================================================================ cash handover
async def confirm_cash_handover(ctx: RequestContext, *, riderUserId: str, collectionIds: list[str], receivedAmount: Decimal, note: str | None = None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    rider_id = parse_uuid(riderUserId, "riderUserId")
    if not collectionIds:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("collectionIds", "REQUIRED", "Select at least one collection.")])
    cids = [parse_uuid(c, f"collectionIds[{i}]") for i, c in enumerate(collectionIds)]
    if len(set(cids)) != len(cids):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("collectionIds", "DUPLICATE", "Duplicate collection IDs are not allowed.")])
    pr = Problems()
    recv = pr.money(receivedAmount, "receivedAmount", allow_zero=True)
    clean_note = pr.text(note, "note", maxlen=300)
    pr.raise_if_any()
    assert recv is not None

    DC, CH, CHC = T.delivery_collections, T.cash_handovers, T.cash_handover_collections
    cols = (await conn.execute(select(DC).where(DC.c.id.in_(cids)).order_by(DC.c.id).with_for_update())).mappings().all()
    if len(cols) != len(cids):
        raise DomainError("NOT_FOUND")
    trip_ids = {c["trip_id"] for c in cols}
    trips = {t["id"]: t for t in (await conn.execute(select(DT.c.id, DT.c.warehouse_id).where(DT.c.id.in_(list(trip_ids))))).mappings().all()}
    warehouses = {trips[c["trip_id"]]["warehouse_id"] for c in cols}
    if len(warehouses) != 1:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("collectionIds", "MIXED_WAREHOUSE", "All collections must belong to the same warehouse.")])
    wid = next(iter(warehouses))
    require_warehouse(p, wid)
    for c in cols:
        if c["rider_user_id"] != rider_id:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("collectionIds", "WRONG_RIDER", "Collection belongs to a different rider.")])
        if c["status"] != "COLLECTED":
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": c["status"], "to": "HANDED_OVER"})

    declared = sum((Decimal(c["amount"]) for c in cols), Decimal("0.00")).quantize(Decimal("0.01"))
    if recv > declared:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("receivedAmount", "EXCEEDS_DECLARED", "Received amount cannot exceed declared amount.")])
    status = "CONFIRMED" if recv == declared else "SHORT"
    now = _now()
    handover = (await conn.execute(
        CH.insert().values(
            warehouse_id=wid, rider_user_id=rider_id, declared_amount=declared, received_amount=recv, status=status,
            confirmed_by=p.user_id, confirmed_at=now, note=clean_note,
        ).returning(CH)
    )).mappings().one()
    await conn.execute(CHC.insert(), [{"handover_id": handover["id"], "collection_id": c["id"]} for c in cols])
    await conn.execute(update(DC).where(DC.c.id.in_(cids)).values(status="HANDED_OVER", updated_at=now))
    await write_audit(conn, ctx, action="cash_handover.confirm", entity_type="cash_handover", entity_id=handover["id"], warehouse_id=wid,
                      after={"riderUserId": rider_id, "declaredAmount": declared, "receivedAmount": recv, "status": status, "collections": len(cols)}, reason=clean_note)
    await emit_event(conn, ctx, aggregate_type="cash_handover", aggregate_id=handover["id"], event_type="CashHandoverConfirmed",
                     data={"handoverId": handover["id"], "warehouseId": wid, "riderUserId": rider_id,
                           "declaredAmount": format(declared, "f"), "receivedAmount": format(recv, "f"), "status": status})
    return to_gql(handover)


# ============================================================================================================================ public tracking & status
async def track_delivery_public(ctx: RequestContext, *, token: str) -> dict[str, Any]:
    from app.core.security import sha256_hex

    if not token or not str(token).strip():
        raise DomainError("NOT_FOUND")
    conn, now = ctx.tx, _now()
    tok = (await conn.execute(
        select(T.tracking_tokens).where(
            T.tracking_tokens.c.token_hash == sha256_hex(str(token).strip()),
            T.tracking_tokens.c.revoked_at.is_(None),
            T.tracking_tokens.c.expires_at > now,
        )
    )).mappings().first()
    if tok is None:
        raise DomainError("NOT_FOUND")
    order = (await conn.execute(select(ORD).where(ORD.c.id == tok["order_id"]))).mappings().first()
    if order is None:
        raise DomainError("NOT_FOUND")
    stop = (await conn.execute(select(DS).where(DS.c.order_id == order["id"]).order_by(DS.c.created_at.desc(), DS.c.id.desc()).limit(1))).mappings().first()
    return {
        "status": order["status"],
        "stopStatus": stop["status"] if stop else None,
        "updatedAt": stop["updated_at"] if stop else order["updated_at"],
        "estimatedAt": stop["eta"] if stop else None,
    }


async def delivery_status_updated(ctx: RequestContext, *, orderId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    oid = parse_uuid(orderId, "orderId")
    order = (await conn.execute(select(ORD).where(ORD.c.id == oid))).mappings().first()
    if order is None:
        raise DomainError("NOT_FOUND")
    if p.role == "SHOPKEEPER":
        if not p.can_see_shop(order["shop_id"]):
            raise DomainError("NOT_FOUND")
    elif not p.can_see_warehouse(order["warehouse_id"]):
        raise DomainError("NOT_FOUND")
    stop = (await conn.execute(select(DS).where(DS.c.order_id == oid).order_by(DS.c.created_at.desc(), DS.c.id.desc()).limit(1))).mappings().first()
    return {
        "orderId": order["id"],
        "status": order["status"],
        "stopStatus": stop["status"] if stop else None,
        "occurredAt": stop["updated_at"] if stop else order["updated_at"],
    }

