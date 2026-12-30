"""FR-ORD-05..09 and FR-CRD-03: placing, confirming, cancelling and amending orders, with stock and credit exposure checked in the database."""
from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import delete, func, insert, select, update

from app.db import tables as T
from tests.conftest import code_of
from tests.order_helpers import (
    AMEND,
    CANCEL,
    CONFIRM,
    CREATE_ORDER,
    GET_CART,
    OE,
    ORDERS,
    REORDER,
    RESOLVE,
    SET_ITEM,
    active_units,
    add_batch,
    events,
    expire_quote,
    exposure,
    fill_cart,
    key,
    make_quote,
    make_scheme,
    ok,
    open_exception,
    order_input,
    place,
    priced_product,
    reservations,
    trading_shop,
)
from tests.shop_helpers import query_all, query_one
from tests.stock_helpers import assert_reconciled, balance

pytestmark = pytest.mark.integration

D = Decimal
ORD, OI, RES = T.orders, T.order_items, T.stock_reservations


# ============================================================================================================== place: happy path
async def test_order_is_confirmed_with_fefo_stock_and_credit_exposure(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, price="100.00", rate="12.00")
    late = await add_batch(db, world, prod, 10, days=200)
    early = await add_batch(db, world, prod, 4, days=100)  # created second but expires first
    q, r = await place(api, db, world, shop, tok, [(prod, 6)])
    o = ok(r)
    assert o["status"] == "CONFIRMED" and o["grandTotal"] == "672.00" and o["paymentMode"] == "CREDIT" and o["onBehalf"] is False and o["currency"] == "INR"
    assert o["orderNumber"].startswith("ORD-") and o["shop"]["id"] == str(shop["shop_id"]) and o["warehouse"]["id"] == str(world.w1) and o["deliveryAddress"]["id"] == str(shop["address_id"])
    assert o["placedBy"] == str(shop["user"]["id"]) and o["confirmedAt"] and o["cancelledAt"] is None and o["quoteId"] == q["id"]
    assert o["deliveryAddressSnapshot"]["pincode"] and o["deliveryAddressSnapshot"]["city"] == "Kolkata"
    (item,) = o["items"]
    assert (item["orderedQty"], item["allocatedQty"], item["status"], item["unitPrice"], item["lineTotal"]) == (6, 6, "ALLOCATED", "100.00", "672.00")
    # FEFO: the earlier-expiring batch is used up first
    assert {(x["batch_id"], x["quantity"], x["status"]) for x in await reservations(db, o["id"])} == {(early, 4, "ACTIVE"), (late, 2, "ACTIVE")}
    assert (await balance(db, world.w1, early))["qty_reserved"] == 4 and (await balance(db, world.w1, late))["qty_reserved"] == 2
    for b in (early, late):
        await assert_reconciled(db, world.w1, b)
    assert await exposure(db, shop["shop_id"]) == D("672.00")  # credit is reserved for the order
    assert o["creditCheck"]["decision"] == "OK" and o["creditCheck"]["exposureReserved"] == "672.00" and o["creditCheck"]["available"] == "100000.00"
    assert [(h["fromStatus"], h["toStatus"]) for h in o["statusHistory"]] == [(None, "PLACED"), ("PLACED", "CONFIRMED")] and o["statusHistory"][0]["actorUser"]["id"] == str(shop["user"]["id"])
    assert await events(db, o["id"]) == ["OrderPlaced", "OrderConfirmed"]
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.place"))
    assert audit["after_data"]["status"] == "CONFIRMED" and audit["warehouse_id"] == world.w1 and audit["actor_user_id"] == shop["user"]["id"]
    # reservations time out after the warehouse's window (default 24 h); the cart is closed and the quote used
    assert timedelta(hours=23) < (await reservations(db, o["id"]))[0]["expires_at"] - datetime.now(timezone.utc) <= timedelta(hours=24, seconds=5)
    assert (await query_one(db, select(T.quotes.c.status).where(T.quotes.c.id == uuid.UUID(q["id"]))))["status"] == "CONSUMED"
    assert (await query_one(db, select(T.carts.c.status).where(T.carts.c.id == uuid.UUID(q["cartId"]))))["status"] == "CHECKED_OUT"
    fresh = ok(await api.call(GET_CART, {"s": None}, token=tok))
    assert fresh["status"] == "OPEN" and fresh["items"] == [] and fresh["id"] != q["cartId"]


async def test_prepaid_order_needs_no_credit(api, db, world):
    shop = await trading_shop(db, world, limit=None, name="cash")  # no credit terms at all
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=20)
    _, r = await place(api, db, world, shop, tok, [(prod, 2)], "PREPAID")
    o = ok(r)
    assert o["status"] == "CONFIRMED" and o["creditCheck"]["decision"] == "NOT_REQUIRED" and o["creditCheck"]["exposureReserved"] == "0.00"
    assert await exposure(db, shop["shop_id"]) == D("0.00")


