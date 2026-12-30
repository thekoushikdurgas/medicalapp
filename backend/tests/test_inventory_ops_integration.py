"""FR-INV-02/04/05/06/09 through the API: summary, FEFO, ledger, adjustments, quarantine, reservations, reorder floors. Real database."""
from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import insert, select, update

from app.db import tables as T
from tests.catalogue_helpers import make_product, refs
from tests.conftest import code_of
from tests.shop_helpers import make_shop, query_all, query_one
from tests.stock_helpers import assert_reconciled, balance, make_batch, put_stock

pytestmark = pytest.mark.integration

SUMMARY = "query($w: ID!, $s: String){ warehouseInventorySummary(warehouseId:$w, search:$s, first: 100){ nodes{ product{ id name } onHand reserved quarantined available nearExpiryQty } pageInfo{ hasNextPage } } }"
FEFO = "query($w: ID!, $p: ID!){ batchesFefo(warehouseId:$w, productId:$p){ id warehouseId batchId qtyOnHand qtyReserved qtyQuarantined batch{ batchNo expiryDate } product{ id } warehouse{ id } } }"
MOVES = "query($f: ListFilter){ stockMovements(filter:$f, first: 50){ totalCount nodes{ id warehouseId batchId movementType qtyDelta reservedDelta quarantineDelta onHandAfter referenceType reasonCode actorUser{ id } batch{ batchNo } } } }"
ADJ_FIELDS = "id adjustmentNumber warehouseId batchId direction quantity reasonCode status requestedBy approvedBy postedMovementId version postedMovement{ id onHandAfter } batch{ id } warehouse{ id }"
CREATE_ADJ = "mutation($i: StockAdjustmentInput!, $k: String!){ createStockAdjustment(input:$i, idempotencyKey:$k){ " + ADJ_FIELDS + " } }"
DECIDE_ADJ = "mutation($a: ID!, $d: ReviewDecision!, $r: String){ approveStockAdjustment(adjustmentId:$a, decision:$d, reason:$r){ " + ADJ_FIELDS + " } }"
HOLD_FIELDS = "id warehouseId batchId quantity reason status outcome closedBy version batch{ batchNo } warehouse{ id }"
QUARANTINE = "mutation($i: QuarantineInput!, $k: String!){ quarantineStock(input:$i, idempotencyKey:$k){ " + HOLD_FIELDS + " } }"
RELEASE_Q = "mutation($h: ID!, $o: QuarantineOutcome!, $n: String){ releaseQuarantine(holdId:$h, outcome:$o, note:$n){ " + HOLD_FIELDS + " } }"
HOLDS = "query($f: ListFilter){ quarantineHolds(filter:$f, first: 50){ totalCount nodes{ id status quantity } } }"
RELEASE_RES = "mutation($r: ID!, $why: String!){ releaseReservation(reservationId:$r, reason:$why){ id status releasedReason quantity version warehouse{ id } batch{ id } } }"
SET_FLOOR = "mutation($w: ID!, $p: ID!, $f: Int!, $t: Int){ setReorderFloor(warehouseId:$w, productId:$p, floorQty:$f, targetQty:$t){ id warehouseId productId floorQty targetQty version product{ id } } }"
FLOORS = "query($w: ID!, $b: Boolean){ reorderFloors(warehouseId:$w, onlyBelowFloor:$b){ available belowFloor floor{ floorQty targetQty product{ id } } product{ id name } } }"


def key() -> str:
    return "inv-" + uuid.uuid4().hex


@pytest_asyncio.fixture
async def threshold(db):
    """inventory.adjustment_approval_value for one test (seeded as NULL; the setting is global, so it is restored)."""
    async def set_to(value):
        async with db.transaction() as c:
            await c.execute(update(T.system_settings).where(T.system_settings.c.key == "inventory.adjustment_approval_value").values(value=value))
    yield set_to
    await set_to(None)


async def prod(db, **kw):
    return await make_product(db, await refs(db), price=None, **kw)


