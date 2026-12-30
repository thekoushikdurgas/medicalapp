"""Cart, quote and order operations (FR-ORD-03..09). Thin handlers; rules in services/cart.py and services/orders.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import cart, orders
from app.services.users import user_record


@operation("cartItems")
async def cart_items(ctx: RequestContext, shopId: str | None = None):
    return await cart.get_cart(ctx, shopId=shopId)


@operation("setCartItem")
async def set_cart_item(ctx: RequestContext, productId: str, quantity: int, shopId: str | None = None):
    return await cart.set_item(ctx, productId=productId, quantity=quantity, shopId=shopId)


@operation("quoteOrder")
async def quote_order(ctx: RequestContext, paymentMode: str, deliveryAddressId: str | None = None, shopId: str | None = None):
    return await cart.quote(ctx, paymentMode=paymentMode, deliveryAddressId=deliveryAddressId, shopId=shopId)


@operation("createOrder")
async def create_order(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await orders.place_order(ctx, input=input, idempotencyKey=idempotencyKey)


@operation("orders")
async def list_orders(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await orders.list_orders(ctx, filter=filter, first=first, after=after)


@operation("cancelOrder")
async def cancel_order(ctx: RequestContext, orderId: str, reason: str, idempotencyKey: str):
    return await orders.cancel_order(ctx, orderId=orderId, reason=reason)


@operation("amendOrder")
async def amend_order(ctx: RequestContext, orderId: str, input: dict, idempotencyKey: str):
    return await orders.amend_order(ctx, orderId=orderId, input=input)


@operation("confirmOrder")
async def confirm_order(ctx: RequestContext, orderId: str, note: str | None = None):
    return await orders.confirm_order(ctx, orderId=orderId, note=note)


@operation("resolveOrderException")
async def resolve_order_exception(ctx: RequestContext, exceptionId: str, resolution: str):
    return await orders.resolve_exception(ctx, exceptionId=exceptionId, resolution=resolution)


@operation("reorderFromOrder")
async def reorder_from_order(ctx: RequestContext, orderId: str):
    return await orders.reorder(ctx, orderId=orderId)


# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "Cart": (("shop", "shopId", T.shops),),
    "CartItem": (("cart", "cartId", T.carts), ("product", "productId", T.products)),
    "Quote": (("shop", "shopId", T.shops), ("cart", "cartId", T.carts), ("warehouse", "warehouseId", T.warehouses)),
    "QuoteLine": (("quote", "quoteId", T.quotes), ("product", "productId", T.products), ("scheme", "schemeId", T.trade_schemes)),
    "Order": (("shop", "shopId", T.shops), ("warehouse", "warehouseId", T.warehouses), ("quote", "quoteId", T.quotes), ("deliveryAddress", "deliveryAddressId", T.shop_addresses)),
    "OrderItem": (("order", "orderId", T.orders), ("product", "productId", T.products), ("scheme", "schemeId", T.trade_schemes)),
    "OrderStatusEvent": (("order", "orderId", T.orders),),
    "OrderException": (("order", "orderId", T.orders),),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


@field("Cart", "items")
async def cart_lines(source: dict, ctx: RequestContext):
    CI = T.cart_items
    return await many(ctx, select(CI).where(CI.c.cart_id == source["id"]).order_by(CI.c.created_at, CI.c.id))


@field("Quote", "lines")
async def quote_lines(source: dict, ctx: RequestContext):
    QL, P = T.quote_lines, T.products
    return await many(ctx, select(QL).join(P, P.c.id == QL.c.product_id).where(QL.c.quote_id == source["id"]).order_by(P.c.sku, QL.c.id))


@field("Order", "items")
async def order_lines(source: dict, ctx: RequestContext):
    OI = T.order_items
    return await many(ctx, select(OI).where(OI.c.order_id == source["id"]).order_by(OI.c.line_no))


@field("Order", "statusHistory")
async def order_history(source: dict, ctx: RequestContext):
    H = T.order_status_history
    return await many(ctx, select(H).where(H.c.order_id == source["id"]).order_by(H.c.created_at, H.c.id))


@field("OrderStatusEvent", "actorUser")
async def history_actor(source: dict, ctx: RequestContext):
    if source.get("actorUserId") is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(T.users).where(T.users.c.id == source["actorUserId"]))).mappings().first()
        return await user_record(conn, row) if row else None
