"""Builders for ordering tests: a trading shop (verified, with address and credit terms), priced products with stock, schemes."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func, insert, select, update

from app.db import tables as T
from tests.catalogue_helpers import make_product, make_tax_rate, refs
from tests.shop_helpers import PIN, STATE, make_shop, query_all, query_one
from tests.stock_helpers import make_batch, put_stock

CART = "id shopId status version items{ id productId quantity product{ id sku } } shop{ id }"
QUOTE_FIELDS = ("id shopId cartId warehouseId currency subtotal discountTotal taxTotal roundOff grandTotal availableCredit creditOk status expiresAt pricingSnapshot version "
                "warehouse{ id } lines{ productId quantity bonusQty unitPrice schemeId discountAmount taxableValue taxRate taxAmount lineTotal product{ sku } scheme{ id code } }")
ORDER_FIELDS = ("id orderNumber shopId placedBy onBehalf onBehalfReason warehouseId quoteId status paymentMode currency subtotal discountTotal taxTotal roundOff grandTotal deliveryAddressId "
                "deliveryAddressSnapshot placementKey creditCheck placedAt confirmedAt cancelledAt cancelReason notes version shop{ id } warehouse{ id } deliveryAddress{ id } "
                "items{ id lineNo productId orderedQty bonusQty allocatedQty unitPrice schemeId discountAmount taxableValue taxRate taxAmount lineTotal status product{ sku } } "
                "statusHistory{ fromStatus toStatus actorUserId reason actorUser{ id } }")

SET_ITEM = "mutation($p: ID!, $q: Int!, $s: ID){ setCartItem(productId:$p, quantity:$q, shopId:$s){ " + CART + " } }"
GET_CART = "query($s: ID){ cartItems(shopId:$s){ " + CART + " } }"
QUOTE = "mutation($m: PaymentMode!, $a: ID, $s: ID){ quoteOrder(paymentMode:$m, deliveryAddressId:$a, shopId:$s){ " + QUOTE_FIELDS + " } }"
CREATE_ORDER = "mutation($i: CreateOrderInput!, $k: String!){ createOrder(input:$i, idempotencyKey:$k){ " + ORDER_FIELDS + " } }"
ORDERS = "query($f: ListFilter){ orders(filter:$f, first: 50){ totalCount nodes{ id orderNumber status } } }"
CANCEL = "mutation($o: ID!, $r: String!, $k: String!){ cancelOrder(orderId:$o, reason:$r, idempotencyKey:$k){ " + ORDER_FIELDS + " } }"
AMEND = "mutation($o: ID!, $i: AmendOrderInput!, $k: String!){ amendOrder(orderId:$o, input:$i, idempotencyKey:$k){ " + ORDER_FIELDS + " } }"
CONFIRM = "mutation($o: ID!, $n: String){ confirmOrder(orderId:$o, note:$n){ " + ORDER_FIELDS + " } }"
RESOLVE = "mutation($e: ID!, $r: String!){ resolveOrderException(exceptionId:$e, resolution:$r){ id orderId exceptionType status resolvedBy resolvedAt resolution order{ id } } }"
REORDER = "mutation($o: ID!){ reorderFromOrder(orderId:$o){ " + CART + " } }"


def key() -> str:
    return "ord-" + uuid.uuid4().hex


async def trading_shop(db, world, *, limit: str | None = "100000.00", home: uuid.UUID | None = None, state: str = STATE, pincode: str = PIN, name: str = "buyer",
                       kyc: str = "VERIFIED", **kw) -> dict:
    """A verified shop with a delivery address and (optionally) approved credit terms."""
    shop = await make_shop(db, kyc=kyc, name=name, home_warehouse=home if home is not None else world.w1, **kw)
    async with db.transaction() as c:
        shop["address_id"] = (await c.execute(insert(T.shop_addresses).values(
            shop_id=shop["shop_id"], address_type="DELIVERY", line1="1 Test Road", city="Kolkata", state_code=state, pincode=pincode, is_default=True, status="CONFIRMED")
            .returning(T.shop_addresses.c.id))).scalar_one()
        if limit is not None:
            await c.execute(insert(T.credit_terms).values(shop_id=shop["shop_id"], credit_limit=Decimal(limit), payment_terms_days=30, approved_by=world.users["super"]["id"], reason="test"))
    return shop


async def priced_product(db, world, *, price: str = "100.00", rate: str = "12.00", mrp: str = "500.00", status: str = "ACTIVE", stock: int | None = None, days: int = 300,
                         warehouse: uuid.UUID | None = None) -> dict:
    ref = {**await refs(db), "tax": await make_tax_rate(db, rate)}
    prod = await make_product(db, ref, price=price, mrp=mrp, status=status, created_by=world.users["super"]["id"])
    prod["batches"] = []
    if stock:
        b = await make_batch(db, prod["id"], days=days)
        await put_stock(db, warehouse or world.w1, b, prod["id"], stock)
        prod["batches"].append(b)
    return prod


async def add_batch(db, world, prod: dict, qty: int, *, days: int, warehouse: uuid.UUID | None = None) -> uuid.UUID:
    b = await make_batch(db, prod["id"], days=days)
    await put_stock(db, warehouse or world.w1, b, prod["id"], qty)
    prod["batches"].append(b)
    return b


async def make_scheme(db, world, prod: dict, *, kind: str = "PERCENT_DISCOUNT", min_qty: int = 5, pct: str | None = "10.00", bonus: int | None = None, warehouse: uuid.UUID | None = None) -> uuid.UUID:
    async with db.transaction() as c:
        return (await c.execute(insert(T.trade_schemes).values(
            code="SCH-" + uuid.uuid4().hex[:8].upper(), name="Test scheme", scheme_type=kind, product_id=prod["id"], min_qty=min_qty, discount_pct=Decimal(pct) if pct else None, bonus_qty=bonus,
            warehouse_id=warehouse, valid_from=datetime.now(timezone.utc) - timedelta(days=1), status="ACTIVE", created_by=world.users["super"]["id"]).returning(T.trade_schemes.c.id))).scalar_one()


async def fill_cart(api, tok, items: list[tuple[dict, int]], shop_id=None) -> dict:
    last = None
    for prod, qty in items:
        last = await api.call(SET_ITEM, {"p": str(prod["id"]), "q": qty, "s": str(shop_id) if shop_id else None}, token=tok)
        assert "errors" not in last, last
    return last["data"]["setCartItem"]


async def make_quote(api, tok, shop, mode: str = "CREDIT", shop_id=None) -> dict:
    r = await api.call(QUOTE, {"m": mode, "a": str(shop["address_id"]), "s": str(shop_id) if shop_id else None}, token=tok)
    assert "errors" not in r, r
    return r["data"]["quoteOrder"]


def order_input(quote: dict, shop: dict, mode: str = "CREDIT", **over) -> dict:
    base = {"quoteId": quote["id"], "paymentMode": mode, "deliveryAddressId": str(shop["address_id"])}
    base.update(over)
    return base


async def expire_quote(db, quote_id: str) -> None:
    async with db.transaction() as c:
        await c.execute(update(T.quotes).where(T.quotes.c.id == uuid.UUID(quote_id)).values(expires_at=datetime.now(timezone.utc) - timedelta(minutes=1)))


# ---------------------------------------------------------------------------------------------------------------- shared flow helpers
R, RES, ORD, OI, OE = T.credit_accounts, T.stock_reservations, T.orders, T.order_items, T.order_exceptions


async def place(api, db, world, shop, tok, lines, mode: str = "CREDIT", *, k: str | None = None, **over):
    """Fill the cart, take a quote and place the order. Returns (quote, raw response)."""
    await fill_cart(api, tok, lines)
    q = await make_quote(api, tok, shop, mode)
    return q, await api.call(CREATE_ORDER, {"i": order_input(q, shop, mode, **over), "k": k or key()}, token=tok)


def ok(r: dict) -> dict:
    assert "errors" not in r, r
    return next(iter(r["data"].values()))


async def exposure(db, shop_id) -> Decimal:
    row = await query_one(db, select(R.c.reserved_amount).where(R.c.shop_id == shop_id))
    return row["reserved_amount"] if row else Decimal("0.00")


async def reservations(db, order_id) -> list[dict]:
    return await query_all(db, select(RES.c.batch_id, RES.c.quantity, RES.c.status, RES.c.expires_at).join(OI, OI.c.id == RES.c.order_item_id).where(OI.c.order_id == uuid.UUID(order_id))
                           .order_by(RES.c.created_at, RES.c.id))


async def open_exception(db, order_id, kind: str) -> str:
    row = await query_one(db, select(OE.c.id).where(OE.c.order_id == uuid.UUID(order_id), OE.c.exception_type == kind, OE.c.status == "OPEN"))
    assert row, f"no open {kind} exception"
    return str(row["id"])


async def events(db, order_id) -> list[str]:
    return [e["event_type"] for e in await query_all(db, select(T.outbox_events.c.event_type).where(T.outbox_events.c.aggregate_id == uuid.UUID(order_id)).order_by(T.outbox_events.c.created_at, T.outbox_events.c.id))]


async def active_units(db, product_id) -> int:
    return (await query_one(db, select(func.coalesce(func.sum(RES.c.quantity), 0).label("n")).where(RES.c.product_id == product_id, RES.c.status == "ACTIVE")))["n"]


# ---------------------------------------------------------------------------------------------------------------- pick/pack helpers
PICKLIST = ("id orderId warehouseId status assignedTo startedAt verifiedBy completedAt version order{ id status } warehouse{ id } "
            "lines{ id reservationId pickedQty verifiedQty status shortReason reservation{ id quantity status batchId batch{ id } orderItem{ id } } }")
ALLOCATE = "mutation($o: ID!, $k: String!){ allocateFefoAndPackOrder(orderId:$o, idempotencyKey:$k){ " + PICKLIST + " } }"
RECORD = "mutation($p: ID!, $l: [PickLineInput!]!){ recordPick(pickListId:$p, lines:$l){ " + PICKLIST + " } }"
PACK = "mutation($p: ID!, $g: [PackageInput!]!, $k: String!){ verifyAndPackOrder(pickListId:$p, packages:$g, idempotencyKey:$k){ " + PICKLIST + " } }"

PL, PLL, PK, PI = T.pick_lists, T.pick_list_lines, T.packages, T.package_items


def code(prefix: str = "CTN") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:10].upper()}"


def fields(r: dict) -> list[tuple[str, str]]:
    return [(f["path"], f["code"]) for f in r["errors"][0]["extensions"]["fields"]]


async def order_status(db, order_id: str) -> str:
    return (await query_one(db, select(T.orders.c.status).where(T.orders.c.id == uuid.UUID(order_id))))["status"]


async def confirmed_order(api, db, world, qty: int, *, stock: list[tuple[int, int]] = ((4, 100), (10, 200)), price: str = "100.00", name: str = "picker-shop"):
    """A CONFIRMED order for `qty` units of a product held in the given (quantity, days to expiry) batches."""
    shop = await trading_shop(db, world, name=name)
    tok = await api.token(shop["user"])
    prod = await priced_product(db, world, price=price)
    batches = [await add_batch(db, world, prod, n, days=d) for n, d in stock]
    o = ok((await place(api, db, world, shop, tok, [(prod, qty)]))[1])
    assert o["status"] == "CONFIRMED", o
    return {"shop": shop, "tok": tok, "prod": prod, "batches": batches, "order": o}


def full_pick(pl: dict) -> list[dict]:
    return [{"reservationId": ln["reservationId"], "pickedQty": ln["reservation"]["quantity"]} for ln in pl["lines"]]
