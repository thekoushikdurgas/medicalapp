"""Transfer and audit operations (FR-INV-07/08). Thin handlers; rules in services/stocktake.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import stocktake


@operation("stockTransfers")
async def stock_transfers(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await stocktake.list_transfers(ctx, filter=filter, first=first, after=after)


@operation("createStockTransfer")
async def create_stock_transfer(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await stocktake.create_transfer(ctx, input=input)


@operation("dispatchStockTransfer")
async def dispatch_stock_transfer(ctx: RequestContext, transferId: str):
    return await stocktake.dispatch_transfer(ctx, transferId=transferId)


@operation("receiveTransferReceipt")
async def receive_transfer_receipt(ctx: RequestContext, transferId: str, lines: list[dict], idempotencyKey: str):
    return await stocktake.receive_transfer(ctx, transferId=transferId, lines=lines)


@operation("stockAudits")
async def stock_audits(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await stocktake.list_audits(ctx, filter=filter, first=first, after=after)


@operation("startStockAudit")
async def start_stock_audit(ctx: RequestContext, warehouseId: str, auditType: str, idempotencyKey: str, zoneId: str | None = None):
    return await stocktake.start_audit(ctx, warehouseId=warehouseId, auditType=auditType, zoneId=zoneId)


@operation("submitStockCount")
async def submit_stock_count(ctx: RequestContext, auditId: str, counts: list[dict]):
    return await stocktake.submit_count(ctx, auditId=auditId, counts=counts)


@operation("approveStockAudit")
async def approve_stock_audit(ctx: RequestContext, auditId: str, decision: str, reason: str | None = None):
    return await stocktake.decide_audit(ctx, auditId=auditId, decision=decision, reason=reason)


for _type, _fields in {
    "StockTransfer": (("fromWarehouse", "fromWarehouseId", T.warehouses), ("toWarehouse", "toWarehouseId", T.warehouses)),
    "StockTransferItem": (("transfer", "transferId", T.stock_transfers), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products)),
    "StockAudit": (("warehouse", "warehouseId", T.warehouses), ("zone", "zoneId", T.warehouse_zones)),
    "StockAuditLine": (("audit", "auditId", T.stock_audits), ("batch", "batchId", T.stock_batches), ("product", "productId", T.products),
                       ("adjustment", "adjustmentId", T.stock_adjustments)),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


@field("StockTransfer", "items")
async def transfer_items(source: dict, ctx: RequestContext):
    return await many(ctx, select(T.stock_transfer_items).where(T.stock_transfer_items.c.transfer_id == source["id"]).order_by(T.stock_transfer_items.c.id))