# ---------------------------------------------------------------------------------------------------------------- summary / FEFO
async def test_summary_counts_and_scope(api, db, world):
    p = await prod(db, name="Summary Tablet")
    b1, b2, b3 = await make_batch(db, p["id"], days=400), await make_batch(db, p["id"], days=30), await make_batch(db, p["id"], days=300)
    await put_stock(db, world.w1, b1, p["id"], 50, reserved=10)
    await put_stock(db, world.w1, b2, p["id"], 20, quarantined=5)  # near expiry (30 days <= default window)
    await put_stock(db, world.w2, b3, p["id"], 99)  # another warehouse must not leak in
    wh1, admin_a, admin_b, sup = [await api.token(world.users[n]) for n in ("wh1", "admin_a", "admin_b", "super")]
    async with db.transaction() as c:
        near = (await c.execute(select(T.warehouse_policies.c.near_expiry_days).where(T.warehouse_policies.c.warehouse_id == world.w1))).scalar_one_or_none()
    r = await api.call(SUMMARY, {"w": str(world.w1), "s": "summary tab"}, token=wh1)
    (row,) = r["data"]["warehouseInventorySummary"]["nodes"]
    assert row["product"]["id"] == str(p["id"]) and (row["onHand"], row["reserved"], row["quarantined"], row["available"]) == (70, 10, 5, 55)
    assert row["nearExpiryQty"] == (15 if near is not None and near >= 30 else 0)  # the 20 units expiring in 30 days, less the 5 quarantined
    assert code_of(await api.call(SUMMARY, {"w": str(world.w1), "s": None}, token=await api.token(world.users["wh3"]))) == "NOT_FOUND"
    assert code_of(await api.call(SUMMARY, {"w": str(world.w1), "s": None}, token=admin_b)) == "NOT_FOUND"
    assert api and (await api.call(SUMMARY, {"w": str(world.w1), "s": "summary tab"}, token=admin_a))["data"]["warehouseInventorySummary"]["nodes"][0]["onHand"] == 70
    assert (await api.call(SUMMARY, {"w": str(world.w2), "s": "summary tab"}, token=sup))["data"]["warehouseInventorySummary"]["nodes"][0]["onHand"] == 99
    assert (await api.call(SUMMARY, {"w": str(world.w1), "s": "no such medicine zzz"}, token=wh1))["data"]["warehouseInventorySummary"]["nodes"] == []
    assert code_of(await api.call(SUMMARY, {"w": str(world.w1), "s": None}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
    assert code_of(await api.call(SUMMARY, {"w": str(world.w1), "s": "x" * 101}, token=wh1)) == "VALIDATION_FAILED"


async def test_fefo_order_and_eligibility(api, db, world):
    p = await prod(db)
    soon = await make_batch(db, p["id"], days=20, received_days_ago=5)
    later = await make_batch(db, p["id"], days=90, received_days_ago=1)
    tie_old = await make_batch(db, p["id"], days=90, received_days_ago=9)  # same expiry as `later`, received earlier -> first
    expired = await make_batch(db, p["id"], days=-1)
    held = await make_batch(db, p["id"], days=60)  # everything quarantined
    reserved_all = await make_batch(db, p["id"], days=70)
    for b, kw in ((soon, {}), (later, {}), (tie_old, {}), (expired, {}), (held, {"quarantined": 5}), (reserved_all, {"reserved": 5})):
        await put_stock(db, world.w1, b, p["id"], 5, **kw)
    wh1 = await api.token(world.users["wh1"])
    r = await api.call(FEFO, {"w": str(world.w1), "p": str(p["id"])}, token=wh1)
    got = [x["batchId"] for x in r["data"]["batchesFefo"]]
    assert got == [str(soon), str(tie_old), str(later)]  # expired, fully quarantined and fully reserved batches are never offered
    first = r["data"]["batchesFefo"][0]
    assert first["warehouse"]["id"] == str(world.w1) and first["product"]["id"] == str(p["id"]) and first["batch"]["expiryDate"] == str(date.today() + timedelta(days=20))
    assert len({x["id"] for x in r["data"]["batchesFefo"]}) == 3
    async with db.transaction() as c:  # the product's own minimum dispatch shelf life removes short-dated batches
        await c.execute(update(T.products).where(T.products.c.id == p["id"]).values(min_dispatch_shelf_life_days=45))
    r = await api.call(FEFO, {"w": str(world.w1), "p": str(p["id"])}, token=wh1)
    assert [x["batchId"] for x in r["data"]["batchesFefo"]] == [str(tie_old), str(later)]
    assert code_of(await api.call(FEFO, {"w": str(world.w1), "p": str(p["id"])}, token=await api.token(world.users["wh3"]))) == "NOT_FOUND"
    assert code_of(await api.call(FEFO, {"w": str(world.w1), "p": str(uuid.uuid4())}, token=wh1)) == "NOT_FOUND"


async def test_stock_movement_ledger_listing_and_scope(api, db, world):
    p = await prod(db)
    b = await make_batch(db, p["id"])
    await put_stock(db, world.w1, b, p["id"], 10, reserved=2)
    wh1, wh3, sup = await api.token(world.users["wh1"]), await api.token(world.users["wh3"]), await api.token(world.users["super"])
    r = await api.call(MOVES, {"f": {"warehouseId": str(world.w1), "productId": str(p["id"])}}, token=wh1)
    nodes = r["data"]["stockMovements"]["nodes"]
    assert [n["movementType"] for n in nodes] == ["OPENING_BALANCE", "RESERVE"] and nodes[0]["qtyDelta"] == 10 and nodes[1]["reservedDelta"] == 2 and nodes[1]["onHandAfter"] == 10
    assert nodes[0]["batch"]["batchNo"] and nodes[0]["actorUser"] is None
    assert (await api.call(MOVES, {"f": {"productId": str(p["id"]), "statuses": ["RESERVE"]}}, token=wh1))["data"]["stockMovements"]["totalCount"] == 1
    assert (await api.call(MOVES, {"f": {"productId": str(p["id"])}}, token=wh3))["data"]["stockMovements"]["totalCount"] == 0  # scope applies to totals as well
    assert code_of(await api.call(MOVES, {"f": {"warehouseId": str(world.w1)}}, token=wh3)) == "NOT_FOUND"
    assert (await api.call(MOVES, {"f": {"productId": str(p["id"]), "dateFrom": str(date.today()), "dateTo": str(date.today())}}, token=sup))["data"]["stockMovements"]["totalCount"] == 2
    assert (await api.call(MOVES, {"f": {"productId": str(p["id"]), "dateTo": str(date.today() - timedelta(days=1))}}, token=sup))["data"]["stockMovements"]["totalCount"] == 0
    assert code_of(await api.call(MOVES, {"f": {"dateFrom": "2026-01-02", "dateTo": "2026-01-01"}}, token=sup)) == "VALIDATION_FAILED"


# ----------------------------------------------------------------------------------------------------------------- adjustments
def adj(world, batch, **over):
    base = {"warehouseId": str(world.w1), "batchId": str(batch), "direction": "DECREASE", "quantity": 3, "reasonCode": "DAMAGE", "note": "dropped carton"}
    base.update(over)
    return base


async def test_adjustment_waits_for_a_different_approver_and_posts_once(api, db, world):
    p = await prod(db)
    b = await make_batch(db, p["id"], mrp="50.00")
    await put_stock(db, world.w1, b, p["id"], 10)
    wh1, admin_a, admin_b, sup = [await api.token(world.users[n]) for n in ("wh1", "admin_a", "admin_b", "super")]
    k = key()
    made = (await api.call(CREATE_ADJ, {"i": adj(world, b), "k": k}, token=wh1))["data"]["createStockAdjustment"]
    assert made["status"] == "PENDING_APPROVAL" and made["adjustmentNumber"].startswith("ADJ-WH-1-") and made["postedMovementId"] is None  # no threshold is set: approval always
    assert (await balance(db, world.w1, b))["qty_on_hand"] == 10  # nothing moved yet
    replay = await api.call(CREATE_ADJ, {"i": adj(world, b), "k": k}, token=wh1)
    assert replay["data"]["createStockAdjustment"]["id"] == made["id"] and replay["extensions"]["idempotentReplay"] is True
    assert code_of(await api.call(CREATE_ADJ, {"i": adj(world, b, quantity=4), "k": k}, token=wh1)) == "IDEMPOTENCY_KEY_REUSED"

    assert code_of(await api.call(DECIDE_ADJ, {"a": made["id"], "d": "APPROVE"}, token=wh1)) == "FORBIDDEN"  # warehouse staff cannot approve
    assert code_of(await api.call(DECIDE_ADJ, {"a": made["id"], "d": "APPROVE"}, token=admin_b)) == "NOT_FOUND"  # another branch cannot even see it
    done = (await api.call(DECIDE_ADJ, {"a": made["id"], "d": "APPROVE"}, token=admin_a))["data"]["approveStockAdjustment"]
    assert done["status"] == "POSTED" and done["approvedBy"] == str(world.users["admin_a"]["id"]) and done["postedMovement"]["onHandAfter"] == 7
    again = (await api.call(DECIDE_ADJ, {"a": made["id"], "d": "APPROVE"}, token=admin_a))["data"]["approveStockAdjustment"]
    assert again["postedMovementId"] == done["postedMovementId"] and (await balance(db, world.w1, b))["qty_on_hand"] == 7  # posted once
    assert code_of(await api.call(DECIDE_ADJ, {"a": made["id"], "d": "REJECT", "r": "too late"}, token=sup)) == "INVALID_STATE_TRANSITION"
    await assert_reconciled(db, world.w1, b)
    mv = await query_one(db, select(T.stock_movements).where(T.stock_movements.c.id == uuid.UUID(done["postedMovementId"])))
    assert mv["movement_type"] == "ADJUSTMENT_OUT" and mv["qty_delta"] == -3 and mv["reference_id"] == uuid.UUID(made["id"]) and mv["actor_user_id"] == world.users["admin_a"]["id"]
    actions = [a["action"] for a in await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(made["id"])).order_by(T.audit_logs.c.created_at))]
    assert actions == ["stock_adjustment.create", "stock_adjustment.post"]
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uuid.UUID(made["id"])))
    assert [e["event_type"] for e in ev] == ["StockAdjusted"] and ev[0]["payload"]["data"]["qtyDelta"] == -3


