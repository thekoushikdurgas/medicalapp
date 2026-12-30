"""FR-INV-03 / FR-INV-10: opening a pick list, picking, second-person verification and packing, with stock and order state checked in the database."""
from __future__ import annotations

import uuid
from decimal import Decimal

import pytest
from sqlalchemy import delete, insert, select, update

from app.db import tables as T
from tests.conftest import code_of, make_user
from tests.order_helpers import (ALLOCATE, PACK, PK, PL, PI, RECORD, code, confirmed_order, fields, full_pick, order_status, CANCEL, CONFIRM, RESOLVE, active_units, add_batch, events, exposure, key, ok, open_exception, place, priced_product, reservations, trading_shop)
from tests.shop_helpers import query_all, query_one
from tests.stock_helpers import assert_reconciled, balance

pytestmark = pytest.mark.integration

D = Decimal
# ================================================================================================================ the whole flow
async def test_pick_verify_and_pack_moves_an_order_from_confirmed_to_packed(api, db, world):
    ctx = await confirmed_order(api, db, world, 6)
    o, early, late = ctx["order"], ctx["batches"][0], ctx["batches"][1]
    wh1, picker2 = await api.token(world.users["wh1"]), await api.token(await make_user(db, "WAREHOUSE", name="wh1b", scopes=[("WAREHOUSE", world.w1)]))
    k = key()
    pl = ok(await api.call(ALLOCATE, {"o": o["id"], "k": k}, token=wh1))
    assert pl["status"] == "OPEN" and pl["orderId"] == o["id"] and pl["warehouse"]["id"] == str(world.w1) and pl["order"]["status"] == "PICKING" and pl["assignedTo"] is None
    # the picker walks the shelves in FEFO order: the earlier-expiring batch first
    assert [(ln["reservation"]["batchId"], ln["reservation"]["quantity"], ln["status"], ln["pickedQty"]) for ln in pl["lines"]] == [(str(early), 4, "PENDING", 0), (str(late), 2, "PENDING", 0)]
    assert await order_status(db, o["id"]) == "PICKING"
    assert (await events(db, o["id"]))[-1] == "StockAllocated"
    ev = await query_one(db, select(T.outbox_events.c.payload).where(T.outbox_events.c.aggregate_id == uuid.UUID(o["id"]), T.outbox_events.c.event_type == "StockAllocated"))
    assert ev["payload"]["data"] == {"orderId": o["id"], "warehouseId": str(world.w1), "reservedUnits": 6, "shortUnits": 0}
    assert ok(await api.call(ALLOCATE, {"o": o["id"], "k": k}, token=wh1))["id"] == pl["id"]  # a retry returns the same list
    assert ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1))["id"] == pl["id"]  # and so does opening it again
    assert (await query_one(db, select(T.pick_lists.c.id).where(T.pick_lists.c.order_id == uuid.UUID(o["id"]))))

    # --- picking
    bad = await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": str(uuid.uuid4()), "pickedQty": 1}]}, token=wh1)
    assert code_of(bad) == "VALIDATION_FAILED" and fields(bad) == [("lines[0].reservationId", "NOT_ON_PICK_LIST")]
    first = pl["lines"][0]
    over = await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": first["reservationId"], "pickedQty": 5}]}, token=wh1)
    assert code_of(over) == "VALIDATION_FAILED"
    noreason = await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": first["reservationId"], "pickedQty": 3}]}, token=wh1)
    assert fields(noreason) == [("lines[0].shortReason", "REQUIRED")]
    dup = await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": first["reservationId"], "pickedQty": 4}] * 2}, token=wh1)
    assert fields(dup) == [("lines[1].reservationId", "DUPLICATE")]
    assert code_of(await api.call(RECORD, {"p": pl["id"], "l": []}, token=wh1)) == "VALIDATION_FAILED"
    picked = ok(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=wh1))
    assert picked["status"] == "IN_PROGRESS" and picked["assignedTo"] == str(world.users["wh1"]["id"]) and picked["startedAt"]
    assert [(ln["status"], ln["pickedQty"]) for ln in picked["lines"]] == [("PICKED", 4), ("PICKED", 2)]
    again = ok(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=wh1))  # recording the same picks changes nothing
    assert [(ln["status"], ln["pickedQty"]) for ln in again["lines"]] == [("PICKED", 4), ("PICKED", 2)]

    # --- verification and packing
    items = {i["product"]["sku"]: i["id"] for i in o["items"]}
    oi = items[ctx["prod"]["sku"]]

    def pkg(*rows, barcode=None, weight=1200):
        return {"barcode": barcode or code(), "weightGrams": weight, "items": [{"orderItemId": oi, "batchId": str(b), "quantity": q} for b, q in rows]}

    async def pack(packages, token=picker2, k=None):
        return await api.call(PACK, {"p": pl["id"], "g": packages, "k": k or key()}, token=token)

    assert code_of(await pack([pkg((early, 4), (late, 2))], token=wh1)) == "SEPARATION_OF_DUTIES"  # the picker cannot verify their own work
    assert code_of(await pack([pkg((early, 4), (late, 2))], token=await api.token(world.users["wh3"]))) == "NOT_FOUND"
    assert code_of(await pack([pkg((early, 4), (late, 2))], token=ctx["tok"])) == "FORBIDDEN"
    other = await add_batch(db, world, ctx["prod"], 5, days=150)  # a batch that was never allocated to this order
    r = await pack([pkg((other, 6))])
    assert fields(r) == [("packages[0].items[0].batchId", "NOT_ON_PICK_LIST")]  # FR-INV-10 AC1
    r = await pack([pkg((early, 4))])
    assert fields(r) == [("packages", "NOT_FULLY_PACKED")]  # AC2: a discrepancy sends the line back
    r = await pack([pkg((early, 5), (late, 2))])
    assert fields(r) == [("packages", "EXCEEDS_PICKED")]
    bad_code = await pack([pkg((early, 4), (late, 2), barcode="x")])
    assert code_of(bad_code) == "VALIDATION_FAILED" and fields(bad_code)[0][0] == "packages[0].barcode"  # barcode format
    assert code_of(await pack([pkg((early, 4), (late, 2), weight=0)])) == "VALIDATION_FAILED"
    assert code_of(await pack([])) == "VALIDATION_FAILED"
    assert ("packages[1].barcode", "DUPLICATE") in fields(await pack([pkg((early, 4), (late, 1), barcode="DUP-1"), pkg((late, 1), barcode="DUP-1")]))
    assert await order_status(db, o["id"]) == "PICKING" and (await query_one(db, select(PL.c.status).where(PL.c.id == uuid.UUID(pl["id"]))))["status"] == "IN_PROGRESS"  # no refusal changed anything
    assert await query_all(db, select(PK.c.id).where(PK.c.order_id == uuid.UUID(o["id"]))) == []

    c1, c2 = code(), code()
    k2 = key()
    cartons = [pkg((early, 4), (late, 1), barcode=c1, weight=2500), pkg((late, 1), barcode=c2, weight=800)]
    done = ok(await pack(cartons, k=k2))
    assert done["status"] == "PACKED" and done["verifiedBy"] == str(await _user_id(db, "wh1b")) and done["completedAt"] and done["order"]["status"] == "PACKED"
    assert [(ln["status"], ln["pickedQty"], ln["verifiedQty"]) for ln in done["lines"]] == [("VERIFIED", 4, 4), ("VERIFIED", 2, 2)]
    pkgs = await query_all(db, select(PK).where(PK.c.order_id == uuid.UUID(o["id"])).order_by(PK.c.package_no))
    assert [(p["package_no"], p["barcode"], p["weight_grams"]) for p in pkgs] == [(1, c1, 2500), (2, c2, 800)] and {p["packed_by"] for p in pkgs} == {await _user_id(db, "wh1b")}
    contents = await query_all(db, select(PI.c.package_id, PI.c.batch_id, PI.c.quantity))
    mine = [(c["batch_id"], c["quantity"]) for c in contents if c["package_id"] in {p["id"] for p in pkgs}]
    assert sorted(mine, key=lambda x: str(x)) == sorted([(early, 4), (late, 1), (late, 1)], key=lambda x: str(x))
    assert await order_status(db, o["id"]) == "PACKED" and (await events(db, o["id"]))[-3:] == ["OrderConfirmed", "StockAllocated", "OrderPacked"]
    ev = await query_one(db, select(T.outbox_events.c.payload).where(T.outbox_events.c.aggregate_id == uuid.UUID(o["id"]), T.outbox_events.c.event_type == "OrderPacked"))
    assert ev["payload"]["data"] == {"orderId": o["id"], "warehouseId": str(world.w1), "packageCount": 2}
    hist = await query_all(db, select(T.order_status_history.c.to_status).where(T.order_status_history.c.order_id == uuid.UUID(o["id"])).order_by(T.order_status_history.c.created_at))
    assert [h["to_status"] for h in hist] == ["PLACED", "CONFIRMED", "PICKING", "PACKED"]
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(pl["id"]), T.audit_logs.c.action == "pick_list.verify_pack"))
    assert audit["after_data"]["packages"] == 2 and audit["after_data"]["packedUnits"] == 6 and audit["warehouse_id"] == world.w1
    # stock stays reserved until handover; nothing left on-hand
    for b, n in ((early, 4), (late, 2)):
        bal = await balance(db, world.w1, b)
        assert bal["qty_reserved"] == n and bal["qty_on_hand"] >= n
        await assert_reconciled(db, world.w1, b)
    assert await active_units(db, ctx["prod"]["id"]) == 6 and await exposure(db, ctx["shop"]["shop_id"]) == D("672.00")
    # replay and refusals afterwards
    assert ok(await pack(cartons, k=k2))["id"] == pl["id"]  # a retry with the same key and input returns the result
    assert code_of(await pack([pkg((early, 4), (late, 2))], k=k2)) == "IDEMPOTENCY_KEY_REUSED"  # the same key with other input is refused
    assert len(await query_all(db, select(PK.c.id).where(PK.c.order_id == uuid.UUID(o["id"])))) == 2  # and nothing was packed twice
    assert code_of(await pack([pkg((early, 4), (late, 2))])) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=wh1)) == "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1)) == "INVALID_STATE_TRANSITION"  # no longer CONFIRMED


