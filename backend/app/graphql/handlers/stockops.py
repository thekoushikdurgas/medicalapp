"""Inventory operations (FR-INV-02/04/05/06/09). Thin handlers; rules in services/inventory.py and services/stock.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import one
from app.graphql.registry import field, operation
from app.services import inventory
from app.services.users import user_record


# ------------------------------------------------------------------------------------------------------------------ operations
@operation("warehouseInventorySummary")
async def warehouse_inventory_summary(ctx: RequestContext, warehouseId: str, search: str | None = None, first: int = 25, after: str | None = None):
    return await inventory.summary(ctx, warehouseId=warehouseId, search=search, first=first, after=after)


@operation("batchesFefo")
async def batches_fefo(ctx: RequestContext, warehouseId: str, productId: str):
    return await inventory.batches_fefo(ctx, warehouseId=warehouseId, productId=productId)


@operation("stockMovements")
async def stock_movements(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await inventory.list_movements(ctx, filter=filter, first=first, after=after)


@operation("createStockAdjustment")
async def create_stock_adjustment(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await inventory.create_adjustment(ctx, input=input)


@operation("approveStockAdjustment")
async def approve_stock_adjustment(ctx: RequestContext, adjustmentId: str, decision: str, reason: str | None = None):
    return await inventory.decide_adjustment(ctx, adjustmentId=adjustmentId, decision=decision, reason=reason)


@operation("quarantineStock")
async def quarantine_stock(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await inventory.quarantine(ctx, input=input)


@operation("releaseQuarantine")
async def release_quarantine(ctx: RequestContext, holdId: str, outcome: str, note: str | None = None):
    return await inventory.release_quarantine(ctx, holdId=holdId, outcome=outcome, note=note)


@operation("quarantineHolds")
async def quarantine_holds(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await inventory.list_holds(ctx, filter=filter, first=first, after=after)


@operation("releaseReservation")
async def release_reservation(ctx: RequestContext, reservationId: str, reason: str):
    return await inventory.release_reservation(ctx, reservationId=reservationId, reason=reason)


@operation("reorderFloors")
async def reorder_floors(ctx: RequestContext, warehouseId: str, onlyBelowFloor: bool = False):
    return await inventory.reorder_status(ctx, warehouseId=warehouseId, onlyBelowFloor=onlyBelowFloor)


@operation("setReorderFloor")
async def set_reorder_floor(ctx: RequestContext, warehouseId: str, productId: str, floorQty: int, targetQty: int | None = None):
    return await inventory.set_floor(ctx, warehouseId=warehouseId, productId=productId, floorQty=floorQty, targetQty=targetQty)


# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "StockBalance": (("warehouse", "warehouseId", T.warehouses), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products)),
    "StockMovement": (("warehouse", "warehouseId", T.warehouses), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products)),
    "StockAdjustment": (("warehouse", "warehouseId", T.warehouses), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products),
                        ("postedMovement", "postedMovementId", T.stock_movements)),
    "QuarantineHold": (("warehouse", "warehouseId", T.warehouses), ("batch", "batchId", T.stock_batches)),
    "StockReservation": (("warehouse", "warehouseId", T.warehouses), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products)),
    "StockBatch": (("product", "productId", T.products), ("supplier", "supplierId", T.suppliers)),
    "InventorySummary": (("product", "productId", T.products),),
    "ReorderStatus": (("product", "productId", T.products),),
    "ReorderFloor": (("warehouse", "warehouseId", T.warehouses), ("product", "productId", T.products)),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


@field("StockMovement", "actorUser")
async def movement_actor(source: dict, ctx: RequestContext):
    if source.get("actorUserId") is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(T.users).where(T.users.c.id == source["actorUserId"]))).mappings().first()
        return await user_record(conn, row) if row else None