async def test_adjustment_rejection_separation_of_duties_and_validation(api, db, world):
    p = await prod(db)
    b = await make_batch(db, p["id"], mrp="50.00")
    await put_stock(db, world.w1, b, p["id"], 10, reserved=6)
    wh1, admin_a, sup = [await api.token(world.users[n]) for n in ("wh1", "admin_a", "super")]
    made = (await api.call(CREATE_ADJ, {"i": adj(world, b, quantity=2, reasonCode="THEFT"), "k": key()}, token=wh1))["data"]["createStockAdjustment"]
    assert code_of(await api.call(DECIDE_ADJ, {"a": made["id"], "d": "REJECT"}, token=admin_a)) == "VALIDATION_FAILED"  # a reason is needed to reject
    rej = (await api.call(DECIDE_ADJ, {"a": made["id"], "d": "REJECT", "r": "count again"}, token=admin_a))["data"]["approveStockAdjustment"]
    assert rej["status"] == "REJECTED" and rej["postedMovementId"] is None
    assert (await api.call(DECIDE_ADJ, {"a": made["id"], "d": "REJECT", "r": "count again"}, token=admin_a))["data"]["approveStockAdjustment"]["status"] == "REJECTED"
    assert code_of(await api.call(DECIDE_ADJ, {"a": made["id"], "d": "APPROVE"}, token=sup)) == "INVALID_STATE_TRANSITION"
    assert (await balance(db, world.w1, b))["qty_on_hand"] == 10

    async with db.transaction() as c:  # an adjustment raised by an administrator can never be approved by the same person
        own = (await c.execute(insert(T.stock_adjustments).values(adjustment_number="ADJ-T-" + uuid.uuid4().hex[:8], warehouse_id=world.w1, batch_id=b, product_id=p["id"], direction="INCREASE",
                                                                  quantity=1, reason_code="FOUND", requested_by=world.users["admin_a"]["id"]).returning(T.stock_adjustments.c.id))).scalar_one()
    assert code_of(await api.call(DECIDE_ADJ, {"a": str(own), "d": "APPROVE"}, token=admin_a)) == "SEPARATION_OF_DUTIES"

    bad = [({"quantity": 0}, "VALIDATION_FAILED"), ({"quantity": 1_000_001}, "VALIDATION_FAILED"), ({"reasonCode": "FOUND"}, "VALIDATION_FAILED"),  # FOUND with DECREASE
           ({"reasonCode": "OTHER", "note": None}, "VALIDATION_FAILED"), ({"direction": "INCREASE", "reasonCode": "DAMAGE"}, "VALIDATION_FAILED"),
           ({"quantity": 5}, "INSUFFICIENT_STOCK"),  # only 4 are free: 6 of the 10 are reserved
           ({"batchId": str(uuid.uuid4())}, "NOT_FOUND"), ({"warehouseId": str(world.w3)}, "SCOPE_VIOLATION")]
    for over, code in bad:
        assert code_of(await api.call(CREATE_ADJ, {"i": adj(world, b, **over), "k": key()}, token=wh1)) == code, over
    assert code_of(await api.call(CREATE_ADJ, {"i": adj(world, b), "k": key()}, token=admin_a)) == "FORBIDDEN"  # requesting is warehouse staff's job
    assert code_of(await api.call(CREATE_ADJ, {"i": adj(world, b)}, token=wh1)) is not None  # the key is mandatory
    inc = (await api.call(CREATE_ADJ, {"i": adj(world, b, direction="INCREASE", reasonCode="FOUND", quantity=5, note=None), "k": key()}, token=wh1))["data"]["createStockAdjustment"]
    assert inc["status"] == "PENDING_APPROVAL"