# ======================================================================================================= place: idempotency & quotes
async def test_placing_is_idempotent_and_quotes_are_single_use(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=20)
    await fill_cart(api, tok, [(prod, 3)])
    q = await make_quote(api, tok, shop, "CREDIT")
    k = key()
    v = {"i": order_input(q, shop), "k": k}
    first = ok(await api.call(CREATE_ORDER, v, token=tok))
    again = ok(await api.call(CREATE_ORDER, v, token=tok))  # a retry returns the same order
    assert again["id"] == first["id"] and again["orderNumber"] == first["orderNumber"]
    assert (await query_one(db, select(func.count().label("n")).select_from(ORD).where(ORD.c.shop_id == shop["shop_id"])))["n"] == 1
    assert await active_units(db, prod["id"]) == 3 and await exposure(db, shop["shop_id"]) == first_total(first)  # nothing was reserved twice
    # the same key with different input is refused
    other = {"i": order_input(q, shop, notes="different"), "k": k}
    assert code_of(await api.call(CREATE_ORDER, other, token=tok)) == "IDEMPOTENCY_KEY_REUSED"
    # a used quote cannot place a second order
    assert code_of(await api.call(CREATE_ORDER, {"i": order_input(q, shop), "k": key()}, token=tok)) == "INVALID_STATE_TRANSITION"
    # no key, no order
    r = await api.call("mutation($i: CreateOrderInput!){ createOrder(input:$i, idempotencyKey:\"\"){ id } }", {"i": order_input(q, shop)}, token=tok)
    assert code_of(r) in ("IDEMPOTENCY_KEY_REQUIRED", "VALIDATION_FAILED")
    assert await active_units(db, prod["id"]) == 3


def first_total(o: dict) -> Decimal:
    return D(o["grandTotal"])


async def test_quote_must_match_the_order(api, db, world):
    shop, other = await trading_shop(db, world, name="a"), await trading_shop(db, world, name="b")
    tok, other_tok = await api.token(shop["user"]), await api.token(other["user"])
    prod = await priced_product(db, world, stock=20)
    await fill_cart(api, tok, [(prod, 2)])
    q = await make_quote(api, tok, shop, "CREDIT")

    async def attempt(inp, token=tok):
        r = await api.call(CREATE_ORDER, {"i": inp, "k": key()}, token=token)
        return code_of(r), [f["code"] for f in (r["errors"][0]["extensions"].get("fields") or [])] if r.get("errors") else []

    assert await attempt(order_input(q, shop, "PREPAID")) == ("VALIDATION_FAILED", ["QUOTE_MISMATCH"])  # priced for another payment mode
    assert await attempt(order_input(q, shop, deliveryAddressId=str(other["address_id"]))) == ("VALIDATION_FAILED", ["QUOTE_MISMATCH"])  # not the address it was priced for
    assert (await attempt(order_input(q, shop, quoteId=str(uuid.uuid4()))))[0] == "NOT_FOUND"
    assert (await attempt(order_input(q, shop), other_tok))[0] == "NOT_FOUND"  # another shop's quote does not exist for you
    assert (await attempt(order_input(q, shop, shopId=str(other["shop_id"]))))[0] == "SCOPE_VIOLATION"
    assert (await attempt(order_input(q, shop, notes="x" * 501)))[0] == "VALIDATION_FAILED"
    assert (await attempt(order_input(q, shop, onBehalfReason="because")))[0] == "VALIDATION_FAILED"  # a shopkeeper orders for themselves only
    assert (await query_one(db, select(func.count().label("n")).select_from(ORD).where(ORD.c.shop_id == shop["shop_id"])))["n"] == 0
    # the serving warehouse changed since the quote: ask again
    async with db.transaction() as c:
        await c.execute(update(T.shops).where(T.shops.c.id == shop["shop_id"]).values(home_warehouse_id=world.w2))
    assert await attempt(order_input(q, shop)) == ("VALIDATION_FAILED", ["QUOTE_MISMATCH"])


async def test_expired_quote_is_repriced_and_changed_totals_need_acceptance(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, price="100.00", rate="0.00", stock=50)
    await fill_cart(api, tok, [(prod, 4)])
    q = await make_quote(api, tok, shop, "CREDIT")
    await expire_quote(db, q["id"])
    same = ok(await api.call(CREATE_ORDER, {"i": order_input(q, shop), "k": key()}, token=tok))  # unchanged price: placed
    assert same["grandTotal"] == "400.00" and same["status"] == "CONFIRMED" and same["quoteId"] != q["id"]  # priced again on a new quote
    # the price moves while the quote is stale
    shop2 = await trading_shop(db, world, name="second")
    tok2 = await api.token(shop2["user"])
    await fill_cart(api, tok2, [(prod, 4)])
    q2 = await make_quote(api, tok2, shop2, "CREDIT")
    await expire_quote(db, q2["id"])
    async with db.transaction() as c:
        await c.execute(update(T.product_prices).where(T.product_prices.c.product_id == prod["id"]).values(trade_price=D("110.00")))
    r = await api.call(CREATE_ORDER, {"i": order_input(q2, shop2), "k": key()}, token=tok2)
    assert code_of(r) == "QUOTE_EXPIRED" and r["errors"][0]["extensions"]["details"] == {"oldGrandTotal": "400.00", "newGrandTotal": "440.00"}
    assert await exposure(db, shop2["shop_id"]) == D("0.00")
    accepted = ok(await api.call(CREATE_ORDER, {"i": order_input(q2, shop2, acceptChangedTotals=True), "k": key()}, token=tok2))
    assert accepted["grandTotal"] == "440.00" and accepted["items"][0]["unitPrice"] == "110.00" and accepted["status"] == "CONFIRMED"