async def _user_id(db, name: str):
    return (await query_one(db, select(T.users.c.id).where(T.users.c.display_name == name).order_by(T.users.c.created_at.desc())))["id"]


# ============================================================================================================== short picks, gaps
async def test_short_pick_returns_the_missing_units_to_stock(api, db, world):
    ctx = await confirmed_order(api, db, world, 5, stock=[(10, 100)])
    o, batch = ctx["order"], ctx["batches"][0]
    wh1 = await api.token(world.users["wh1"])
    picker2 = await api.token(await make_user(db, "WAREHOUSE", name="wh1c", scopes=[("WAREHOUSE", world.w1)]))
    pl = ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1))
    (line,) = pl["lines"]
    oi = o["items"][0]["id"]
    # nothing picked yet: cannot verify
    r = await api.call(PACK, {"p": pl["id"], "g": [{"barcode": code(), "items": [{"orderItemId": oi, "batchId": str(batch), "quantity": 5}]}], "k": key()}, token=picker2)
    assert fields(r)[0] == ("pickListId", "PICK_INCOMPLETE")
    short = ok(await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": line["reservationId"], "pickedQty": 3, "shortReason": "Two boxes damaged"}]}, token=wh1))
    assert (short["lines"][0]["status"], short["lines"][0]["pickedQty"], short["lines"][0]["shortReason"]) == ("SHORT", 3, "Two boxes damaged")
    assert (await balance(db, world.w1, batch))["qty_reserved"] == 5  # still held until the carton is verified
    r = await api.call(PACK, {"p": pl["id"], "g": [{"barcode": code(), "items": [{"orderItemId": oi, "batchId": str(batch), "quantity": 5}]}], "k": key()}, token=picker2)
    assert fields(r) == [("packages", "EXCEEDS_PICKED")]
    assert (await balance(db, world.w1, batch))["qty_reserved"] == 5
    done = ok(await api.call(PACK, {"p": pl["id"], "g": [{"barcode": code(), "weightGrams": 900, "items": [{"orderItemId": oi, "batchId": str(batch), "quantity": 3}]}], "k": key()}, token=picker2))
    assert done["status"] == "PACKED" and (done["lines"][0]["status"], done["lines"][0]["verifiedQty"], done["lines"][0]["reservation"]["quantity"]) == ("VERIFIED", 3, 3)
    bal = await balance(db, world.w1, batch)
    assert bal["qty_reserved"] == 3 and bal["qty_on_hand"] == 10  # the 2 unpicked units are free again; on-hand is untouched
    await assert_reconciled(db, world.w1, batch)
    item = await query_one(db, select(T.order_items.c.allocated_qty, T.order_items.c.status).where(T.order_items.c.id == uuid.UUID(oi)))
    assert (item["allocated_qty"], item["status"]) == (3, "SHORT") and await order_status(db, o["id"]) == "PACKED"
    audit = await query_one(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.entity_id == uuid.UUID(pl["id"]), T.audit_logs.c.action == "pick_list.verify_pack"))
    assert audit["after_data"]["releasedShortUnits"] == 2 and audit["after_data"]["shortUnits"] == 2
    movement = await query_one(db, select(T.stock_movements.c.movement_type, T.stock_movements.c.reserved_delta).where(
        T.stock_movements.c.batch_id == batch, T.stock_movements.c.movement_type == "RELEASE_RESERVATION"))
    assert movement["reserved_delta"] == -2