async def test_adjustment_at_or_below_the_threshold_posts_at_once(api, db, world, threshold):
    p = await prod(db)
    b = await make_batch(db, p["id"], mrp="50.00")
    await put_stock(db, world.w1, b, p["id"], 10)
    wh1 = await api.token(world.users["wh1"])
    await threshold("150.00")  # value = quantity x batch MRP
    small = (await api.call(CREATE_ADJ, {"i": adj(world, b, quantity=3), "k": key()}, token=wh1))["data"]["createStockAdjustment"]  # 3 x 50.00 = 150.00, at the limit
    assert small["status"] == "POSTED" and small["approvedBy"] is None and small["postedMovement"]["onHandAfter"] == 7
    big = (await api.call(CREATE_ADJ, {"i": adj(world, b, quantity=4), "k": key()}, token=wh1))["data"]["createStockAdjustment"]  # 200.00 is above it
    assert big["status"] == "PENDING_APPROVAL" and (await balance(db, world.w1, b))["qty_on_hand"] == 7
    r = await api.call(CREATE_ADJ, {"i": adj(world, b, quantity=1), "k": key()}, token=wh1)  # still within the limit and the stock is there
    assert r["data"]["createStockAdjustment"]["status"] == "POSTED"
    await assert_reconciled(db, world.w1, b)
    ev = await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id.in_([uuid.UUID(small["id"]), uuid.UUID(big["id"])])))
    assert [e["event_type"] for e in ev] == ["StockAdjusted"]  # only the posted one