async def test_trade_access_is_checked_when_placing(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=10)
    await fill_cart(api, tok, [(prod, 1)])
    q = await make_quote(api, tok, shop, "CREDIT")
    async with db.transaction() as c:  # KYC lapses between the quote and the order
        await c.execute(update(T.shops).where(T.shops.c.id == shop["shop_id"]).values(kyc_status="REJECTED"))
    assert code_of(await api.call(CREATE_ORDER, {"i": order_input(q, shop), "k": key()}, token=tok)) == "KYC_NOT_VERIFIED"
    assert await active_units(db, prod["id"]) == 0 and await exposure(db, shop["shop_id"]) == D("0.00")


# ================================================================================================================= place: on behalf
async def test_staff_place_orders_on_behalf_with_a_reason(api, db, world):
    shop = await trading_shop(db, world)
    prod = await priced_product(db, world, stock=20)
    admin, admin_b = await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"])
    sid = str(shop["shop_id"])
    await fill_cart(api, admin, [(prod, 2)], shop_id=sid)
    q = await make_quote(api, admin, shop, "CREDIT", shop_id=sid)
    inp = order_input(q, shop, shopId=sid)
    r = await api.call(CREATE_ORDER, {"i": inp, "k": key()}, token=admin)
    assert code_of(r) == "VALIDATION_FAILED" and r["errors"][0]["extensions"]["fields"][0]["code"] == "REQUIRED"  # the reason is mandatory
    assert code_of(await api.call(CREATE_ORDER, {"i": {**inp, "onBehalfReason": "Phone order"}, "k": key()}, token=admin_b)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(CREATE_ORDER, {"i": {**order_input(q, shop), "onBehalfReason": "Phone order"}, "k": key()}, token=admin)) == "VALIDATION_FAILED"  # which shop?
    for role in ("super", "wh1", "rider1"):
        assert code_of(await api.call(CREATE_ORDER, {"i": {**inp, "onBehalfReason": "x"}, "k": key()}, token=await api.token(world.users[role]))) == "FORBIDDEN"
    o = ok(await api.call(CREATE_ORDER, {"i": {**inp, "onBehalfReason": "Phone order from the owner"}, "k": key()}, token=admin))
    assert o["onBehalf"] is True and o["onBehalfReason"] == "Phone order from the owner" and o["placedBy"] == str(world.users["admin_a"]["id"]) and o["shop"]["id"] == sid
    assert o["status"] == "CONFIRMED" and o["statusHistory"][0]["reason"] == "Phone order from the owner"
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.place"))
    assert audit["reason"] == "Phone order from the owner" and audit["after_data"]["onBehalf"] is True


# ============================================================================================================ place: credit exceptions
async def test_credit_limit_exceeded_holds_the_order_until_a_person_decides(api, db, world):
    shop = await trading_shop(db, world, limit="500.00")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=20)
    _, r = await place(api, db, world, shop, tok, [(prod, 6)])  # 672.00 against 500.00
    o = ok(r)
    assert o["status"] == "ON_HOLD" and o["creditCheck"]["decision"] == "LIMIT_EXCEEDED" and o["creditCheck"]["required"] == "672.00" and o["creditCheck"]["exposureReserved"] == "0.00"
    assert o["items"][0]["allocatedQty"] == 0 and await reservations(db, o["id"]) == [] and await exposure(db, shop["shop_id"]) == D("0.00")  # nothing is held for an unapproved order
    assert await events(db, o["id"]) == ["OrderPlaced", "OrderExceptionOpened"] and [h["toStatus"] for h in o["statusHistory"]] == ["PLACED", "ON_HOLD"]
    eid = await open_exception(db, o["id"], "CREDIT_HOLD")
    admin, wh = await api.token(world.users["admin_a"]), await api.token(world.users["wh1"])
    # confirming is blocked while the exception is open
    r = await api.call(CONFIRM, {"o": o["id"], "n": None}, token=admin)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"]["openExceptions"] == ["CREDIT_HOLD"]
    assert code_of(await api.call(RESOLVE, {"e": eid, "r": "Approved by phone"}, token=wh)) == "FORBIDDEN"  # warehouse staff do not decide credit
    assert code_of(await api.call(RESOLVE, {"e": eid, "r": "Approved by phone"}, token=await api.token(world.users["admin_b"]))) == "NOT_FOUND"
    assert code_of(await api.call(RESOLVE, {"e": eid, "r": ""}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(RESOLVE, {"e": eid, "r": "x"}, token=tok)) == "FORBIDDEN"
    ex = ok(await api.call(RESOLVE, {"e": eid, "r": "Approved by phone"}, token=admin))
    assert ex["status"] == "RESOLVED" and ex["resolvedBy"] == str(world.users["admin_a"]["id"]) and ex["resolution"] == "Approved by phone" and ex["order"]["id"] == o["id"]
    assert ok(await api.call(RESOLVE, {"e": eid, "r": "again"}, token=admin))["resolution"] == "Approved by phone"  # resolving twice changes nothing
    done = ok(await api.call(CONFIRM, {"o": o["id"], "n": "ok to ship"}, token=admin))
    assert done["status"] == "CONFIRMED" and done["creditCheck"]["overridden"] is True and done["creditCheck"]["exposureReserved"] == "672.00"
    assert await exposure(db, shop["shop_id"]) == D("672.00") and await active_units(db, prod["id"]) == 6 and done["items"][0]["allocatedQty"] == 6
    assert [h["toStatus"] for h in done["statusHistory"]] == ["PLACED", "ON_HOLD", "CONFIRMED"] and done["statusHistory"][-1]["reason"] == "ok to ship"
    again = ok(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=admin))  # confirming twice reserves nothing twice
    assert again["status"] == "CONFIRMED" and await active_units(db, prod["id"]) == 6 and await exposure(db, shop["shop_id"]) == D("672.00")
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.confirm"))
    assert audit["after_data"]["creditOverride"] is True and audit["reason"] == "ok to ship"
    assert (await events(db, o["id"]))[-1] == "OrderConfirmed"