async def test_nothing_picked_cannot_be_packed_and_an_administrator_can_cancel(api, db, world):
    ctx = await confirmed_order(api, db, world, 2, stock=[(5, 100)])
    o, batch = ctx["order"], ctx["batches"][0]
    wh1 = await api.token(world.users["wh1"])
    picker2 = await api.token(await make_user(db, "WAREHOUSE", name="wh1d", scopes=[("WAREHOUSE", world.w1)]))
    pl = ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1))
    line = pl["lines"][0]
    ok(await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": line["reservationId"], "pickedQty": 0, "shortReason": "Not on the shelf"}]}, token=wh1))
    r = await api.call(PACK, {"p": pl["id"], "g": [{"items": [{"orderItemId": o["items"][0]["id"], "batchId": str(batch), "quantity": 1}]}], "k": key()}, token=picker2)
    assert code_of(r) == "VALIDATION_FAILED" and ("pickListId", "NOTHING_PICKED") in fields(r)
    # once picking has started only an administrator may cancel
    for who in (ctx["tok"], wh1):
        assert code_of(await api.call(CANCEL, {"o": o["id"], "r": "Cannot supply it", "k": key()}, token=who)) == "INVALID_STATE_TRANSITION"
    assert await active_units(db, ctx["prod"]["id"]) == 2
    c = ok(await api.call(CANCEL, {"o": o["id"], "r": "Cannot supply it", "k": key()}, token=await api.token(world.users["admin_a"])))
    assert c["status"] == "CANCELLED"
    assert (await query_one(db, select(PL.c.status).where(PL.c.id == uuid.UUID(pl["id"]))))["status"] == "CANCELLED"
    assert await active_units(db, ctx["prod"]["id"]) == 0 and (await balance(db, world.w1, batch))["qty_reserved"] == 0 and await exposure(db, ctx["shop"]["shop_id"]) == D("0.00")
    await assert_reconciled(db, world.w1, batch)
    assert code_of(await api.call(RECORD, {"p": pl["id"], "l": [{"reservationId": line["reservationId"], "pickedQty": 2}]}, token=wh1)) == "INVALID_STATE_TRANSITION"
    audit = await query_one(db, select(T.audit_logs.c.after_data).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.cancel"))
    assert audit["after_data"]["releasedUnits"] == 2  # the effect on stock is explicit (FR-ORD-07)
    # a packed order cannot be cancelled here: the return-to-stock task does not exist yet (CR-P3-30)
    packed = await confirmed_order(api, db, world, 1, stock=[(3, 100)], name="packed-shop")
    p2 = ok(await api.call(ALLOCATE, {"o": packed["order"]["id"], "k": key()}, token=wh1))
    ok(await api.call(RECORD, {"p": p2["id"], "l": full_pick(p2)}, token=wh1))
    ok(await api.call(PACK, {"p": p2["id"], "g": [{"items": [{"orderItemId": packed["order"]["items"][0]["id"], "batchId": str(packed["batches"][0]), "quantity": 1}]}], "k": key()}, token=picker2))
    assert code_of(await api.call(CANCEL, {"o": packed["order"]["id"], "r": "Too late now", "k": key()}, token=await api.token(world.users["admin_a"]))) == "INVALID_STATE_TRANSITION"


async def test_barcodes_are_unique_across_orders(api, db, world):
    wh1 = await api.token(world.users["wh1"])
    picker2 = await api.token(await make_user(db, "WAREHOUSE", name="wh1e", scopes=[("WAREHOUSE", world.w1)]))
    shared = code("SHARED")
    for n in range(2):
        ctx = await confirmed_order(api, db, world, 1, stock=[(3, 100)], name=f"bc{n}")
        pl = ok(await api.call(ALLOCATE, {"o": ctx["order"]["id"], "k": key()}, token=wh1))
        ok(await api.call(RECORD, {"p": pl["id"], "l": full_pick(pl)}, token=wh1))
        r = await api.call(PACK, {"p": pl["id"], "g": [{"barcode": shared, "items": [{"orderItemId": ctx["order"]["items"][0]["id"], "batchId": str(ctx["batches"][0]), "quantity": 1}]}], "k": key()}, token=picker2)
        if n == 0:
            assert ok(r)["status"] == "PACKED"
        else:
            assert fields(r) == [("packages", "BARCODE_TAKEN")] and await order_status(db, ctx["order"]["id"]) == "PICKING"


# ============================================================================================================== partial confirmation
async def test_opening_picking_tops_up_stock_and_flags_what_is_still_short(api, db, world):
    async with db.transaction() as c:
        await c.execute(insert(T.warehouse_policies).values(warehouse_id=world.w2, allow_partial_fulfilment=True))
    try:
        wh2 = await api.token(await make_user(db, "WAREHOUSE", name="wh2", scopes=[("WAREHOUSE", world.w2)]))
        admin = await api.token(world.users["admin_a"])
        results = {}
        for name, restock in (("restocked", 10), ("still-short", 0)):
            shop = await trading_shop(db, world, home=world.w2, name=name)
            tok = await api.token(shop["user"])
            prod = await priced_product(db, world, stock=3, warehouse=world.w2)
            o = ok((await place(api, db, world, shop, tok, [(prod, 5)]))[1])
            assert o["status"] == "ON_HOLD"
            await api.call(RESOLVE, {"e": await open_exception(db, o["id"], "SHORT_STOCK"), "r": "Send what we have"}, token=admin)
            conf = ok(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=admin))
            assert conf["items"][0]["allocatedQty"] == 3 and conf["items"][0]["status"] == "SHORT"
            if restock:
                await add_batch(db, world, prod, restock, days=250, warehouse=world.w2)
            results[name] = (o, prod, ok(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh2)))
        o, prod, pl = results["restocked"]
        assert sum(ln["reservation"]["quantity"] for ln in pl["lines"]) == 5 and await active_units(db, prod["id"]) == 5
        assert (await query_all(db, select(T.order_exceptions.c.status).where(T.order_exceptions.c.order_id == uuid.UUID(o["id"])))) == [{"status": "RESOLVED"}]
        item = await query_one(db, select(T.order_items.c.allocated_qty, T.order_items.c.status).where(T.order_items.c.order_id == uuid.UUID(o["id"])))
        assert (item["allocated_qty"], item["status"]) == (5, "ALLOCATED")
        o, prod, pl = results["still-short"]
        assert sum(ln["reservation"]["quantity"] for ln in pl["lines"]) == 3
        exc = await query_one(db, select(T.order_exceptions.c.exception_type, T.order_exceptions.c.status).where(T.order_exceptions.c.order_id == uuid.UUID(o["id"]), T.order_exceptions.c.status == "OPEN"))
        assert exc["exception_type"] == "SHORT_STOCK"  # a person is told that two units are still missing
        ev = await query_one(db, select(T.outbox_events.c.payload).where(T.outbox_events.c.aggregate_id == uuid.UUID(o["id"]), T.outbox_events.c.event_type == "StockAllocated"))
        assert ev["payload"]["data"]["reservedUnits"] == 3 and ev["payload"]["data"]["shortUnits"] == 2
        assert (await events(db, o["id"])).count("OrderExceptionOpened") == 2
    finally:
        async with db.transaction() as c:
            await c.execute(delete(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w2))


