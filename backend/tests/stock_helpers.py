"""Builders for batches and stock. Stock goes in through the real ledger function, so balances and movements always agree."""
from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, insert, select

from app.db import tables as T
from app.services import stock
from tests.catalogue_helpers import uid


async def make_batch(db, product_id: uuid.UUID, *, days: int = 200, mrp: str | None = "100.00", batch_no: str | None = None, supplier_id: uuid.UUID | None = None,
                     received_days_ago: int = 0) -> uuid.UUID:
    async with db.transaction() as c:
        return (await c.execute(insert(T.stock_batches).values(
            product_id=product_id, batch_no=batch_no or "B" + uid(), expiry_date=date.today() + timedelta(days=days), mrp=Decimal(mrp) if mrp else None, supplier_id=supplier_id,
            first_received_on=date.today() - timedelta(days=received_days_ago)).returning(T.stock_batches.c.id))).scalar_one()


async def put_stock(db, warehouse_id: uuid.UUID, batch_id: uuid.UUID, product_id: uuid.UUID, qty: int, *, reserved: int = 0, quarantined: int = 0) -> None:
    async with db.transaction() as c:
        await stock.post_movement(c, None, warehouse_id=warehouse_id, batch_id=batch_id, product_id=product_id, movement_type="OPENING_BALANCE", on_hand=qty)
        if reserved:
            await stock.post_movement(c, None, warehouse_id=warehouse_id, batch_id=batch_id, product_id=product_id, movement_type="RESERVE", reserved=reserved)
        if quarantined:
            await stock.post_movement(c, None, warehouse_id=warehouse_id, batch_id=batch_id, product_id=product_id, movement_type="QUARANTINE", quarantined=quarantined)


async def balance(db, warehouse_id: uuid.UUID, batch_id: uuid.UUID) -> dict:
    async with db.transaction() as c:
        r = (await c.execute(select(T.stock_balances).where(T.stock_balances.c.warehouse_id == warehouse_id, T.stock_balances.c.batch_id == batch_id))).mappings().first()
    return dict(r) if r else {"qty_on_hand": 0, "qty_reserved": 0, "qty_quarantined": 0}


async def ledger_totals(db, warehouse_id: uuid.UUID, batch_id: uuid.UUID) -> tuple[int, int, int, int]:
    """(on hand, reserved, quarantined, movement count) according to the ledger alone."""
    M = T.stock_movements
    async with db.transaction() as c:
        r = (await c.execute(select(func.coalesce(func.sum(M.c.qty_delta), 0), func.coalesce(func.sum(M.c.reserved_delta), 0), func.coalesce(func.sum(M.c.quarantine_delta), 0), func.count())
                             .where(M.c.warehouse_id == warehouse_id, M.c.batch_id == batch_id))).one()
    return int(r[0]), int(r[1]), int(r[2]), int(r[3])


async def assert_reconciled(db, warehouse_id: uuid.UUID, batch_id: uuid.UUID) -> None:
    """FR-INV-02 AC2: the balance equals the sum of that batch's movements."""
    b = await balance(db, warehouse_id, batch_id)
    on, res, q, _ = await ledger_totals(db, warehouse_id, batch_id)
    assert (b["qty_on_hand"], b["qty_reserved"], b["qty_quarantined"]) == (on, res, q)