async def test_credit_hold_and_missing_terms_block_credit_orders(api, db, world):
    held = await trading_shop(db, world, name="held")
    async with db.transaction() as c:
        await c.execute(insert(T.credit_holds).values(shop_id=held["shop_id"], hold_type="MANUAL", reason="Cheque bounced", placed_by=world.users["super"]["id"]))
    free = await trading_shop(db, world, limit=None, name="noterms")
    prod = await priced_product(db, world, stock=30)
    for shop, decision in ((held, "CREDIT_HOLD"), (free, "NO_TERMS")):
        tok = await api.token(shop["user"])
        o = ok((await place(api, db, world, shop, tok, [(prod, 1)]))[1])
        assert o["status"] == "ON_HOLD" and o["creditCheck"]["decision"] == decision, decision
        assert (await open_exception(db, o["id"], "CREDIT_HOLD"))
        # prepaying is always possible
        o2 = ok((await place(api, db, world, shop, tok, [(prod, 1)], "PREPAID"))[1])
        assert o2["status"] == "CONFIRMED", decision


async def test_two_orders_cannot_both_spend_the_same_credit(api, db, world):
    shop = await trading_shop(db, world, limit="1000.00")  # room for one 672.00 order, not two
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=50)
    await fill_cart(api, tok, [(prod, 6)])
    first = await make_quote(api, tok, shop, "CREDIT")
    second = await make_quote(api, tok, shop, "CREDIT")  # replaces the first; the first is still accepted once re-priced
    results = await asyncio.gather(*(api.call(CREATE_ORDER, {"i": order_input(q, shop, acceptChangedTotals=True), "k": key()}, token=tok) for q in (first, second)))
    orders = [ok(r) for r in results]
    assert sorted(o["status"] for o in orders) == ["CONFIRMED", "ON_HOLD"]
    assert await exposure(db, shop["shop_id"]) == D("672.00") <= D("1000.00")  # never above the limit
    assert await active_units(db, prod["id"]) == 6  # the held order took no stock


# ================================================================================================================ place: short stock
async def test_short_stock_holds_the_order_and_confirm_waits_for_stock(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, price="100.00", rate="12.00", stock=3)
    other = await priced_product(db, world, stock=10)
    _, r = await place(api, db, world, shop, tok, [(prod, 5), (other, 2)])
    o = ok(r)
    # all or nothing: the line that could have been served is not reserved either
    assert o["status"] == "ON_HOLD" and await reservations(db, o["id"]) == [] and await exposure(db, shop["shop_id"]) == D("0.00") and await active_units(db, other["id"]) == 0
    assert {i["product"]["sku"]: (i["status"], i["allocatedQty"]) for i in o["items"]} == {prod["sku"]: ("SHORT", 0), other["sku"]: ("OPEN", 0)}
    assert o["creditCheck"]["short"] == [{"productId": str(prod["id"]), "requested": 5, "available": 3}]
    eid = await open_exception(db, o["id"], "SHORT_STOCK")
    wh, admin = await api.token(world.users["wh1"]), await api.token(world.users["admin_a"])
    assert code_of(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=wh))== "INVALID_STATE_TRANSITION"
    assert code_of(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=tok)) == "FORBIDDEN"
    assert code_of(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=await api.token(world.users["wh3"]))) == "NOT_FOUND"  # another warehouse's order
    assert ok(await api.call(RESOLVE, {"e": eid, "r": "Stock arriving tomorrow"}, token=wh))["status"] == "RESOLVED"  # warehouse staff may resolve shortages
    r = await api.call(CONFIRM, {"o": o["id"], "n": None}, token=admin)  # still short
    assert code_of(r) == "INSUFFICIENT_STOCK" and r["errors"][0]["extensions"]["details"]["short"] == [{"productId": str(prod["id"]), "requested": 5, "available": 3}]
    assert await reservations(db, o["id"]) == [] and await exposure(db, shop["shop_id"]) == D("0.00")  # the failed confirm changed nothing
    await add_batch(db, world, prod, 10, days=250)
    done = ok(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=wh))
    assert done["status"] == "CONFIRMED" and {i["product"]["sku"]: (i["status"], i["allocatedQty"]) for i in done["items"]} == {prod["sku"]: ("ALLOCATED", 5), other["sku"]: ("ALLOCATED", 2)}
    assert await exposure(db, shop["shop_id"]) == D("784.00") and done["creditCheck"]["overridden"] is False  # 500 + 200 = 700, + 12% = 784
    assert sorted(x["quantity"] for x in await reservations(db, o["id"])) == [2, 5]  # the new batch expires first (250 days against 300), so FEFO takes all 5 from it; plus 2 of the other product
    assert await active_units(db, prod["id"]) == 5


