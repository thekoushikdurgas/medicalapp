"""FEFO allocation and release of reserved stock for orders (FR-INV-03/04).

A reservation is a row in `stock_reservations` plus a RESERVE movement; releasing reverses both. All stock changes go through `stock.post_movement`.
Batches are taken earliest expiry first (then first received, then id). Expired batches, batches below the product's minimum dispatch shelf life and
quarantined units are never allocated. Rows are locked while allocating, in a fixed order, so two orders cannot take the same units.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select, update

from app.core.context import RequestContext
from app.db import tables as T
from app.services import stock
from app.services.numbering import today_ist

B, SB, P, RES, OI = T.stock_balances, T.stock_batches, T.products, T.stock_reservations, T.order_items
DEFAULT_TIMEOUT_MINUTES = 1440


async def reservation_timeout(conn, warehouse_id: uuid.UUID) -> timedelta:
    minutes = (await conn.execute(select(T.warehouse_policies.c.reservation_timeout_minutes).where(T.warehouse_policies.c.warehouse_id == warehouse_id))).scalar_one_or_none()
    return timedelta(minutes=minutes or DEFAULT_TIMEOUT_MINUTES)


async def availability(conn, warehouse_id: uuid.UUID, product_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
    """Allocatable units per product (what a new order could reserve now). Read-only: it takes no locks."""
    if not product_ids:
        return {}
    today = today_ist()
    avail = B.c.qty_on_hand - B.c.qty_reserved - B.c.qty_quarantined
    rows = (await conn.execute(
        select(B.c.product_id, avail.label("a")).join(SB, SB.c.id == B.c.batch_id).join(P, P.c.id == B.c.product_id)
        .where(B.c.warehouse_id == warehouse_id, B.c.product_id.in_(product_ids), SB.c.expiry_date > today,
               SB.c.expiry_date - P.c.min_dispatch_shelf_life_days >= today, avail > 0))).all()
    out = {pid: 0 for pid in product_ids}
    for pid, a in rows:
        out[pid] += int(a)
    return out


async def reserve(conn, ctx: RequestContext, *, order_item: Any, warehouse_id: uuid.UUID, quantity: int, expires_at: datetime) -> int:
    """Reserve up to `quantity` units for an order line, FEFO. Returns how many were reserved (may be fewer: the caller decides what a shortage means)."""
    if quantity <= 0:
        return 0
    today = today_ist()
    rows = (await conn.execute(
        select(B.c.batch_id, B.c.qty_on_hand, B.c.qty_reserved, B.c.qty_quarantined)
        .join(SB, SB.c.id == B.c.batch_id).join(P, P.c.id == B.c.product_id)
        .where(B.c.warehouse_id == warehouse_id, B.c.product_id == order_item["product_id"], SB.c.expiry_date > today,
               SB.c.expiry_date - P.c.min_dispatch_shelf_life_days >= today, B.c.qty_on_hand - B.c.qty_reserved - B.c.qty_quarantined > 0)
        .order_by(SB.c.expiry_date, SB.c.first_received_on, SB.c.id).with_for_update(of=B))).mappings().all()
    left = quantity
    for r in rows:
        if left == 0:
            break
        take = min(left, stock.available(r))
        if take <= 0:
            continue
        res_id = (await conn.execute(RES.insert().values(order_item_id=order_item["id"], warehouse_id=warehouse_id, batch_id=r["batch_id"], product_id=order_item["product_id"],
                                                         quantity=take, status="ACTIVE", expires_at=expires_at).returning(RES.c.id))).scalar_one()
        await stock.post_movement(conn, ctx, warehouse_id=warehouse_id, batch_id=r["batch_id"], product_id=order_item["product_id"], movement_type="RESERVE", reserved=take,
                                  reference_type="stock_reservation", reference_id=res_id)
        left -= take
    return quantity - left


async def release(conn, ctx: RequestContext, *, order_item_id: uuid.UUID, quantity: int | None, reason: str) -> int:
    """Release `quantity` reserved units of an order line (all of them when None), latest-expiring batches first so the earliest stay allocated.
    Returns the number of units released."""
    rows = (await conn.execute(
        select(RES).join(SB, SB.c.id == RES.c.batch_id)
        .where(RES.c.order_item_id == order_item_id, RES.c.status == "ACTIVE").order_by(SB.c.expiry_date.desc(), SB.c.id.desc()).with_for_update(of=RES))).mappings().all()
    left = sum(r["quantity"] for r in rows) if quantity is None else quantity
    released = 0
    for r in rows:
        if left == 0:
            break
        give = min(left, r["quantity"])
        await stock.post_movement(conn, ctx, warehouse_id=r["warehouse_id"], batch_id=r["batch_id"], product_id=r["product_id"], movement_type="RELEASE_RESERVATION", reserved=-give,
                                  reference_type="stock_reservation", reference_id=r["id"], reason_code="ORDER")
        if give == r["quantity"]:
            await conn.execute(update(RES).where(RES.c.id == r["id"]).values(status="RELEASED", released_reason=reason))
        else:
            await conn.execute(update(RES).where(RES.c.id == r["id"]).values(quantity=r["quantity"] - give))
        left -= give
        released += give
    return released


async def release_reservation(conn, ctx: RequestContext, reservation: Any, quantity: int, reason: str) -> None:
    """Give back `quantity` units of one specific reservation (used when a pick comes up short). The caller holds the lock on the row."""
    if quantity <= 0:
        return
    await stock.post_movement(conn, ctx, warehouse_id=reservation["warehouse_id"], batch_id=reservation["batch_id"], product_id=reservation["product_id"],
                              movement_type="RELEASE_RESERVATION", reserved=-quantity, reference_type="stock_reservation", reference_id=reservation["id"], reason_code="ORDER")
    if quantity >= reservation["quantity"]:
        await conn.execute(update(RES).where(RES.c.id == reservation["id"]).values(status="RELEASED", released_reason=reason))
    else:
        await conn.execute(update(RES).where(RES.c.id == reservation["id"]).values(quantity=reservation["quantity"] - quantity))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
