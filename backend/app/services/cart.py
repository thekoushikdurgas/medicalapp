"""Cart and server-side quote (FR-ORD-03, FR-ORD-04).

The cart holds products and quantities only, never prices. A quote prices the cart now (trade price, scheme, GST split, serving warehouse, credit feasibility)
and is valid for 10 minutes; a newer quote for the same cart supersedes the older one. Who may act: a SHOPKEEPER for their own shop, an ADMIN for a shop in
their scope; both only while the shop may trade (KYC, licence, hold).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select, text, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import allocation, credit
from app.services.pricing import Totals, fmt, price_items
from app.services.shops import own_shop, parse_uuid, require_trade_access, staff_shop
from app.services.validate import Problems

C, CI, Q, QL, SA, P = T.carts, T.cart_items, T.quotes, T.quote_lines, T.shop_addresses, T.products
MAX_QTY = 100_000
MAX_CART_LINES = 200
QUOTE_TTL = timedelta(minutes=10)


def now() -> datetime:
    return datetime.now(timezone.utc)


async def resolve_shop(ctx: RequestContext, raw_shop_id: str | None, *, write: bool, lock: bool = False) -> Any:
    """The shop an operation acts on, with the caller's access checked and the shop's trade access enforced."""
    p, conn = ctx.principal, ctx.tx
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p, shop_id=parse_uuid(raw_shop_id, "shopId") if raw_shop_id else None, owner_only=False, read=not write, lock=lock)
    else:
        if not raw_shop_id:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("shopId", "REQUIRED", "Say which shop this is for.")])
        shop = await staff_shop(conn, p, parse_uuid(raw_shop_id, "shopId"), read=not write, lock=lock)
    await require_trade_access(conn, shop)
    return shop


# ======================================================================================================================== cart
async def open_cart(conn, shop_id: uuid.UUID, actor: uuid.UUID, *, lock: bool = False) -> Any:
    """The shop's single OPEN cart, created on first use."""
    await conn.execute(pg_insert(C).values(shop_id=shop_id, created_by=actor, status="OPEN").on_conflict_do_nothing(index_elements=[C.c.shop_id], index_where=text("status = 'OPEN'")))
    q = select(C).where(C.c.shop_id == shop_id, C.c.status == "OPEN")
    return (await conn.execute(q.with_for_update() if lock else q)).mappings().one()


async def get_cart(ctx: RequestContext, *, shopId: str | None) -> dict[str, Any]:
    shop = await resolve_shop(ctx, shopId, write=False)
    return to_gql(await open_cart(ctx.tx, shop["id"], ctx.principal.user_id))


async def set_item(ctx: RequestContext, *, productId: str, quantity: int, shopId: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    pr = Problems()
    qty = pr.integer(quantity, "quantity", 0, MAX_QTY, required=True)  # 0 removes the line
    pr.raise_if_any()
    pid = parse_uuid(productId, "productId")
    shop = await resolve_shop(ctx, shopId, write=True)
    cart = await open_cart(conn, shop["id"], p.user_id, lock=True)  # the lock makes concurrent edits of one cart take turns
    line = (await conn.execute(select(CI).where(CI.c.cart_id == cart["id"], CI.c.product_id == pid).with_for_update())).mappings().first()
    if qty == 0:
        if line is not None:
            await conn.execute(CI.delete().where(CI.c.id == line["id"]))
            await conn.execute(update(C).where(C.c.id == cart["id"]).values(updated_at=func.now()))
    else:
        prod = (await conn.execute(select(P.c.status).where(P.c.id == pid))).scalar_one_or_none()
        if prod != "ACTIVE":
            raise DomainError("PRODUCT_NOT_AVAILABLE", details={"products": [{"productId": str(pid), "reason": "NOT_FOUND" if prod is None else "NOT_ACTIVE"}]})
        if line is None:
            count = (await conn.execute(select(func.count()).select_from(CI).where(CI.c.cart_id == cart["id"]))).scalar_one()
            if count >= MAX_CART_LINES:
                raise DomainError("VALIDATION_FAILED", fields=[field_error("productId", "CART_FULL", f"A cart holds at most {MAX_CART_LINES} different products.")])
            await conn.execute(CI.insert().values(cart_id=cart["id"], product_id=pid, quantity=qty))
            await conn.execute(update(C).where(C.c.id == cart["id"]).values(updated_at=func.now()))
        elif line["quantity"] != qty:
            await conn.execute(update(CI).where(CI.c.id == line["id"]).values(quantity=qty))
            await conn.execute(update(C).where(C.c.id == cart["id"]).values(updated_at=func.now()))
    return to_gql((await conn.execute(select(C).where(C.c.id == cart["id"]))).mappings().one())


# ======================================================================================================================= quote
async def serving_warehouse(conn, shop: Any, address: Any) -> Any:
    """The shop's home warehouse when one is assigned, otherwise the warehouse serving the delivery PIN code (lowest code if several)."""
    W = T.warehouses
    if shop["home_warehouse_id"]:
        w = (await conn.execute(select(W).where(W.c.id == shop["home_warehouse_id"]))).mappings().first()
    else:
        w = (await conn.execute(select(W).join(T.service_area_pincodes, T.service_area_pincodes.c.warehouse_id == W.c.id)
                                .where(T.service_area_pincodes.c.pincode == address["pincode"], W.c.status == "ACTIVE").order_by(W.c.code).limit(1))).mappings().first()
    if w is None or w["status"] != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("deliveryAddressId", "NOT_SERVICEABLE", "No warehouse can serve this address yet.")])
    return w