async def test_partial_fulfilment_policy_decides_what_confirm_may_reserve(api, db, world):
    async with db.transaction() as c:
        await c.execute(insert(T.warehouse_policies).values(warehouse_id=world.w2, allow_partial_fulfilment=True))
    try:
        shop = await trading_shop(db, world, home=world.w2, name="w2shop")
        tok = await api.token(shop["user"])
        some = await priced_product(db, world, stock=3, warehouse=world.w2)
        none = await priced_product(db, world, warehouse=world.w2)
        admin = await api.token(world.users["admin_a"])
        o = ok((await place(api, db, world, shop, tok, [(some, 5)]))[1])
        assert o["status"] == "ON_HOLD" and o["warehouse"]["id"] == str(world.w2)  # placing is never partial
        await api.call(RESOLVE, {"e": await open_exception(db, o["id"], "SHORT_STOCK"), "r": "Send what we have"}, token=admin)
        done = ok(await api.call(CONFIRM, {"o": o["id"], "n": None}, token=admin))
        assert done["status"] == "CONFIRMED" and (done["items"][0]["allocatedQty"], done["items"][0]["status"]) == (3, "SHORT")
        assert await exposure(db, shop["shop_id"]) == D("560.00")  # the full order value stays reserved until the shortfall is dealt with
        # nothing at all can be reserved: still refused, even with partial fulfilment
        o2 = ok((await place(api, db, world, shop, tok, [(none, 2)]))[1])
        await api.call(RESOLVE, {"e": await open_exception(db, o2["id"], "SHORT_STOCK"), "r": "go"}, token=admin)
        assert code_of(await api.call(CONFIRM, {"o": o2["id"], "n": None}, token=admin)) == "INSUFFICIENT_STOCK"
    finally:
        async with db.transaction() as c:
            await c.execute(delete(T.warehouse_policies).where(T.warehouse_policies.c.warehouse_id == world.w2))


async def test_only_stock_that_may_be_dispatched_is_reserved(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, days=5)  # stock too close to expiry for dispatch
    async with db.transaction() as c:
        await c.execute(update(T.products).where(T.products.c.id == prod["id"]).values(min_dispatch_shelf_life_days=30))
    old = await add_batch(db, world, prod, 8, days=10)
    good = await add_batch(db, world, prod, 4, days=90)
    o = ok((await place(api, db, world, shop, tok, [(prod, 4)]))[1])
    assert o["status"] == "CONFIRMED" and [(x["batch_id"], x["quantity"]) for x in await reservations(db, o["id"])] == [(good, 4)]
    assert (await balance(db, world.w1, old))["qty_reserved"] == 0  # the short-dated batch is never touched
    o2 = ok((await place(api, db, world, shop, tok, [(prod, 1)]))[1])
    assert o2["status"] == "ON_HOLD"  # the 8 old units do not count as available


# ================================================================================================================================ cancel
async def test_cancel_releases_stock_and_credit(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world)
    b1, b2 = await add_batch(db, world, prod, 4, days=100), await add_batch(db, world, prod, 10, days=200)
    o = ok((await place(api, db, world, shop, tok, [(prod, 6)]))[1])
    assert await exposure(db, shop["shop_id"]) == D("672.00")
    for bad in ("", "no"):
        assert code_of(await api.call(CANCEL, {"o": o["id"], "r": bad, "k": key()}, token=tok)) == "VALIDATION_FAILED"
    assert code_of(await api.call(CANCEL, {"o": o["id"], "r": "Changed my mind", "k": key()}, token=await api.token((await trading_shop(db, world, name="stranger"))["user"]))) == "NOT_FOUND"
    assert code_of(await api.call(CANCEL, {"o": o["id"], "r": "Not ours", "k": key()}, token=await api.token(world.users["admin_b"]))) == "NOT_FOUND"
    k = key()
    c = ok(await api.call(CANCEL, {"o": o["id"], "r": "Changed my mind", "k": k}, token=tok))
    assert c["status"] == "CANCELLED" and c["cancelReason"] == "Changed my mind" and c["cancelledAt"] and {i["status"] for i in c["items"]} == {"CANCELLED"} and c["items"][0]["allocatedQty"] == 0
    assert await exposure(db, shop["shop_id"]) == D("0.00") and await active_units(db, prod["id"]) == 0
    assert c["creditCheck"]["exposureReserved"] == "0.00" and [h["toStatus"] for h in c["statusHistory"]][-1] == "CANCELLED"
    for b in (b1, b2):
        assert (await balance(db, world.w1, b))["qty_reserved"] == 0
        await assert_reconciled(db, world.w1, b)
    assert {x["status"] for x in await reservations(db, o["id"])} == {"RELEASED"}
    assert (await events(db, o["id"]))[-1] == "OrderCancelled"
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.cancel"))
    assert audit["reason"] == "Changed my mind" and audit["after_data"]["releasedUnits"] == 6
    # repeating changes nothing: same key replays, a new key still finds it cancelled
    assert ok(await api.call(CANCEL, {"o": o["id"], "r": "Changed my mind", "k": k}, token=tok))["id"] == o["id"]
    assert ok(await api.call(CANCEL, {"o": o["id"], "r": "Again", "k": key()}, token=tok))["cancelReason"] == "Changed my mind"
    assert await exposure(db, shop["shop_id"]) == D("0.00")
    # the stock can be sold again
    assert ok((await place(api, db, world, shop, tok, [(prod, 14)]))[1])["status"] == "CONFIRMED"