async def test_only_confirmed_orders_in_scope_can_be_opened_for_picking(api, db, world):
    ctx = await confirmed_order(api, db, world, 2, stock=[(5, 100)])
    o = ctx["order"]
    wh1, wh3 = await api.token(world.users["wh1"]), await api.token(world.users["wh3"])
    for token in (ctx["tok"], await api.token(world.users["admin_a"]), await api.token(world.users["super"]), await api.token(world.users["rider1"])):
        assert code_of(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=token)) == "FORBIDDEN"
    assert code_of(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh3)) == "NOT_FOUND"
    assert code_of(await api.call(ALLOCATE, {"o": str(uuid.uuid4()), "k": key()}, token=wh1)) == "NOT_FOUND"
    assert code_of(await api.call(ALLOCATE, {"o": "nope", "k": key()}, token=wh1)) == "VALIDATION_FAILED"
    # an order that is not CONFIRMED has nothing to pick
    async with db.transaction() as c:
        await c.execute(update(T.orders).where(T.orders.c.id == uuid.UUID(o["id"])).values(status="ON_HOLD"))
    assert code_of(await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1)) == "INVALID_STATE_TRANSITION"
    # nothing reserved and nothing available: refused, nothing opened
    async with db.transaction() as c:
        await c.execute(update(T.orders).where(T.orders.c.id == uuid.UUID(o["id"])).values(status="CONFIRMED"))
        await c.execute(update(T.stock_reservations).where(T.stock_reservations.c.product_id == ctx["prod"]["id"]).values(status="RELEASED"))
        await c.execute(update(T.stock_balances).where(T.stock_balances.c.product_id == ctx["prod"]["id"]).values(qty_on_hand=0, qty_reserved=0))
    r = await api.call(ALLOCATE, {"o": o["id"], "k": key()}, token=wh1)
    assert code_of(r) == "INSUFFICIENT_STOCK"
    assert await query_all(db, select(PL.c.id).where(PL.c.order_id == uuid.UUID(o["id"]))) == []
    assert await order_status(db, o["id"]) == "CONFIRMED" and await reservations(db, o["id"]) is not None
