"""The stock ledger (ADR-0110). Every quantity change goes through `post_movement`: it locks the balance row, checks the invariants, writes the
append-only movement with the resulting balances, and updates the balance, all in the caller's transaction.

Invariants (also enforced by CHECK constraints): on_hand, reserved and quarantined are never negative, and reserved + quarantined <= on_hand.
available = on_hand - reserved - quarantined. Callers that touch several balance rows must lock them in a stable order (warehouse, batch id).
"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import func, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.context import RequestContext
from app.core.errors import DomainError
from app.db import tables as T

B, M = T.stock_balances, T.stock_movements
_BALANCE_NS = uuid.UUID("6f1d2c1e-3a3e-4f58-9a52-0d5e6b0a7c11")


def balance_id(warehouse_id: uuid.UUID, batch_id: uuid.UUID) -> uuid.UUID:
    """The contract gives StockBalance an id, but the table is keyed by (warehouse, batch). The id is derived, stable and never stored."""
    return uuid.uuid5(_BALANCE_NS, f"{warehouse_id}:{batch_id}")


def balance_record(row: Any) -> dict[str, Any]:
    from app.graphql.registry import to_gql
    return to_gql(row, id=balance_id(row["warehouse_id"], row["batch_id"]))


def available(row: Any) -> int:
    return row["qty_on_hand"] - row["qty_reserved"] - row["qty_quarantined"]


async def lock_balance(conn: AsyncConnection, warehouse_id: uuid.UUID, batch_id: uuid.UUID, product_id: uuid.UUID, *, create: bool = True) -> Any:
    """Row lock on the balance of one batch in one warehouse. Creates an all-zero row first when the batch has never been in the warehouse."""
    if create:
        await conn.execute(pg_insert(B).values(warehouse_id=warehouse_id, batch_id=batch_id, product_id=product_id).on_conflict_do_nothing())
    return (await conn.execute(select(B).where(B.c.warehouse_id == warehouse_id, B.c.batch_id == batch_id).with_for_update())).mappings().first()


async def post_movement(conn: AsyncConnection, ctx: RequestContext | None, *, warehouse_id: uuid.UUID, batch_id: uuid.UUID, product_id: uuid.UUID, movement_type: str,
                        on_hand: int = 0, reserved: int = 0, quarantined: int = 0, reference_type: str | None = None, reference_id: uuid.UUID | None = None,
                        reason_code: str | None = None) -> dict[str, Any]:
    """Apply the deltas and append the movement. Raises INSUFFICIENT_STOCK when an invariant would break (nothing is written then)."""
    if not (on_hand or reserved or quarantined):
        raise ValueError("a stock movement must change at least one quantity")
    bal = await lock_balance(conn, warehouse_id, batch_id, product_id)
    new_on, new_res, new_q = bal["qty_on_hand"] + on_hand, bal["qty_reserved"] + reserved, bal["qty_quarantined"] + quarantined
    if min(new_on, new_res, new_q) < 0 or new_res + new_q > new_on:
        raise DomainError("INSUFFICIENT_STOCK", details={"batchId": str(batch_id), "available": available(bal), "onHand": bal["qty_on_hand"], "reserved": bal["qty_reserved"],
                                                        "quarantined": bal["qty_quarantined"]})
    await conn.execute(update(B).where(B.c.warehouse_id == warehouse_id, B.c.batch_id == batch_id).values(qty_on_hand=new_on, qty_reserved=new_res, qty_quarantined=new_q))
    actor = ctx.principal.user_id if ctx is not None and ctx.principal else None
    cid = uuid.UUID(ctx.correlation_id) if ctx is not None else None
    # clock_timestamp(), not now(): several movements in one transaction must still sort in the order they were written
    return dict((await conn.execute(insert(M).values(
        warehouse_id=warehouse_id, batch_id=batch_id, product_id=product_id, movement_type=movement_type, qty_delta=on_hand, reserved_delta=reserved, quarantine_delta=quarantined,
        on_hand_after=new_on, reserved_after=new_res, quarantined_after=new_q, reference_type=reference_type, reference_id=reference_id, reason_code=reason_code,
        actor_user_id=actor, correlation_id=cid, created_at=func.clock_timestamp()).returning(*M.c))).mappings().one())