async def test_cancelling_a_held_order_closes_its_exceptions_and_late_orders_cannot_be_cancelled(api, db, world):
    shop = await trading_shop(db, world, limit="100.00")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=10)
    held = ok((await place(api, db, world, shop, tok, [(prod, 2)]))[1])
    assert held["status"] == "ON_HOLD"
    c = ok(await api.call(CANCEL, {"o": held["id"], "r": "Too expensive", "k": key()}, token=tok))
    assert c["status"] == "CANCELLED"
    left = await query_all(db, select(OE.c.status, OE.c.resolution).where(OE.c.order_id == uuid.UUID(held["id"])))
    assert [(x["status"], x["resolution"]) for x in left] == [("RESOLVED", "ORDER_CANCELLED")]
    assert code_of(await api.call(CONFIRM, {"o": held["id"], "n": None}, token=await api.token(world.users["admin_a"]))) == "INVALID_STATE_TRANSITION"


async def test_orders_past_confirmation_are_locked(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=10)
    o = ok((await place(api, db, world, shop, tok, [(prod, 2)]))[1])
    async with db.transaction() as c:
        await c.execute(update(ORD).where(ORD.c.id == uuid.UUID(o["id"])).values(status="PICKING"))
    r = await api.call(CANCEL, {"o": o["id"], "r": "Too late now", "k": key()}, token=tok)
    assert code_of(r) == "INVALID_STATE_TRANSITION" and r["errors"][0]["extensions"]["details"] == {"from": "PICKING", "to": "CANCELLED"}
    item = o["items"][0]["id"]
    assert code_of(await api.call(AMEND, {"o": o["id"], "i": {"expectedVersion": 1, "reason": "Fewer please", "lines": [{"orderItemId": item, "newQuantity": 1}]}, "k": key()}, token=tok)) in (
        "INVALID_STATE_TRANSITION", "VERSION_CONFLICT")
    assert await active_units(db, prod["id"]) == 2 and await exposure(db, shop["shop_id"]) == D("224.00")


# ================================================================================================================================= amend
async def test_amend_reduces_lines_and_reprices_the_order(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a = await priced_product(db, world, price="100.00", rate="12.00", stock=50)
    b = await priced_product(db, world, price="33.33", rate="5.00", stock=50)
    await make_scheme(db, world, a, kind="PERCENT_DISCOUNT", min_qty=5, pct="10.00")
    await make_scheme(db, world, b, kind="BONUS_QUANTITY", min_qty=3, pct=None, bonus=1)
    o = ok((await place(api, db, world, shop, tok, [(a, 10), (b, 7)]))[1])
    assert o["grandTotal"] == "1253.00" and await exposure(db, shop["shop_id"]) == D("1253.00") and await active_units(db, b["id"]) == 9  # 7 + 2 bonus
    lines = {i["product"]["sku"]: i for i in o["items"]}
    # A 10 -> 4: below the scheme minimum, so the discount goes: 4 x 100 = 400 + 12% = 448.00.  B 7 -> 4: bonus 1, 4 x 33.33 = 133.32 + 5% (6.67) = 139.99
    am = ok(await api.call(AMEND, {"o": o["id"], "i": {"expectedVersion": o["version"], "reason": "Customer wants fewer", "lines": [
        {"orderItemId": lines[a["sku"]]["id"], "newQuantity": 4}, {"orderItemId": lines[b["sku"]]["id"], "newQuantity": 4}]}, "k": key()}, token=tok))
    new = {i["product"]["sku"]: i for i in am["items"]}
    assert (new[a["sku"]]["orderedQty"], new[a["sku"]]["discountAmount"], new[a["sku"]]["schemeId"], new[a["sku"]]["lineTotal"], new[a["sku"]]["allocatedQty"]) == (4, "0.00", None, "448.00", 4)
    assert (new[b["sku"]]["orderedQty"], new[b["sku"]]["bonusQty"], new[b["sku"]]["taxableValue"], new[b["sku"]]["taxAmount"], new[b["sku"]]["lineTotal"], new[b["sku"]]["allocatedQty"]) == (4, 1, "133.32", "6.67", "139.99", 5)
    assert D(am["grandTotal"]) == D(am["subtotal"]) - D(am["discountTotal"]) + D(am["taxTotal"]) + D(am["roundOff"])
    assert am["subtotal"] == "533.32" and am["taxTotal"] == "54.67" and am["grandTotal"] == "588.00"  # 400.00 + 133.32; tax 48.00 + 6.67 = 54.67 + 533.32 = 587.99 -> 588.00
    assert am["grandTotal"] == "588.00" and am["version"] > o["version"] and am["status"] == "CONFIRMED"
    # stock and exposure follow the new totals
    assert await active_units(db, a["id"]) == 4 and await active_units(db, b["id"]) == 5 and await exposure(db, shop["shop_id"]) == D("588.00")
    assert am["creditCheck"]["exposureReserved"] == "588.00" and am["statusHistory"][-1]["reason"] == "Amended: Customer wants fewer" and am["statusHistory"][-1]["toStatus"] == "CONFIRMED"
    assert (await events(db, o["id"]))[-1] == "OrderAmended"
    audit = await query_one(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(o["id"]), T.audit_logs.c.action == "order.amend"))
    assert audit["before_data"]["grandTotal"] == "1253.00" and audit["after_data"]["grandTotal"] == "588.00" and audit["after_data"]["releasedUnits"] == 10
    for batch in a["batches"] + b["batches"]:
        await assert_reconciled(db, world.w1, batch)


