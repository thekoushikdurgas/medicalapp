"""FR-ORD-03 cart and FR-ORD-04 server-side quote through the API. Real database; the quote arithmetic is checked against figures worked out by hand."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import insert, select, update

from app.db import tables as T
from tests.conftest import code_of
from tests.order_helpers import GET_CART, QUOTE, SET_ITEM, fill_cart, make_quote, make_scheme, priced_product, trading_shop
from tests.shop_helpers import make_shop, query_all, query_one

pytestmark = pytest.mark.integration

D = Decimal


# ======================================================================================================================== cart
async def test_cart_lines_persist_and_validate(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a, b = await priced_product(db, world), await priced_product(db, world)
    empty = (await api.call(GET_CART, {"s": None}, token=tok))["data"]["cartItems"]
    assert empty["status"] == "OPEN" and empty["items"] == [] and empty["shopId"] == str(shop["shop_id"]) and empty["shop"]["id"] == str(shop["shop_id"])
    assert (await api.call(GET_CART, {"s": None}, token=tok))["data"]["cartItems"]["id"] == empty["id"]  # one open cart per shop, survives across calls

    cart = await fill_cart(api, tok, [(a, 3), (b, 5)])
    assert cart["id"] == empty["id"] and {i["product"]["sku"]: i["quantity"] for i in cart["items"]} == {a["sku"]: 3, b["sku"]: 5}
    again = (await api.call(SET_ITEM, {"p": str(a["id"]), "q": 3, "s": None}, token=tok))["data"]["setCartItem"]
    assert again["version"] == cart["version"]  # setting the same quantity changes nothing
    changed = (await api.call(SET_ITEM, {"p": str(a["id"]), "q": 7, "s": None}, token=tok))["data"]["setCartItem"]
    assert {i["product"]["sku"]: i["quantity"] for i in changed["items"]}[a["sku"]] == 7 and changed["version"] > cart["version"]
    removed = (await api.call(SET_ITEM, {"p": str(a["id"]), "q": 0, "s": None}, token=tok))["data"]["setCartItem"]
    assert [i["product"]["sku"] for i in removed["items"]] == [b["sku"]]
    assert (await api.call(SET_ITEM, {"p": str(a["id"]), "q": 0, "s": None}, token=tok))["data"]["setCartItem"]["items"] == removed["items"]  # removing what is not there is fine

    for bad in (-1, 100_001):
        assert code_of(await api.call(SET_ITEM, {"p": str(a["id"]), "q": bad, "s": None}, token=tok)) == "VALIDATION_FAILED"
    retired = await priced_product(db, world, status="DISCONTINUED")
    r = await api.call(SET_ITEM, {"p": str(retired["id"]), "q": 1, "s": None}, token=tok)
    assert code_of(r) == "PRODUCT_NOT_AVAILABLE" and r["errors"][0]["extensions"]["details"]["products"][0]["reason"] == "NOT_ACTIVE"
    assert code_of(await api.call(SET_ITEM, {"p": str(uuid.uuid4()), "q": 1, "s": None}, token=tok)) == "PRODUCT_NOT_AVAILABLE"


async def test_cart_access_rules(api, db, world):
    shop, other = await trading_shop(db, world, name="mine"), await trading_shop(db, world, name="theirs")
    tok, other_tok = await api.token(shop["user"]), await api.token(other["user"])
    prod = await priced_product(db, world)
    await fill_cart(api, tok, [(prod, 2)])
    # a shopkeeper reaches only their own shop; another shop does not exist for them
    assert code_of(await api.call(GET_CART, {"s": str(shop["shop_id"])}, token=other_tok)) == "NOT_FOUND"
    assert code_of(await api.call(SET_ITEM, {"p": str(prod["id"]), "q": 1, "s": str(shop["shop_id"])}, token=other_tok)) == "SCOPE_VIOLATION"
    # staff act for a shop in their scope and must say which
    admin_a, admin_b = await api.token(world.users["admin_a"]), await api.token(world.users["admin_b"])
    assert code_of(await api.call(GET_CART, {"s": None}, token=admin_a)) == "VALIDATION_FAILED"
    seen = (await api.call(GET_CART, {"s": str(shop["shop_id"])}, token=admin_a))["data"]["cartItems"]
    assert [i["quantity"] for i in seen["items"]] == [2]
    assert code_of(await api.call(GET_CART, {"s": str(shop["shop_id"])}, token=admin_b)) == "NOT_FOUND"
    assert code_of(await api.call(SET_ITEM, {"p": str(prod["id"]), "q": 1, "s": str(shop["shop_id"])}, token=admin_b)) == "SCOPE_VIOLATION"
    for role in ("super", "wh1", "rider1"):
        assert code_of(await api.call(GET_CART, {"s": str(shop["shop_id"])}, token=await api.token(world.users[role]))) == "FORBIDDEN"
    # a shop that may not trade has no cart (KYC, hold, licence)
    for kw, code in (({"kyc": "SUBMITTED"}, "KYC_NOT_VERIFIED"), ({"trade_hold": True}, "TRADE_HOLD"), ({"licence_valid_until": datetime.now().date() - timedelta(days=1)}, "LICENCE_EXPIRED")):
        blocked = await make_shop(db, **({"kyc": "VERIFIED"} | kw))
        assert code_of(await api.call(GET_CART, {"s": None}, token=await api.token(blocked["user"]))) == code, kw
        assert code_of(await api.call(SET_ITEM, {"p": str(prod["id"]), "q": 1, "s": None}, token=await api.token(blocked["user"]))) == code


# ======================================================================================================================= quote
async def test_quote_prices_schemes_and_gst_exactly(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a = await priced_product(db, world, price="100.00", rate="12.00", stock=50)
    b = await priced_product(db, world, price="33.33", rate="5.00", stock=30)
    await make_scheme(db, world, a, kind="PERCENT_DISCOUNT", min_qty=5, pct="10.00")
    await make_scheme(db, world, b, kind="BONUS_QUANTITY", min_qty=3, pct=None, bonus=1)
    await fill_cart(api, tok, [(a, 10), (b, 7)])
    q = await make_quote(api, tok, shop, "CREDIT")
    lines = {ln["product"]["sku"]: ln for ln in q["lines"]}
    la, lb = lines[a["sku"]], lines[b["sku"]]
    # A: 10 x 100.00 = 1000.00, 10% off = 100.00, taxable 900.00, GST 12% = 108.00, total 1008.00
    assert (la["unitPrice"], la["discountAmount"], la["taxableValue"], la["taxRate"], la["taxAmount"], la["lineTotal"], la["bonusQty"]) == ("100.00", "100.00", "900.00", "12.00", "108.00", "1008.00", 0)
    assert la["scheme"]["code"].startswith("SCH-")
    # B: 7 x 33.33 = 233.31, bonus 2 free units (7 // 3 = 2), GST 5% of 233.31 = 11.6655 -> 11.67, total 244.98
    assert (lb["discountAmount"], lb["taxableValue"], lb["taxAmount"], lb["lineTotal"], lb["bonusQty"]) == ("0.00", "233.31", "11.67", "244.98", 2)
    # header: subtotal 1233.31, discount 100.00, tax 119.67 -> 1252.98, rounded to whole rupees 1253.00 (round-off 0.02)
    assert (q["subtotal"], q["discountTotal"], q["taxTotal"], q["roundOff"], q["grandTotal"], q["currency"]) == ("1233.31", "100.00", "119.67", "0.02", "1253.00", "INR")
    assert D(q["grandTotal"]) == D(q["subtotal"]) - D(q["discountTotal"]) + D(q["taxTotal"]) + D(q["roundOff"])
    snap = q["pricingSnapshot"]
    assert snap["supplyType"] == "INTRA_STATE" and snap["placeOfSupply"] == "19" and snap["paymentMode"] == "CREDIT" and snap["deliveryCharge"] == "0.00"
    assert snap["gst"] == {"cgst": "59.84", "sgst": "59.83", "igst": "0.00"}  # 108.00 -> 54.00 + 54.00; 11.67 -> 5.84 + 5.83
    assert D(snap["gst"]["cgst"]) + D(snap["gst"]["sgst"]) == D(q["taxTotal"])
    assert q["status"] == "ACTIVE" and q["warehouse"]["id"] == str(world.w1) and snap["unavailable"] == []
    exp = datetime.fromisoformat(q["expiresAt"])
    assert timedelta(minutes=9) < exp - datetime.now(timezone.utc) <= timedelta(minutes=10, seconds=5)  # valid for 10 minutes

    # an address in another state is an inter-state supply: all tax is IGST
    far = await trading_shop(db, world, state="27", name="far")
    far_tok = await api.token(far["user"])
    await fill_cart(api, far_tok, [(a, 10), (b, 7)])
    fq = await make_quote(api, far_tok, far, "PREPAID")
    assert fq["taxTotal"] == "119.67" and fq["pricingSnapshot"]["supplyType"] == "INTER_STATE"
    assert fq["pricingSnapshot"]["gst"] == {"cgst": "0.00", "sgst": "0.00", "igst": "119.67"}


async def test_scheme_edges_and_warehouse_specific_scheme(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    a, b = await priced_product(db, world, price="10.00", rate="0.00"), await priced_product(db, world, price="10.00", rate="0.00")
    await make_scheme(db, world, a, min_qty=5, pct="10.00")  # applies everywhere
    await make_scheme(db, world, a, min_qty=5, pct="20.00", warehouse=world.w1)  # more specific: wins in warehouse 1 (schemes do not stack)
    await make_scheme(db, world, b, min_qty=5, pct="10.00", warehouse=world.w2)  # another warehouse: does not apply here
    await fill_cart(api, tok, [(a, 4), (b, 9)])
    lines = {ln["product"]["sku"]: ln for ln in (await make_quote(api, tok, shop, "PREPAID"))["lines"]}
    assert lines[a["sku"]]["discountAmount"] == "0.00" and lines[a["sku"]]["schemeId"] is None  # 4 is below the minimum of 5
    assert lines[b["sku"]]["discountAmount"] == "0.00" and lines[b["sku"]]["taxAmount"] == "0.00"
    await fill_cart(api, tok, [(a, 5)])
    q = await make_quote(api, tok, shop, "PREPAID")
    la = {ln["product"]["sku"]: ln for ln in q["lines"]}[a["sku"]]
    assert la["discountAmount"] == "10.00" and la["taxableValue"] == "40.00"  # 20% of 50.00
    # an ended scheme no longer applies
    async with db.transaction() as c:
        await c.execute(update(T.trade_schemes).where(T.trade_schemes.c.product_id == a["id"]).values(status="ENDED"))
    la = {ln["product"]["sku"]: ln for ln in (await make_quote(api, tok, shop, "PREPAID"))["lines"]}[a["sku"]]
    assert la["discountAmount"] == "0.00"


async def test_quote_refusals_and_supersession(api, db, world):
    shop = await trading_shop(db, world)
    tok = await api.token(shop["user"])
    assert code_of(await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": None}, token=tok)) == "VALIDATION_FAILED"  # empty cart
    a, unpriced = await priced_product(db, world, stock=10), await priced_product(db, world)
    await fill_cart(api, tok, [(a, 1)])
    first = await make_quote(api, tok, shop, "CREDIT")
    second = await make_quote(api, tok, shop, "CREDIT")
    states = {r["id"]: r["status"] for r in await query_all(db, select(T.quotes.c.id, T.quotes.c.status).where(T.quotes.c.id.in_([uuid.UUID(first["id"]), uuid.UUID(second["id"])])))}
    assert states[uuid.UUID(first["id"])] == "EXPIRED" and states[uuid.UUID(second["id"])] == "ACTIVE"  # a new quote replaces the old one
    # a product without a current trade price cannot be quoted, and the answer names it
    async with db.transaction() as c:
        await c.execute(update(T.product_prices).where(T.product_prices.c.product_id == unpriced["id"]).values(effective_to=datetime.now(timezone.utc) - timedelta(hours=1)))
    await fill_cart(api, tok, [(unpriced, 2)])
    r = await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": None}, token=tok)
    assert code_of(r) == "PRODUCT_NOT_AVAILABLE" and r["errors"][0]["extensions"]["details"]["products"] == [{"productId": str(unpriced["id"]), "reason": "NO_PRICE"}]
    await fill_cart(api, tok, [(unpriced, 0)])
    # the address must be the shop's own
    mine, theirs = shop["address_id"], (await trading_shop(db, world, name="neighbour"))["address_id"]
    assert code_of(await api.call(QUOTE, {"m": "CREDIT", "a": str(theirs), "s": None}, token=tok)) == "VALIDATION_FAILED"
    assert (await api.call(QUOTE, {"m": "CREDIT", "a": str(mine), "s": None}, token=tok))["data"]["quoteOrder"]["status"] == "ACTIVE"
    assert (await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": None}, token=tok))["data"]["quoteOrder"]["status"] == "ACTIVE"  # default address
    # a shop with no address cannot check out
    bare = await trading_shop(db, world, name="bare")
    async with db.transaction() as c:
        await c.execute(update(T.shop_addresses).where(T.shop_addresses.c.shop_id == bare["shop_id"]).values(status="INACTIVE"))
    bare_tok = await api.token(bare["user"])
    await fill_cart(api, bare_tok, [(a, 1)])
    assert code_of(await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": None}, token=bare_tok)) == "VALIDATION_FAILED"
    for role in ("super", "wh1"):
        assert code_of(await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": str(shop["shop_id"])}, token=await api.token(world.users[role]))) == "FORBIDDEN"


async def test_quote_serving_warehouse_credit_and_availability(api, db, world):
    # no home warehouse: the PIN code decides
    pin = "7" + uuid.uuid4().hex[:5].translate(str.maketrans("abcdef", "123456"))
    shop = await trading_shop(db, world, home=None, pincode=pin)
    async with db.transaction() as c:
        await c.execute(update(T.shops).where(T.shops.c.id == shop["shop_id"]).values(home_warehouse_id=None))
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, price="100.00", rate="0.00", stock=3, warehouse=world.w2)
    await fill_cart(api, tok, [(prod, 5)])
    assert code_of(await api.call(QUOTE, {"m": "CREDIT", "a": None, "s": None}, token=tok)) == "VALIDATION_FAILED"  # nobody serves this PIN code yet
    async with db.transaction() as c:
        await c.execute(insert(T.service_area_pincodes).values(pincode=pin, warehouse_id=world.w2))
    q = await make_quote(api, tok, shop, "CREDIT")
    assert q["warehouseId"] == str(world.w2)
    # stock is checked but a shortage does not block a quote: it is listed so the buyer sees it
    assert q["pricingSnapshot"]["unavailable"] == [{"productId": str(prod["id"]), "requested": 5, "available": 3}]
    # credit: limit 100000.00, nothing used
    assert q["availableCredit"] == "100000.00" and q["creditOk"] is True and q["pricingSnapshot"]["credit"]["decision"] == "OK"
    async with db.transaction() as c:
        await c.execute(update(T.credit_accounts).where(T.credit_accounts.c.shop_id == shop["shop_id"]).values(outstanding_balance=D("99700.00"), reserved_amount=D("200.00")))
    tight = await make_quote(api, tok, shop, "CREDIT")
    assert tight["availableCredit"] == "100.00" and tight["creditOk"] is False and tight["pricingSnapshot"]["credit"]["decision"] == "LIMIT_EXCEEDED"  # 500.00 needed
    assert tight["pricingSnapshot"]["credit"]["required"] == "500.00"
    cash = await make_quote(api, tok, shop, "PAY_ON_DELIVERY")
    assert cash["creditOk"] is True and cash["pricingSnapshot"]["credit"]["decision"] == "NOT_REQUIRED"
    # no credit terms at all
    free = await trading_shop(db, world, limit=None, name="nocredit")
    free_tok = await api.token(free["user"])
    await fill_cart(api, free_tok, [(prod, 1)])
    nq = await make_quote(api, free_tok, free, "CREDIT")
    assert nq["creditOk"] is False and nq["availableCredit"] is None and nq["pricingSnapshot"]["credit"]["decision"] == "NO_TERMS"
    # the quote rows are stored exactly as returned
    stored = await query_one(db, select(T.quotes).where(T.quotes.c.id == uuid.UUID(tight["id"])))
    assert stored["grand_total"] == D("500.00") and stored["credit_ok"] is False and stored["shop_id"] == shop["shop_id"]
