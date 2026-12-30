"""Purchasing operations (FR-PRC-02/03/05/06). Thin handlers; rules in services/procurement.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import procurement, purchasing


@operation("purchaseOrders")
async def purchase_orders(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await procurement.list_purchase_orders(ctx, filter=filter, first=first, after=after)


@operation("createPurchaseOrder")
async def create_purchase_order(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await procurement.create_purchase_order(ctx, input=input)


@operation("approvePurchaseOrder")
async def approve_purchase_order(ctx: RequestContext, purchaseOrderId: str, decision: str, reason: str | None = None):
    return await procurement.decide_purchase_order(ctx, purchaseOrderId=purchaseOrderId, decision=decision, reason=reason)


@operation("createSupplierPurchase")
async def create_supplier_purchase(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await procurement.create_supplier_purchase(ctx, input=input)


@operation("recordReceiptDiscrepancy")
async def record_receipt_discrepancy(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await procurement.record_discrepancy(ctx, input=input)


@operation("purchaseReport")
async def purchase_report(ctx: RequestContext, dateFrom, dateTo, warehouseId: str | None = None, supplierId: str | None = None):
    return await procurement.purchase_report(ctx, dateFrom=dateFrom, dateTo=dateTo, warehouseId=warehouseId, supplierId=supplierId)


@operation("addStockBatch")
async def add_stock_batch(ctx: RequestContext, goodsReceiptId: str, line: dict):
    return await purchasing.add_stock_batch(ctx, goodsReceiptId=goodsReceiptId, line=line)


@operation("importSupplierPurchases")
async def import_supplier_purchases(ctx: RequestContext, fileId: str, warehouseId: str, idempotencyKey: str):
    return await purchasing.import_supplier_purchases(ctx, fileId=fileId, warehouseId=warehouseId)


@operation("discrepancyReport")
async def discrepancy_report(ctx: RequestContext, warehouseId: str | None = None, dateFrom=None, dateTo=None):
    return await purchasing.discrepancy_report(ctx, warehouseId=warehouseId, dateFrom=dateFrom, dateTo=dateTo)


# ------------------------------------------------------------------------------------------------------------------ nested fields
for _type, _fields in {
    "ImportJob": (("file", "fileId", T.files), ("warehouse", "warehouseId", T.warehouses)),
    "PurchaseOrder": (("supplier", "supplierId", T.suppliers), ("warehouse", "warehouseId", T.warehouses)),
    "PurchaseOrderItem": (("purchaseOrder", "purchaseOrderId", T.purchase_orders), ("product", "productId", T.products), ("taxRate", "taxRateId", T.tax_rates)),
    "GoodsReceipt": (("purchaseOrder", "purchaseOrderId", T.purchase_orders), ("supplier", "supplierId", T.suppliers), ("warehouse", "warehouseId", T.warehouses)),
    "GoodsReceiptItem": (("goodsReceipt", "goodsReceiptId", T.goods_receipts), ("poItem", "poItemId", T.purchase_order_items), ("product", "productId", T.products),
                         ("batch", "batchId", T.stock_batches)),
    "ReceiptDiscrepancy": (("goodsReceipt", "goodsReceiptId", T.goods_receipts), ("goodsReceiptItem", "goodsReceiptItemId", T.goods_receipt_items)),
}.items():
    for _name, _col, _table in _fields:
        def _make(col=_col, table=_table):
            async def resolve(source: dict, ctx: RequestContext):
                return await one(ctx, table, source.get(col))
            return resolve
        field(_type, _name)(_make())


@field("PurchaseOrder", "items")
async def po_items(source: dict, ctx: RequestContext):
    Item, P = T.purchase_order_items, T.products
    return await many(ctx, select(Item).join(P, P.c.id == Item.c.product_id).where(Item.c.purchase_order_id == source["id"]).order_by(P.c.sku, Item.c.id))


@field("GoodsReceipt", "items")
async def grn_items(source: dict, ctx: RequestContext):
    Item, P = T.goods_receipt_items, T.products
    return await many(ctx, select(Item).join(P, P.c.id == Item.c.product_id).where(Item.c.goods_receipt_id == source["id"]).order_by(P.c.sku, Item.c.id))