async def test_amend_rules(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a, b = await priced_product(db, world, stock=50), await priced_product(db, world, stock=50)
    o = ok((await place(api, db, world, shop, tok, [(a, 5), (b, 3)]))[1])
    ia, ib = {i["product"]["sku"]: i["id"] for i in o["items"]}[a["sku"]], {i["product"]["sku"]: i["id"] for i in o["items"]}[b["sku"]]
    v = o["version"]

    async def amend(lines, version=None, reason="Reducing the order", token=tok, k=None):
        return await api.call(AMEND, {"o": o["id"], "i": {"expectedVersion": version or v, "reason": reason, "lines": lines}, "k": k or key()}, token=token)

    def fields(r):
        return [(f["path"], f["code"]) for f in r["errors"][0]["extensions"]["fields"]]

    assert code_of(await amend([{"orderItemId": ia, "newQuantity": 6}])) == "VALIDATION_FAILED" and fields(await amend([{"orderItemId": ia, "newQuantity": 6}])) == [("input.lines[0].newQuantity", "INCREASE_NOT_ALLOWED")]
    assert fields(await amend([{"orderItemId": str(uuid.uuid4()), "newQuantity": 1}])) == [("input.lines[0].orderItemId", "NOT_ON_ORDER")]
    assert fields(await amend([{"orderItemId": ia, "newQuantity": 1}, {"orderItemId": ia, "newQuantity": 2}])) == [("input.lines[1].orderItemId", "DUPLICATE")]
    assert fields(await amend([{"orderItemId": ia, "newQuantity": -1}]))[0][1] != ""
    assert code_of(await amend([])) == "VALIDATION_FAILED"
    assert code_of(await amend([{"orderItemId": ia, "newQuantity": 1}], reason="")) == "VALIDATION_FAILED"
    r = await amend([{"orderItemId": ia, "newQuantity": 1}], version=v + 5)
    assert code_of(r) == "VERSION_CONFLICT" and r["errors"][0]["extensions"]["details"]["currentVersion"] == v
    assert code_of(await amend([{"orderItemId": ia, "newQuantity": 1}], token=await api.token(world.users["admin_b"]))) == "NOT_FOUND"
    assert code_of(await amend([{"orderItemId": ia, "newQuantity": 0}, {"orderItemId": ib, "newQuantity": 0}])) == "VALIDATION_FAILED"  # cancel the order instead
    assert await active_units(db, a["id"]) == 5 and await active_units(db, b["id"]) == 3  # none of the refusals changed anything
    same = ok(await amend([{"orderItemId": ia, "newQuantity": 5}]))  # no change: nothing happens, no new version
    assert same["version"] == v and (await events(db, o["id"])) == ["OrderPlaced", "OrderConfirmed"]
    # removing one line releases just that line
    k = key()
    one = ok(await amend([{"orderItemId": ib, "newQuantity": 0}], k=k))
    assert {i["product"]["sku"]: i["status"] for i in one["items"]} == {a["sku"]: "ALLOCATED", b["sku"]: "CANCELLED"} and one["grandTotal"] == "560.00"
    assert await active_units(db, b["id"]) == 0 and await exposure(db, shop["shop_id"]) == D("560.00")
    assert ok(await amend([{"orderItemId": ib, "newQuantity": 0}], k=k))["version"] == one["version"]  # the same request again is replayed
    assert fields(await amend([{"orderItemId": ib, "newQuantity": 0}], version=one["version"])) == [("input.lines[0].orderItemId", "LINE_CANCELLED")]
    assert await exposure(db, shop["shop_id"]) == D("560.00")
    assert ok(await api.call(CANCEL, {"o": o["id"], "r": "Cancelling the rest", "k": key()}, token=tok))["status"] == "CANCELLED"
    assert await exposure(db, shop["shop_id"]) == D("0.00") and await active_units(db, a["id"]) == 0


async def test_amending_a_held_order_reserves_nothing(api, db, world):
    shop = await trading_shop(db, world, limit="100.00")
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, stock=20)
    o = ok((await place(api, db, world, shop, tok, [(prod, 4)]))[1])
    assert o["status"] == "ON_HOLD"
    am = ok(await api.call(AMEND, {"o": o["id"], "i": {"expectedVersion": o["version"], "reason": "Smaller order", "lines": [{"orderItemId": o["items"][0]["id"], "newQuantity": 1}]}, "k": key()}, token=tok))
    assert am["status"] == "ON_HOLD" and am["grandTotal"] == "112.00" and await active_units(db, prod["id"]) == 0 and await exposure(db, shop["shop_id"]) == D("0.00")