async def delivery_address(conn, shop_id: uuid.UUID, raw: str | None) -> Any:
    if raw:
        addr = (await conn.execute(select(SA).where(SA.c.id == parse_uuid(raw, "deliveryAddressId"), SA.c.shop_id == shop_id))).mappings().first()
    else:
        addr = (await conn.execute(select(SA).where(SA.c.shop_id == shop_id, SA.c.status != "INACTIVE").order_by(SA.c.is_default.desc(), SA.c.created_at).limit(1))).mappings().first()
    if addr is None or addr["status"] == "INACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("deliveryAddressId", "REQUIRED" if not raw else "NOT_FOUND", "Choose one of the shop's delivery addresses.")])
    return addr


def credit_view(position: dict[str, Any], payment_mode: str, grand: Any) -> dict[str, Any]:
    """The credit decision for a basket, with the numbers it used (stored on the quote and the order: FR-CRD-03 AC2)."""
    if payment_mode != "CREDIT":
        decision = "NOT_REQUIRED"
    elif position["terms"] is None:
        decision = "NO_TERMS"
    elif position["held"]:
        decision = "CREDIT_HOLD"
    elif position["available"] < grand:
        decision = "LIMIT_EXCEEDED"
    else:
        decision = "OK"
    return {"decision": decision, "limit": fmt(position["limit"]), "outstanding": fmt(position["outstanding"]), "reserved": fmt(position["reserved"]),
            "available": fmt(position["available"]), "required": fmt(grand) if payment_mode == "CREDIT" else None}


def snapshot_of(totals: Totals, *, payment_mode: str, address: Any, warehouse: Any, credit_info: dict, short: list[dict]) -> dict[str, Any]:
    intra = address["state_code"] == warehouse["state_code"]
    return {"version": 1, "paymentMode": payment_mode, "deliveryAddressId": str(address["id"]), "placeOfSupply": address["state_code"], "supplyType": "INTRA_STATE" if intra else "INTER_STATE",
            "gst": {"cgst": fmt(totals.cgst), "sgst": fmt(totals.sgst), "igst": fmt(totals.igst)}, "deliveryCharge": "0.00", "credit": credit_info, "unavailable": short,
            "lines": [ln.snapshot() for ln in totals.lines]}


async def shortages(conn, warehouse_id: uuid.UUID, totals: Totals) -> list[dict]:
    need = {ln.product_id: ln.quantity + ln.bonus_qty for ln in totals.lines}
    have = await allocation.availability(conn, warehouse_id, list(need))
    return [{"productId": str(pid), "requested": n, "available": have[pid]} for pid, n in need.items() if have[pid] < n]


async def store_quote(conn, *, shop: Any, cart_id: uuid.UUID | None, warehouse: Any, totals: Totals, snapshot: dict, credit_info: dict, position: dict, actor: uuid.UUID, status: str = "ACTIVE") -> uuid.UUID:
    qid = (await conn.execute(Q.insert().values(
        shop_id=shop["id"], cart_id=cart_id, warehouse_id=warehouse["id"], subtotal=totals.subtotal, discount_total=totals.discount, tax_total=totals.tax, round_off=totals.round_off,
        grand_total=totals.grand, available_credit=position["available"] if position["terms"] else None, credit_ok=credit_info["decision"] in ("OK", "NOT_REQUIRED"), status=status,
        expires_at=now() + QUOTE_TTL, pricing_snapshot=snapshot, created_by=actor).returning(Q.c.id))).scalar_one()
    for ln in totals.lines:
        await conn.execute(QL.insert().values(quote_id=qid, product_id=ln.product_id, quantity=ln.quantity, bonus_qty=ln.bonus_qty, unit_price=ln.unit_price, scheme_id=ln.scheme_id,
                                              discount_amount=ln.discount, taxable_value=ln.taxable, tax_rate=ln.tax_rate, tax_amount=ln.tax, line_total=ln.total))
    return qid


async def quote(ctx: RequestContext, *, paymentMode: str, deliveryAddressId: str | None, shopId: str | None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop = await resolve_shop(ctx, shopId, write=True)
    cart = await open_cart(conn, shop["id"], p.user_id, lock=True)
    items = [(r["product_id"], r["quantity"]) for r in (await conn.execute(select(CI).where(CI.c.cart_id == cart["id"]).order_by(CI.c.created_at, CI.c.id))).mappings().all()]
    if not items:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("shopId", "CART_EMPTY", "Add something to the cart first.")])
    address = await delivery_address(conn, shop["id"], deliveryAddressId)
    warehouse = await serving_warehouse(conn, shop, address)
    totals = await price_items(conn, warehouse_id=warehouse["id"], intra_state=address["state_code"] == warehouse["state_code"], items=items, now=now())
    position = await credit.credit_position(conn, shop["id"])
    info = credit_view(position, paymentMode, totals.grand)
    snap = snapshot_of(totals, payment_mode=paymentMode, address=address, warehouse=warehouse, credit_info=info, short=await shortages(conn, warehouse["id"], totals))
    await conn.execute(update(Q).where(Q.c.cart_id == cart["id"], Q.c.status == "ACTIVE").values(status="EXPIRED"))  # a new quote replaces the old one
    qid = await store_quote(conn, shop=shop, cart_id=cart["id"], warehouse=warehouse, totals=totals, snapshot=snap, credit_info=info, position=position, actor=p.user_id)
    return to_gql((await conn.execute(select(Q).where(Q.c.id == qid))).mappings().one())