# ------------------------------------------------------------------------------------------------------------------ quarantine
async def test_quarantine_hold_and_release_paths(api, db, world):
    p = await prod(db)
    b = await make_batch(db, p["id"])
    await put_stock(db, world.w1, b, p["id"], 10, reserved=3)
    wh1, wh3, admin_b = [await api.token(world.users[n]) for n in ("wh1", "wh3", "admin_b")]
    q = {"warehouseId": str(world.w1), "batchId": str(b), "quantity": 5, "reason": "DAMAGE", "note": "water damage"}
    assert code_of(await api.call(QUARANTINE, {"i": {**q, "quantity": 8}, "k": key()}, token=wh1)) == "INSUFFICIENT_STOCK"  # only 7 are free
    assert code_of(await api.call(QUARANTINE, {"i": q, "k": key()}, token=wh3)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(QUARANTINE, {"i": {**q, "quantity": 0}, "k": key()}, token=wh1)) == "VALIDATION_FAILED"
    k = key()
    hold = (await api.call(QUARANTINE, {"i": q, "k": k}, token=wh1))["data"]["quarantineStock"]
    assert hold["status"] == "ACTIVE" and hold["quantity"] == 5 and (await balance(db, world.w1, b))["qty_quarantined"] == 5
    assert (await api.call(QUARANTINE, {"i": q, "k": k}, token=wh1))["extensions"]["idempotentReplay"] is True
    assert (await balance(db, world.w1, b))["qty_quarantined"] == 5
    r = await api.call(FEFO, {"w": str(world.w1), "p": str(p["id"])}, token=wh1)
    assert r["data"]["batchesFefo"][0]["qtyQuarantined"] == 5

    assert code_of(await api.call(RELEASE_Q, {"h": hold["id"], "o": "RELEASE"}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(RELEASE_Q, {"h": hold["id"], "o": "RELEASE"}, token=admin_b)) == "FORBIDDEN"
    back = (await api.call(RELEASE_Q, {"h": hold["id"], "o": "RELEASE"}, token=wh1))["data"]["releaseQuarantine"]
    assert back["status"] == "RELEASED" and back["outcome"] == "RELEASE" and back["closedBy"] == str(world.users["wh1"]["id"])
    assert (await balance(db, world.w1, b)) | {} and (await balance(db, world.w1, b))["qty_quarantined"] == 0
    assert (await api.call(RELEASE_Q, {"h": hold["id"], "o": "RELEASE"}, token=wh1))["data"]["releaseQuarantine"]["status"] == "RELEASED"  # same decision again
    assert code_of(await api.call(RELEASE_Q, {"h": hold["id"], "o": "DESTROY", "n": "x"}, token=wh1)) == "INVALID_STATE_TRANSITION"

    hold2 = (await api.call(QUARANTINE, {"i": {**q, "quantity": 4, "reason": "RECALL"}, "k": key()}, token=wh1))["data"]["quarantineStock"]
    assert code_of(await api.call(RELEASE_Q, {"h": hold2["id"], "o": "DESTROY"}, token=wh1)) == "VALIDATION_FAILED"  # destroying needs a note
    gone = (await api.call(RELEASE_Q, {"h": hold2["id"], "o": "DESTROY", "n": "incinerated, ref 12"}, token=wh1))["data"]["releaseQuarantine"]
    assert gone["status"] == "DISPOSED"
    assert {k: v for k, v in (await balance(db, world.w1, b)).items() if k.startswith("qty")} == {"qty_on_hand": 6, "qty_reserved": 3, "qty_quarantined": 0}
    await assert_reconciled(db, world.w1, b)

    hold3 = (await api.call(QUARANTINE, {"i": {**q, "quantity": 2, "reason": "INSPECTION"}, "k": key()}, token=wh1))["data"]["quarantineStock"]
    assert (await api.call(RELEASE_Q, {"h": hold3["id"], "o": "RETURN_TO_SUPPLIER", "n": "debit note pending"}, token=wh1))["data"]["releaseQuarantine"]["status"] == "DISPOSED"
    listed = await api.call(HOLDS, {"f": {"warehouseId": str(world.w1), "productId": str(p["id"])}}, token=wh1)
    assert [n["status"] for n in listed["data"]["quarantineHolds"]["nodes"]] == ["RELEASED", "DISPOSED", "DISPOSED"]
    assert (await api.call(HOLDS, {"f": {"productId": str(p["id"]), "statuses": ["ACTIVE"]}}, token=wh1))["data"]["quarantineHolds"]["totalCount"] == 0
    assert (await api.call(HOLDS, {"f": {"productId": str(p["id"])}}, token=wh3))["data"]["quarantineHolds"]["totalCount"] == 0
    types = [m["movement_type"] for m in await query_all(db, select(T.stock_movements).where(T.stock_movements.c.batch_id == b).order_by(T.stock_movements.c.created_at))]
    assert types == ["OPENING_BALANCE", "RESERVE", "QUARANTINE", "RELEASE_QUARANTINE", "QUARANTINE", "WRITE_OFF", "QUARANTINE", "WRITE_OFF"]
    ev = [e["event_type"] for e in await query_all(db, select(T.outbox_events).where(T.outbox_events.c.aggregate_id.in_([uuid.UUID(h["id"]) for h in (hold, hold2, hold3)])).order_by(T.outbox_events.c.created_at))]
    assert ev.count("StockQuarantined") == 3 and ev.count("StockQuarantineReleased") == 3


async def test_expired_stock_cannot_be_released_back_to_sale(api, db, world):
    p = await prod(db)
    b = await make_batch(db, p["id"], days=10)
    await put_stock(db, world.w1, b, p["id"], 5)
    wh1 = await api.token(world.users["wh1"])
    hold = (await api.call(QUARANTINE, {"i": {"warehouseId": str(world.w1), "batchId": str(b), "quantity": 5, "reason": "EXPIRY"}, "k": key()}, token=wh1))["data"]["quarantineStock"]
    async with db.transaction() as c:
        await c.execute(update(T.stock_batches).where(T.stock_batches.c.id == b).values(expiry_date=date.today() - timedelta(days=1), manufactured_on=None))
    assert code_of(await api.call(RELEASE_Q, {"h": hold["id"], "o": "RELEASE"}, token=wh1)) == "BATCH_EXPIRED"
    assert (await balance(db, world.w1, b))["qty_quarantined"] == 5
    assert (await api.call(RELEASE_Q, {"h": hold["id"], "o": "DESTROY", "n": "expired"}, token=wh1))["data"]["releaseQuarantine"]["status"] == "DISPOSED"


# ----------------------------------------------------------------------------------------------------------------- reservations
async def reservation(db, world, *, qty=4, status="ACTIVE"):
    p = await prod(db)
    b = await make_batch(db, p["id"])
    await put_stock(db, world.w1, b, p["id"], 10, reserved=qty if status == "ACTIVE" else 0)
    shop = await make_shop(db, kyc="VERIFIED", name="res", home_warehouse=world.w1)
    async with db.transaction() as c:
        addr = (await c.execute(insert(T.shop_addresses).values(shop_id=shop["shop_id"], address_type="DELIVERY", line1="x", city="y", state_code="19", pincode="700001").returning(T.shop_addresses.c.id))).scalar_one()
        order = (await c.execute(insert(T.orders).values(order_number="O-" + uuid.uuid4().hex[:10], shop_id=shop["shop_id"], placed_by=shop["user"]["id"], warehouse_id=world.w1, status="CONFIRMED",
                                                         payment_mode="CREDIT", subtotal=Decimal("10.00"), tax_total=Decimal("1.20"), grand_total=Decimal("11.20"), delivery_address_id=addr,
                                                         delivery_address_snapshot={"line1": "x"}, placement_key="k-" + uuid.uuid4().hex).returning(T.orders.c.id))).scalar_one()
        item = (await c.execute(insert(T.order_items).values(order_id=order, line_no=1, product_id=p["id"], ordered_qty=qty, unit_price=Decimal("2.50"), taxable_value=Decimal("10.00"),
                                                             tax_rate=Decimal("12.00"), tax_amount=Decimal("1.20"), line_total=Decimal("11.20")).returning(T.order_items.c.id))).scalar_one()
        res = (await c.execute(insert(T.stock_reservations).values(order_item_id=item, warehouse_id=world.w1, batch_id=b, product_id=p["id"], quantity=qty, status=status)
                               .returning(T.stock_reservations.c.id))).scalar_one()
    return res, b


async def test_manual_release_of_a_reservation(api, db, world):
    res, b = await reservation(db, world)
    wh1, wh3, admin_a = await api.token(world.users["wh1"]), await api.token(world.users["wh3"]), await api.token(world.users["admin_a"])
    assert code_of(await api.call(RELEASE_RES, {"r": str(res), "why": "customer cancelled"}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(RELEASE_RES, {"r": str(res), "why": "customer cancelled"}, token=admin_a)) == "FORBIDDEN"
    assert code_of(await api.call(RELEASE_RES, {"r": str(res), "why": " "}, token=wh1)) == "VALIDATION_FAILED"
    out = (await api.call(RELEASE_RES, {"r": str(res), "why": "customer cancelled"}, token=wh1))["data"]["releaseReservation"]
    assert out["status"] == "RELEASED" and out["releasedReason"] == "customer cancelled" and out["batch"]["id"] == str(b)
    bal = await balance(db, world.w1, b)
    assert (bal["qty_on_hand"], bal["qty_reserved"]) == (10, 0)
    assert (await api.call(RELEASE_RES, {"r": str(res), "why": "again"}, token=wh1))["data"]["releaseReservation"]["releasedReason"] == "customer cancelled"  # no second release
    assert (await balance(db, world.w1, b))["qty_reserved"] == 0
    await assert_reconciled(db, world.w1, b)
    consumed, _ = await reservation(db, world, status="CONSUMED")
    assert code_of(await api.call(RELEASE_RES, {"r": str(consumed), "why": "x"}, token=wh1)) == "INVALID_STATE_TRANSITION"


# ---------------------------------------------------------------------------------------------------------------- reorder floors
async def test_reorder_floors_alert_when_available_is_at_or_below_the_floor(api, db, world):
    p1, p2 = await prod(db, name="Floor A"), await prod(db, name="Floor B")
    b1, b2 = await make_batch(db, p1["id"]), await make_batch(db, p2["id"])
    await put_stock(db, world.w1, b1, p1["id"], 20, reserved=5, quarantined=5)  # available 10
    await put_stock(db, world.w1, b2, p2["id"], 30)  # available 30
    admin_a, admin_b, wh1, sup = [await api.token(world.users[n]) for n in ("admin_a", "admin_b", "wh1", "super")]
    f1 = (await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": 10, "t": 40}, token=admin_a))["data"]["setReorderFloor"]
    assert (f1["floorQty"], f1["targetQty"], f1["version"]) == (10, 40, 1)
    again = (await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": 10, "t": 40}, token=admin_a))["data"]["setReorderFloor"]
    assert again["id"] == f1["id"] and again["version"] == 1  # retry changes nothing
    await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p2["id"]), "f": 29, "t": None}, token=sup)
    r = await api.call(FLOORS, {"w": str(world.w1), "b": False}, token=wh1)
    mine = {x["product"]["id"]: x for x in r["data"]["reorderFloors"] if x["product"]["id"] in (str(p1["id"]), str(p2["id"]))}
    assert mine[str(p1["id"])]["available"] == 10 and mine[str(p1["id"])]["belowFloor"] is True  # equal to the floor counts as low
    assert mine[str(p2["id"])]["available"] == 30 and mine[str(p2["id"])]["belowFloor"] is False
    low = await api.call(FLOORS, {"w": str(world.w1), "b": True}, token=wh1)
    assert str(p1["id"]) in {x["product"]["id"] for x in low["data"]["reorderFloors"]} and str(p2["id"]) not in {x["product"]["id"] for x in low["data"]["reorderFloors"]}
    await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": 9, "t": 40}, token=admin_a)  # floor moves below the stock -> alert clears
    assert (await api.call(FLOORS, {"w": str(world.w1), "b": True}, token=wh1))["data"]["reorderFloors"] == [] or str(p1["id"]) not in {
        x["product"]["id"] for x in (await api.call(FLOORS, {"w": str(world.w1), "b": True}, token=wh1))["data"]["reorderFloors"]}
    audits = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(f1["id"])).order_by(T.audit_logs.c.created_at))
    assert [a["action"] for a in audits] == ["reorder_floor.set", "reorder_floor.set"] and audits[1]["before_data"]["floorQty"] == 10

    assert code_of(await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": 10, "t": 40}, token=wh1)) == "FORBIDDEN"  # warehouse staff may only view
    assert code_of(await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": 10, "t": 40}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(FLOORS, {"w": str(world.w1), "b": False}, token=admin_b)) == "NOT_FOUND"
    for f, t in ((-1, None), (10, 9), (10_000_001, None)):
        assert code_of(await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(p1["id"]), "f": f, "t": t}, token=admin_a)) == "VALIDATION_FAILED", (f, t)
    assert code_of(await api.call(SET_FLOOR, {"w": str(world.w1), "p": str(uuid.uuid4()), "f": 1, "t": None}, token=admin_a)) == "NOT_FOUND"