# ================================================================================================================================ listing
async def test_orders_are_listed_within_scope_and_filtered(api, db, world):
    s1, s2 = await trading_shop(db, world, name="one"), await trading_shop(db, world, name="two", home=world.w2)
    t1, t2 = await api.token(s1["user"]), await api.token(s2["user"])
    prod = await priced_product(db, world, stock=20)
    p2 = await priced_product(db, world, stock=20, warehouse=world.w2)
    o1 = ok((await place(api, db, world, s1, t1, [(prod, 1)]))[1])
    o2 = ok((await place(api, db, world, s2, t2, [(p2, 1)]))[1])
    ok(await api.call(CANCEL, {"o": o2["id"], "r": "Mistake made", "k": key()}, token=t2))

    async def ids(token, f=None):
        r = ok(await api.call(ORDERS, {"f": f}, token=token))
        return {n["id"] for n in r["nodes"]}

    assert await ids(t1) == {o1["id"]} and await ids(t2) == {o2["id"]}  # a shop sees only its own
    assert code_of(await api.call(ORDERS, {"f": {"shopId": str(s2["shop_id"])}}, token=t1)) == "NOT_FOUND"
    both = {"ids": [o1["id"], o2["id"]]}  # the session holds many orders by now; ask for these two so paging cannot hide them
    assert await ids(await api.token(world.users["admin_a"]), both) == {o1["id"], o2["id"]}  # branch A covers both warehouses
    wh1, admin_b = await api.token(world.users["wh1"]), await api.token(world.users["admin_b"])
    assert await ids(wh1, both) == {o1["id"]} and not await ids(admin_b, both)
    assert await ids(await api.token(world.users["admin_a"]), {"statuses": ["CANCELLED"], "shopId": str(s2["shop_id"])}) == {o2["id"]}
    assert await ids(await api.token(world.users["admin_a"]), {"warehouseId": str(world.w1), "statuses": ["CONFIRMED"]}) >= {o1["id"]} and o2["id"] not in await ids(await api.token(world.users["admin_a"]), {"warehouseId": str(world.w1)})
    assert await ids(await api.token(world.users["super"]), {"search": o1["orderNumber"].lower()}) == {o1["id"]}
    assert await ids(await api.token(world.users["super"]), {"ids": [o2["id"]]}) == {o2["id"]}
    assert code_of(await api.call(ORDERS, {"f": {"warehouseId": str(world.w3)}}, token=wh1)) in ("SCOPE_VIOLATION", "NOT_FOUND")
    assert code_of(await api.call(ORDERS, {"f": None}, token=await api.token(world.users["rider1"]))) == "FORBIDDEN"
    today = datetime.now(timezone.utc).date().isoformat()
    assert o1["id"] in await ids(await api.token(world.users["super"]), {"dateFrom": today, "dateTo": today, "ids": [o1["id"]]})
    assert await ids(await api.token(world.users["super"]), {"dateTo": "2000-01-01", "ids": [o1["id"]]}) == set()


# ================================================================================================================================ reorder
async def test_reorder_copies_products_not_prices(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a, b = await priced_product(db, world, price="100.00", stock=50), await priced_product(db, world, price="50.00", stock=50)
    o = ok((await place(api, db, world, shop, tok, [(a, 3), (b, 2)]))[1])
    await fill_cart(api, tok, [(a, 1)])  # the new cart already has some of product A
    cart = ok(await api.call(REORDER, {"o": o["id"]}, token=tok))
    assert {i["product"]["sku"]: i["quantity"] for i in cart["items"]} == {a["sku"]: 4, b["sku"]: 2}  # merged, not replaced
    async with db.transaction() as c:
        await c.execute(update(T.products).where(T.products.c.id == b["id"]).values(status="DISCONTINUED"))
        await c.execute(update(T.product_prices).where(T.product_prices.c.product_id == a["id"]).values(trade_price=D("120.00")))
    cart = ok(await api.call(REORDER, {"o": o["id"]}, token=tok))
    assert {i["product"]["sku"]: i["quantity"] for i in cart["items"]} == {a["sku"]: 7, b["sku"]: 4}  # an unsellable product stays in the cart ...
    r = await api.call("mutation($m: PaymentMode!){ quoteOrder(paymentMode:$m){ id } }", {"m": "CREDIT"}, token=tok)
    assert code_of(r) == "PRODUCT_NOT_AVAILABLE" and r["errors"][0]["extensions"]["details"]["products"] == [{"productId": str(b["id"]), "reason": "NOT_ACTIVE"}]  # ... and the quote says why
    await api.call(SET_ITEM, {"p": str(b["id"]), "q": 0, "s": None}, token=tok)
    q = ok(await api.call("mutation($m: PaymentMode!){ quoteOrder(paymentMode:$m){ lines{ unitPrice quantity } grandTotal } }", {"m": "CREDIT"}, token=tok))
    assert q["lines"] == [{"unitPrice": "120.00", "quantity": 7}]  # priced afresh, not at the old 100.00
    # not another shop's order, and not for staff
    other = await api.token((await trading_shop(db, world, name="other"))["user"])
    assert code_of(await api.call(REORDER, {"o": o["id"]}, token=other)) == "NOT_FOUND"
    assert code_of(await api.call(REORDER, {"o": o["id"]}, token=await api.token(world.users["admin_a"]))) == "FORBIDDEN"
