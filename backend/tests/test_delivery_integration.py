"""FR-DLV-01..03: planning trips, rider duty and offers, warehouse handover. Real database; stock and order state are checked in tables."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import delete, insert, select, update

from app.db import tables as T
from app.services.numbering import today_ist
from tests.conftest import code_of, make_user
from tests.order_helpers import (ALLOCATE, PACK, PK, RECORD, active_units, confirmed_order, events, fields, full_pick, key, ok, order_status)
from tests.shop_helpers import query_all, query_one
from tests.stock_helpers import assert_reconciled, balance

pytestmark = pytest.mark.integration

D = Decimal
TRIP = ("id tripNumber warehouseId riderUserId status plannedDate vehicleNumber handoverConfirmedAt handoverConfirmedBy handoverNote riderAcknowledgedAt version warehouse{ id } "
        "riderUser{ id } stops{ id orderId sequence status addressSnapshot order{ id status } items{ id orderItemId batchId qtyDispatched qtyDelivered batch{ id } } }")
ASSIGN = "mutation($i: AssignTripInput!, $k: String!){ assignDeliveryBoy(input:$i, idempotencyKey:$k){ " + TRIP + " } }"
TRIPS = "query($f: ListFilter, $a: String, $n: Int = 50){ deliveryTrips(filter:$f, first: $n, after:$a){ totalCount nodes{ id tripNumber status } pageInfo{ endCursor hasNextPage } } }"
DUTY = "mutation($d: Boolean!){ setRiderDuty(onDuty:$d){ id userId isOnDuty verificationStatus dutyChangedAt user{ id } } }"
RESPOND = "mutation($o: ID!, $r: OfferResponse!){ respondToTripOffer(offerId:$o, response:$r){ " + TRIP + " } }"
HANDOVER = "mutation($t: ID!, $c: JSON, $n: String, $k: String!){ confirmHandover(tripId:$t, checklist:$c, note:$n, idempotencyKey:$k){ " + TRIP + " } }"
ACK = "mutation($t: ID!){ acknowledgeHandover(tripId:$t){ " + TRIP + " } }"
DASH = ("query($f: Date, $t: Date){ riderTripsAndEarnings(dateFrom:$f, dateTo:$t){ profile{ id isOnDuty user{ id } } offers{ id status expiresAt trip{ id } riderUser{ id } } "
        "currentTrip{ id status } earnings{ id amount status earningType trip{ id } riderUser{ id } } totalAccrued totalPaid } }")

TRIP_T, OFFER_T = T.delivery_trips, T.trip_offers
CHALLAN = "mutation($o: ID!, $k: String!){ generateDeliveryChallan(orderId:$o, idempotencyKey:$k){ id challanNumber orderId shopId warehouseId lines{ orderItemId batchId batchNo quantity } } }"


async def make_rider(db, world, *, name: str = "rider", verified: bool = True, on_duty: bool = True, home: uuid.UUID | None = None, scope: uuid.UUID | None = None) -> dict:
    wid = scope or world.w1
    user = await make_user(db, "DELIVERY", name=name, scopes=[("WAREHOUSE", wid)])
    async with db.transaction() as c:
        await c.execute(insert(T.rider_profiles).values(user_id=user["id"], home_warehouse_id=home or wid, vehicle_type="BIKE", vehicle_number="WB01AB1234",
                                                         driving_licence_no="DL-" + uuid.uuid4().hex[:8], verification_status="VERIFIED" if verified else "SUBMITTED", is_on_duty=on_duty))
    return user


async def packed_order(api, db, world, qty: int = 4, *, name: str = "dlv", stock=((10, 100),), challan: bool = True) -> dict:
    """A PACKED order with one carton and (unless `challan` is False) its delivery challan, ready for a trip."""
    ctx = await confirmed_order(api, db, world, qty, stock=list(stock), name=name)
    o = ctx["order"]
    picker = await api.token(world.users["wh1"])
    verifier = await api.token(await make_user(db, "WAREHOUSE", name="verifier", scopes=[("WAREHOUSE", world.w1)]))
    pl = ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=picker))
    ok(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=picker))
    items = [{"orderItemId": o["items"][0]["id"], "batchId": ln["reservation"]["batchId"], "quantity": ln["reservation"]["quantity"]} for ln in pl["lines"]]
    ok(await api.call(PACK, {"p": pl["id"], "g": [{"barcode": "CTN-" + uuid.uuid4().hex[:10].upper(), "weightGrams": 1500, "items": items}], "k": key()}, token=verifier))
    assert await order_status(db, o["id"]) == "PACKED"
    if challan:
        ctx["challan"] = ok(await api.call(CHALLAN, {"o": o["id"], "k": key()}, token=picker))
    return ctx


def plan(orders, rider=None, *, warehouse=None, offer: int | None = None, date=None, vehicle: str | None = "WB01AB1234", world=None) -> dict:
    inp = {"warehouseId": str(warehouse), "orderIds": [o["order"]["id"] for o in orders], "plannedDate": (date or today_ist()).isoformat(), "vehicleNumber": vehicle}
    if rider:
        inp["riderUserId"] = str(rider["id"])
    if offer:
        inp["offerExpiresInMinutes"] = offer
    return inp


async def assign(api, token, inp, k=None) -> dict:
    return await api.call(ASSIGN, {"i": inp, "k": k or key()}, token=token)


# ================================================================================================================ plan, hand over, acknowledge
async def test_trip_is_planned_handed_over_and_acknowledged(api, db, world):
    a, b = await packed_order(api, db, world, 6, name="dlv-a", stock=((4, 100), (10, 200))), await packed_order(api, db, world, 2, name="dlv-b")
    rider = await make_rider(db, world, name="rider-a")
    admin, wh1, rider_tok = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(rider)
    k = key()
    inp = plan([a, b], rider, warehouse=world.w1)
    trip = ok(await assign(api, admin, inp, k))
    assert trip["status"] == "ASSIGNED" and trip["riderUser"]["id"] == str(rider["id"]) and trip["warehouse"]["id"] == str(world.w1) and trip["vehicleNumber"] == "WB01AB1234"
    assert trip["tripNumber"].startswith("TRP-WH-1-") and trip["plannedDate"] == today_ist().isoformat()
    assert [(s["sequence"], s["orderId"], s["status"]) for s in trip["stops"]] == [(1, a["order"]["id"], "PENDING"), (2, b["order"]["id"], "PENDING")]
    assert trip["stops"][0]["addressSnapshot"]["city"] == "Kolkata"  # FR-DLV-01 AC3: the stop carries the address
    first = {(i["batchId"], i["qtyDispatched"]) for i in trip["stops"][0]["items"]}
    assert first == {(str(a["batches"][0]), 4), (str(a["batches"][1]), 2)}  # what was packed, batch by batch
    assert await order_status(db, a["order"]["id"]) == "PACKED"  # nothing has left yet
    assert ok(await assign(api, admin, inp, k))["id"] == trip["id"]  # a retry returns the same trip
    assert (await events(db, trip["id"])) == ["TripAssigned"]
    # the same orders cannot go on another trip
    again = await assign(api, admin, plan([a], rider, warehouse=world.w1))
    assert code_of(again) == "VALIDATION_FAILED" and fields(again) == [("input.orderIds[0]", "ALREADY_ON_TRIP")]
    # the rider sees the trip; another rider does not
    mine = ok(await api.call(TRIPS, {"f": None, "a": None}, token=rider_tok))
    assert [n["id"] for n in mine["nodes"]] == [trip["id"]]
    dash = ok(await api.call(DASH, {"f": None, "t": None}, token=rider_tok))
    assert dash["currentTrip"] == {"id": trip["id"], "status": "ASSIGNED"} and dash["profile"]["isOnDuty"] is True and dash["offers"] == []

    # --- handover
    cartons = [str(r["id"]) for r in await query_all(db, select(PK.c.id).where(PK.c.order_id.in_([uuid.UUID(a["order"]["id"]), uuid.UUID(b["order"]["id"])])))]
    assert len(cartons) == 2

    async def hand(check, token=wh1, k=None, note=None):
        return await api.call(HANDOVER, {"t": trip["id"], "c": check, "n": note, "k": k or key()}, token=token)

    r = await hand({"cartonCount": 1})
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("checklist.cartonCount", "CARTON_COUNT_MISMATCH")]  # FR-DLV-03 AC1
    assert fields(await hand({})) == [("checklist.cartonCount", "REQUIRED")] and fields(await hand(None)) == [("checklist.cartonCount", "REQUIRED")]
    assert fields(await hand({"cartonCount": 2, "cartonIds": [cartons[0], str(uuid.uuid4())]})) == [("checklist.cartonIds", "CARTON_MISMATCH")]
    for who in (admin, rider_tok, a["tok"], await api.token(world.users["super"])):
        assert code_of(await hand({"cartonCount": 2}, token=who)) == "FORBIDDEN"
    assert code_of(await hand({"cartonCount": 2}, token=await api.token(world.users["wh3"]))) == "NOT_FOUND"
    assert await order_status(db, a["order"]["id"]) == "PACKED" and await active_units(db, a["prod"]["id"]) == 6  # the refusals changed nothing
    assert code_of(await api.call(ACK, {"t": trip["id"]}, token=rider_tok)) == "INVALID_STATE_TRANSITION"  # nothing to acknowledge yet

    k2 = key()
    done = ok(await hand({"cartonCount": 2, "cartonIds": cartons}, k=k2, note="Counted twice"))
    assert done["status"] == "HANDED_OVER" and done["handoverConfirmedBy"] == str(world.users["wh1"]["id"]) and done["handoverConfirmedAt"] and done["handoverNote"] == "Counted twice"
    assert done["riderAcknowledgedAt"] is None
    assert [await order_status(db, x["order"]["id"]) for x in (a, b)] == ["DISPATCHED", "DISPATCHED"] and [s["order"]["status"] for s in done["stops"]] == ["DISPATCHED", "DISPATCHED"]
    # the units leave the warehouse: on-hand and reserved both fall, reservations are consumed
    for ctx, per_batch in ((a, {0: 4, 1: 2}), (b, {0: 2})):
        for idx, used in per_batch.items():
            bal = await balance(db, world.w1, ctx["batches"][idx])
            start = (4, 10)[idx] if ctx is a else 10
            assert (bal["qty_on_hand"], bal["qty_reserved"]) == (start - used, 0)
            await assert_reconciled(db, world.w1, ctx["batches"][idx])
    assert await active_units(db, a["prod"]["id"]) == 0 and await active_units(db, b["prod"]["id"]) == 0
    res = await query_all(db, select(T.stock_reservations.c.status).where(T.stock_reservations.c.product_id == a["prod"]["id"]))
    assert {r["status"] for r in res} == {"CONSUMED"}
    moves = await query_all(db, select(T.stock_movements.c.qty_delta, T.stock_movements.c.reserved_delta, T.stock_movements.c.reference_id).where(
        T.stock_movements.c.movement_type == "DISPATCH", T.stock_movements.c.reference_id == uuid.UUID(trip["id"])))
    assert sorted((m["qty_delta"], m["reserved_delta"]) for m in moves) == [(-4, -4), (-2, -2), (-2, -2)]
    hist = await query_all(db, select(T.order_status_history.c.to_status).where(T.order_status_history.c.order_id == uuid.UUID(a["order"]["id"])).order_by(T.order_status_history.c.created_at))
    assert [h["to_status"] for h in hist][-2:] == ["PACKED", "DISPATCHED"]
    assert (await events(db, trip["id"])) == ["TripAssigned", "TripHandedOver"]
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(trip["id"]), T.audit_logs.c.action == "trip.handover"))
    assert audit["after_data"]["orders"] == 2 and audit["after_data"]["units"] == 8 and audit["after_data"]["riderUserId"] == str(rider["id"]) and audit["warehouse_id"] == world.w1
    assert ok(await hand({"cartonCount": 2, "cartonIds": cartons}, k=k2, note="Counted twice"))["id"] == trip["id"]  # replay
    assert ok(await hand({"cartonCount": 2}))["status"] == "HANDED_OVER"  # confirming again changes nothing
    assert len(await query_all(db, select(T.stock_movements.c.id).where(T.stock_movements.c.movement_type == "DISPATCH", T.stock_movements.c.reference_id == uuid.UUID(trip["id"])))) == 3

    # --- the rider acknowledges
    other_rider = await api.token(await make_rider(db, world, name="rider-b"))
    assert code_of(await api.call(ACK, {"t": trip["id"]}, token=other_rider)) == "TRIP_NOT_ASSIGNED"
    assert code_of(await api.call(ACK, {"t": trip["id"]}, token=wh1)) == "FORBIDDEN"  # warehouse staff do not acknowledge for the rider
    acked = ok(await api.call(ACK, {"t": trip["id"]}, token=rider_tok))
    assert acked["riderAcknowledgedAt"] and acked["status"] == "HANDED_OVER"
    assert ok(await api.call(ACK, {"t": trip["id"]}, token=rider_tok))["riderAcknowledgedAt"] == acked["riderAcknowledgedAt"]  # a second time changes nothing
    assert code_of(await api.call(ACK, {"t": str(uuid.uuid4())}, token=rider_tok)) == "NOT_FOUND"


# ====================================================================================================================== offers
async def test_offer_accept_decline_and_timeout_return_the_trip_to_the_queue(api, db, world):
    order = await packed_order(api, db, world, 2, name="offer")
    r1, r2 = await make_rider(db, world, name="offer-1"), await make_rider(db, world, name="offer-2")
    t1, t2, admin = await api.token(r1), await api.token(r2), await api.token(world.users["admin_a"])
    trip = ok(await assign(api, admin, plan([order], r1, warehouse=world.w1, offer=30)))
    assert trip["status"] == "OFFERED" and trip["riderUser"]["id"] == str(r1["id"])
    offer = await query_one(db, select(OFFER_T).where(OFFER_T.c.trip_id == uuid.UUID(trip["id"])))
    assert offer["status"] == "OFFERED" and timedelta(minutes=29) < offer["expires_at"] - datetime.now(timezone.utc) <= timedelta(minutes=30, seconds=5)
    assert (await events(db, trip["id"])) == ["TripOffered"]
    d = ok(await api.call(DASH, {"f": None, "t": None}, token=t1))
    assert [(o["id"], o["status"], o["trip"]["id"], o["riderUser"]["id"]) for o in d["offers"]] == [(str(offer["id"]), "OFFERED", trip["id"], str(r1["id"]))] and d["currentTrip"] is None
    assert ok(await api.call(DASH, {"f": None, "t": None}, token=t2))["offers"] == []
    assert code_of(await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=t2)) == "NOT_FOUND"  # someone else's offer does not exist for you
    assert code_of(await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=admin)) == "FORBIDDEN"
    # decline: the trip goes back to the queue
    declined = ok(await api.call(RESPOND, {"o": str(offer["id"]), "r": "DECLINE"}, token=t1))
    assert declined["status"] == "PLANNED" and declined["riderUser"] is None
    assert ok(await api.call(RESPOND, {"o": str(offer["id"]), "r": "DECLINE"}, token=t1))["status"] == "PLANNED"  # the same answer again changes nothing
    r = await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=t1)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"] == {"from": "DECLINED", "to": "ACCEPTED"}
    assert (await events(db, trip["id"])) == ["TripOffered", "TripOfferResponded"]
    # the queued orders are offered again to someone else; the empty queue trip is cancelled and its history kept in the audit
    second = ok(await assign(api, admin, plan([order], r2, warehouse=world.w1, offer=15)))
    assert second["id"] != trip["id"] and second["status"] == "OFFERED"
    assert (await query_one(db, select(TRIP_T.c.status).where(TRIP_T.c.id == uuid.UUID(trip["id"]))))["status"] == "CANCELLED"
    assert await query_all(db, select(T.delivery_stops.c.id).where(T.delivery_stops.c.trip_id == uuid.UUID(trip["id"]))) == []
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(trip["id"]), T.audit_logs.c.action == "trip.supersede"))
    assert audit["after_data"]["status"] == "CANCELLED"
    offer2 = await query_one(db, select(OFFER_T).where(OFFER_T.c.trip_id == uuid.UUID(second["id"])))
    # a lapsed offer can no longer be accepted
    async with db.transaction() as c:
        await c.execute(update(OFFER_T).where(OFFER_T.c.id == offer2["id"]).values(expires_at=datetime.now(timezone.utc) - timedelta(minutes=1)))
    assert ok(await api.call(DASH, {"f": None, "t": None}, token=t2))["offers"] == []
    r = await api.call(RESPOND, {"o": str(offer2["id"]), "r": "ACCEPT"}, token=t2)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["from"] == "EXPIRED"
    # the next change to trips frees it: the trip is back in the queue and the orders can be planned again, with a direct assignment this time
    third = ok(await assign(api, admin, plan([order], r1, warehouse=world.w1)))
    assert third["status"] == "ASSIGNED"
    assert (await query_one(db, select(OFFER_T.c.status).where(OFFER_T.c.id == offer2["id"])))["status"] == "EXPIRED"
    assert (await query_one(db, select(TRIP_T.c.status).where(TRIP_T.c.id == uuid.UUID(second["id"]))))["status"] == "CANCELLED"


async def test_accepting_an_offer_assigns_the_trip(api, db, world):
    order = await packed_order(api, db, world, 2, name="accept")
    rider = await make_rider(db, world, name="accepter")
    tok, admin = await api.token(rider), await api.token(world.users["admin_a"])
    trip = ok(await assign(api, admin, plan([order], rider, warehouse=world.w1, offer=30)))
    offer = await query_one(db, select(OFFER_T).where(OFFER_T.c.trip_id == uuid.UUID(trip["id"])))
    # the rider goes off duty, then cannot accept
    ok(await api.call(DUTY, {"d": False}, token=tok))
    r = await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=tok)
    assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("offerId", "RIDER_OFF_DUTY")]
    ok(await api.call(DUTY, {"d": True}, token=tok))
    acc = ok(await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=tok))
    assert acc["status"] == "ASSIGNED" and acc["riderUser"]["id"] == str(rider["id"])
    assert ok(await api.call(RESPOND, {"o": str(offer["id"]), "r": "ACCEPT"}, token=tok))["status"] == "ASSIGNED"  # again: no change
    assert (await events(db, trip["id"])) == ["TripOffered", "TripOfferResponded", "TripAssigned"]
    assert (await query_one(db, select(OFFER_T.c.status, OFFER_T.c.responded_at).where(OFFER_T.c.id == offer["id"])))["status"] == "ACCEPTED"
    d = ok(await api.call(DASH, {"f": None, "t": None}, token=tok))
    assert d["offers"] == [] and d["currentTrip"]["id"] == trip["id"]
    assert code_of(await api.call(RESPOND, {"o": str(offer["id"]), "r": "DECLINE"}, token=tok)) == "INVALID_STATE_TRANSITION"  # too late to decline


# ================================================================================================================ planning rules
async def test_planning_rules(api, db, world):
    packed = await packed_order(api, db, world, 2, name="rules-a")
    other = await packed_order(api, db, world, 2, name="rules-b")
    unpacked = await confirmed_order(api, db, world, 1, stock=[(3, 100)], name="rules-c")
    admin, wh1, admin_b = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(world.users["admin_b"])
    good = await make_rider(db, world, name="rules-good")
    cases = [
        (await make_rider(db, world, name="rules-unverified", verified=False), "RIDER_NOT_VERIFIED", None),
        (await make_rider(db, world, name="rules-off", on_duty=False), "VALIDATION_FAILED", "RIDER_OFF_DUTY"),
        (await make_rider(db, world, name="rules-far", home=world.w3, scope=world.w3), "VALIDATION_FAILED", "RIDER_NOT_IN_WAREHOUSE"),
        (world.users["wh1"], "VALIDATION_FAILED", "NOT_A_RIDER"),
    ]
    for rider, expected, field in cases:
        r = await assign(api, admin, plan([packed], rider, warehouse=world.w1))
        assert code_of(r) == expected, rider
        if field:
            assert field in [c for _, c in fields(r)], rider
    assert await order_status(db, packed["order"]["id"]) == "PACKED"
    # orders: not packed, another warehouse, duplicates, none, too many, unknown
    r = await assign(api, admin, plan([unpacked], good, warehouse=world.w1))
    assert fields(r) == [("input.orderIds[0]", "NOT_PACKED")]
    r = await assign(api, admin, plan([packed, packed], good, warehouse=world.w1))
    assert ("input.orderIds", "DUPLICATE") in fields(r)
    assert ("input.orderIds", "REQUIRED") in fields(await assign(api, admin, {"warehouseId": str(world.w1), "orderIds": [], "plannedDate": today_ist().isoformat()}))
    bogus = plan([packed], good, warehouse=world.w1)
    bogus["orderIds"] = [str(uuid.uuid4())]
    assert fields(await assign(api, admin, bogus)) == [("input.orderIds[0]", "NOT_FOUND")]
    assert fields(await assign(api, admin, plan([packed], good, warehouse=world.w2))) == [("input.orderIds[0]", "WRONG_WAREHOUSE")]
    # dates, offers, scope, roles
    assert ("input.plannedDate", "OUT_OF_RANGE") in fields(await assign(api, admin, plan([packed], good, warehouse=world.w1, date=today_ist() - timedelta(days=1))))
    assert ("input.plannedDate", "OUT_OF_RANGE") in fields(await assign(api, admin, plan([packed], good, warehouse=world.w1, date=today_ist() + timedelta(days=31))))
    assert ("input.offerExpiresInMinutes", "NEEDS_RIDER") in fields(await assign(api, admin, {**plan([packed], None, warehouse=world.w1), "offerExpiresInMinutes": 10}))
    assert code_of(await assign(api, admin, {**plan([packed], good, warehouse=world.w1), "offerExpiresInMinutes": 0})) == "VALIDATION_FAILED"
    assert code_of(await assign(api, admin_b, plan([packed], good, warehouse=world.w1))) == "SCOPE_VIOLATION"
    for who in (packed["tok"], await api.token(good), await api.token(world.users["super"])):
        assert code_of(await assign(api, who, plan([packed], good, warehouse=world.w1))) == "FORBIDDEN"
    assert code_of(await assign(api, admin, plan([packed], good, warehouse=uuid.uuid4()))) in ("NOT_FOUND", "SCOPE_VIOLATION")
    # nothing so far created a trip
    assert await query_all(db, select(TRIP_T.c.id).where(TRIP_T.c.created_by == world.users["admin_a"]["id"], TRIP_T.c.rider_user_id.in_([good["id"]]))) == []
    # warehouse staff may plan too, and a trip with no rider waits in the queue
    queued = ok(await assign(api, wh1, plan([packed], None, warehouse=world.w1, vehicle=None)))
    assert queued["status"] == "PLANNED" and queued["riderUser"] is None and queued["vehicleNumber"] is None and (await events(db, queued["id"])) == []
    assert (await query_one(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.entity_id == uuid.UUID(queued["id"]), T.audit_logs.c.action == "trip.plan")))["after_data"]["stops"] == 1
    # and the same orders can then be given to a rider, which replaces the queue trip
    assigned = ok(await assign(api, admin, plan([packed, other], good, warehouse=world.w1)))
    assert assigned["status"] == "ASSIGNED" and len(assigned["stops"]) == 2
    assert (await query_one(db, select(TRIP_T.c.status).where(TRIP_T.c.id == uuid.UUID(queued["id"]))))["status"] == "CANCELLED"


async def test_a_rider_holds_a_limited_number_of_active_trips(api, db, world):
    rider = await make_rider(db, world, name="busy")
    admin = await api.token(world.users["admin_a"])
    first, second = await packed_order(api, db, world, 1, name="cap-1"), await packed_order(api, db, world, 1, name="cap-2")
    async with db.transaction() as c:
        await c.execute(insert(T.system_settings).values(key="delivery.max_active_trips_per_rider", value=1, value_type="INT"))
    try:
        assert ok(await assign(api, admin, plan([first], rider, warehouse=world.w1)))["status"] == "ASSIGNED"
        r = await assign(api, admin, plan([second], rider, warehouse=world.w1))
        assert code_of(r) == "VALIDATION_FAILED" and fields(r) == [("input.riderUserId", "RIDER_AT_CAPACITY")]  # FR-DLV-02 AC2
        r = await assign(api, admin, plan([second], rider, warehouse=world.w1, offer=10))
        assert fields(r) == [("input.riderUserId", "RIDER_AT_CAPACITY")]
        assert ok(await assign(api, admin, plan([second], None, warehouse=world.w1)))["status"] == "PLANNED"  # no rider: no limit to hit
    finally:
        async with db.transaction() as c:
            await c.execute(delete(T.system_settings).where(T.system_settings.c.key == "delivery.max_active_trips_per_rider"))
    other = await packed_order(api, db, world, 1, name="cap-3")  # with the setting gone the default (3) applies
    assert ok(await assign(api, admin, plan([other], rider, warehouse=world.w1)))["status"] == "ASSIGNED"


# ============================================================================================================ duty and dashboard
async def test_rider_duty_and_dashboard(api, db, world):
    rider = await make_rider(db, world, name="duty", on_duty=False)
    unverified = await make_rider(db, world, name="duty-unverified", verified=False)
    tok = await api.token(rider)
    on = ok(await api.call(DUTY, {"d": True}, token=tok))
    assert on["isOnDuty"] is True and on["dutyChangedAt"] and on["user"]["id"] == str(rider["id"]) and on["verificationStatus"] == "VERIFIED"
    stamp = on["dutyChangedAt"]
    assert ok(await api.call(DUTY, {"d": True}, token=tok))["dutyChangedAt"] == stamp  # no change, no new timestamp
    assert code_of(await api.call(DUTY, {"d": True}, token=await api.token(unverified))) == "RIDER_NOT_VERIFIED"
    for role in ("admin_a", "wh1", "super", "shop"):
        assert code_of(await api.call(DUTY, {"d": True}, token=await api.token(world.users[role]))) == "FORBIDDEN"
    audit = await query_all(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.action == "rider.duty", T.audit_logs.c.actor_user_id == rider["id"]))
    assert [a["after_data"] for a in audit] == [{"onDuty": True}]
    # a rider carrying goods cannot go off duty
    order = await packed_order(api, db, world, 1, name="duty-order")
    admin, wh1 = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"])
    trip = ok(await assign(api, admin, plan([order], rider, warehouse=world.w1)))
    ok(await api.call(DUTY, {"d": False}, token=tok))  # assigned only: may leave (the trip stays theirs)
    ok(await api.call(DUTY, {"d": True}, token=tok))
    cartons = len(await query_all(db, select(PK.c.id).where(PK.c.order_id == uuid.UUID(order["order"]["id"]))))
    ok(await api.call(HANDOVER, {"t": trip["id"], "c": {"cartonCount": cartons}, "n": None, "k": key()}, token=wh1))
    assert code_of(await api.call(DUTY, {"d": False}, token=tok)) == "INVALID_STATE_TRANSITION"
    # earnings
    async with db.transaction() as c:
        for kind, amount, status in (("TRIP_FEE", "50.00", "ACCRUED"), ("BONUS", "25.50", "ACCRUED"), ("TRIP_FEE", "40.00", "PAID")):
            await c.execute(insert(T.rider_earnings).values(rider_user_id=rider["id"], trip_id=uuid.UUID(trip["id"]), earning_type=kind, amount=D(amount), status=status))
        await c.execute(insert(T.rider_earnings).values(rider_user_id=unverified["id"], earning_type="BONUS", amount=D("999.00"), status="ACCRUED"))
    d = ok(await api.call(DASH, {"f": None, "t": None}, token=tok))
    assert (d["totalAccrued"], d["totalPaid"]) == ("75.50", "40.00") and len(d["earnings"]) == 3 and {e["riderUser"]["id"] for e in d["earnings"]} == {str(rider["id"])}
    assert d["earnings"][0]["trip"]["id"] == trip["id"] and d["currentTrip"] == {"id": trip["id"], "status": "HANDED_OVER"}
    today = today_ist().isoformat()
    assert len(ok(await api.call(DASH, {"f": today, "t": today}, token=tok))["earnings"]) == 3
    assert ok(await api.call(DASH, {"f": "2000-01-01", "t": "2000-01-02"}, token=tok))["earnings"] == []
    empty = ok(await api.call(DASH, {"f": None, "t": None}, token=admin))  # staff have no rider dashboard
    assert empty["profile"] is None and empty["earnings"] == [] and empty["totalAccrued"] == "0.00"
    assert code_of(await api.call(DASH, {"f": None, "t": None}, token=wh1)) == "FORBIDDEN"
    assert code_of(await api.call(DASH, {"f": None, "t": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"


# ======================================================================================================================= listing
async def test_trips_are_listed_within_scope(api, db, world):
    riders = [await make_rider(db, world, name=f"list-{n}") for n in range(2)]
    admin, wh1, rider_tok = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"]), await api.token(riders[0])
    trips = []
    for n, (rider, day) in enumerate(((riders[0], 0), (riders[1], 1), (riders[0], 2))):
        o = await packed_order(api, db, world, 1, name=f"list-order-{n}")
        trips.append(ok(await assign(api, admin, plan([o], rider, warehouse=world.w1, date=today_ist() + timedelta(days=day)))))

    async def ids(token, f=None, after=None, n=50):
        r = ok(await api.call(TRIPS, {"f": f, "a": after, "n": n}, token=token))
        return r, [n["id"] for n in r["nodes"]]

    mine = {t["id"] for t in trips} & set((await ids(admin, {"ids": [t["id"] for t in trips]}))[1])
    assert mine == {t["id"] for t in trips}
    _, rider_ids = await ids(rider_tok)
    assert set(rider_ids) >= {trips[0]["id"], trips[2]["id"]} and trips[1]["id"] not in rider_ids  # a rider sees only their own trips
    _, wh = await ids(wh1, {"ids": [t["id"] for t in trips]})
    assert set(wh) == {t["id"] for t in trips} and (await ids(await api.token(world.users["admin_b"]), {"ids": [t["id"] for t in trips]}))[1] == []
    assert code_of(await api.call(TRIPS, {"f": {"warehouseId": str(world.w3)}, "a": None}, token=wh1)) == "NOT_FOUND"
    assert (await ids(admin, {"userId": str(riders[1]["id"]), "ids": [t["id"] for t in trips]}))[1] == [trips[1]["id"]]
    assert (await ids(admin, {"statuses": ["CANCELLED"], "ids": [t["id"] for t in trips]}))[1] == []
    assert (await ids(admin, {"search": trips[2]["tripNumber"].lower()}))[1] == [trips[2]["id"]]
    # paging by planned date: two at a time
    page, first = await ids(admin, {"ids": [t["id"] for t in trips]}, n=2)
    assert first == [trips[0]["id"], trips[1]["id"]] and page["pageInfo"]["hasNextPage"] is True and page["totalCount"] == 3
    _, rest = await ids(admin, {"ids": [t["id"] for t in trips]}, page["pageInfo"]["endCursor"], n=2)
    assert rest == [trips[2]["id"]]
    day = (today_ist() + timedelta(days=1)).isoformat()
    assert (await ids(admin, {"dateFrom": day, "dateTo": day, "ids": [t["id"] for t in trips]}))[1] == [trips[1]["id"]]
    assert code_of(await api.call(TRIPS, {"f": None, "a": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
