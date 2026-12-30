"""Purchasing extensions (FR-PRC-03/04, FR-RET-05): addStockBatch, importSupplierPurchases, discrepancyReport."""
from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import func, select

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import procurement
from app.services.audit import write_audit
from app.services.inventory import active_warehouse, day_range, visible_warehouse
from app.services.numbering import IST, today_ist
from app.services.policy import require_warehouse, warehouse_filter
from app.services.shops import parse_uuid
from app.services.validate import Problems

GR, GRI, RD, SB, SUP, WH, IJ = (
    T.goods_receipts,
    T.goods_receipt_items,
    T.receipt_discrepancies,
    T.stock_batches,
    T.suppliers,
    T.warehouses,
    T.import_jobs,
)
MAX_REPORT_ROWS = 1000


async def add_stock_batch(ctx: RequestContext, *, goodsReceiptId: str, line: dict[str, Any]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    grid = parse_uuid(goodsReceiptId, "goodsReceiptId")
    gr = (await conn.execute(select(GR).where(GR.c.id == grid).with_for_update())).mappings().first()
    if gr is None:
        raise DomainError("NOT_FOUND")
    require_warehouse(p, gr["warehouse_id"])
    if gr["status"] != "DRAFT":
        raise DomainError("INVALID_STATE_TRANSITION", details={"from": gr["status"], "to": "addStockBatch"})

    pr = Problems()
    ln = procurement._line(pr, line, "line", today_ist())
    pr.raise_if_any()
    assert ln is not None

    prod = (await conn.execute(select(T.products.c.id, T.products.c.status).where(T.products.c.id == ln["product_id"]))).mappings().first()
    if prod is None or prod["status"] != "ACTIVE":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("line.productId", "PRODUCT_NOT_ACTIVE", "Only active products can be received.")])

    batch = (await conn.execute(select(SB).where(SB.c.product_id == ln["product_id"], SB.c.batch_no == ln["batch_no"]).with_for_update())).mappings().first()
    if batch is None:
        bid = (await conn.execute(
            SB.insert().values(
                product_id=ln["product_id"],
                batch_no=ln["batch_no"],
                manufactured_on=ln["mfg"],
                expiry_date=ln["expiry"],
                mrp=ln["mrp"],
                supplier_id=gr["supplier_id"],
            ).returning(SB.c.id)
        )).scalar_one()
    else:
        if batch["expiry_date"] != ln["expiry"] or batch["mrp"] != ln["mrp"] or (ln["mfg"] and batch["manufactured_on"] and batch["manufactured_on"] != ln["mfg"]):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("line.batchNo", "BATCH_CONFLICT", "This batch number exists with a different expiry date, manufacturing date or MRP.")])
        bid = batch["id"]

    await conn.execute(
        GRI.insert().values(
            goods_receipt_id=grid,
            po_item_id=ln["po_item_id"],
            product_id=ln["product_id"],
            batch_id=bid,
            received_qty=ln["received"],
            accepted_qty=ln["accepted"],
            rejected_qty=ln["rejected"],
            unit_cost=ln["cost"],
            note=ln["note"],
        )
    )
    return to_gql((await conn.execute(select(GR).where(GR.c.id == grid))).mappings().one())


async def import_supplier_purchases(ctx: RequestContext, *, fileId: str, warehouseId: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    fid = parse_uuid(fileId, "fileId")
    wid = parse_uuid(warehouseId, "warehouseId")
    require_warehouse(p, wid)
    await active_warehouse(conn, wid)
    if (await conn.execute(select(T.files.c.id).where(T.files.c.id == fid))).first() is None:
        raise DomainError("NOT_FOUND")
    job = (await conn.execute(
        IJ.insert().values(
            import_type="SUPPLIER_PURCHASE",
            file_id=fid,
            status="QUEUED",
            warehouse_id=wid,
            requested_by=p.user_id,
        ).returning(IJ)
    )).mappings().one()
    await write_audit(conn, ctx, action="import_job.create", entity_type="import_job", entity_id=job["id"], warehouse_id=wid,
                      after={"importType": "SUPPLIER_PURCHASE", "fileId": fid})
    return to_gql(job)


async def discrepancy_report(ctx: RequestContext, *, warehouseId: str | None = None, dateFrom: date | None = None, dateTo: date | None = None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    wid = visible_warehouse(p, warehouseId, "warehouseId")
    q = (
        select(
            WH.c.code.label("warehouse_code"),
            SUP.c.name.label("supplier_name"),
            GR.c.grn_number,
            RD.c.discrepancy_type,
            RD.c.status,
            func.sum(RD.c.quantity).label("quantity"),
            func.count(RD.c.id).label("incidents"),
        )
        .select_from(RD.join(GR, GR.c.id == RD.c.goods_receipt_id).join(SUP, SUP.c.id == GR.c.supplier_id).join(WH, WH.c.id == GR.c.warehouse_id))
        .group_by(WH.c.code, SUP.c.name, GR.c.grn_number, RD.c.discrepancy_type, RD.c.status)
        .order_by(WH.c.code, SUP.c.name, GR.c.grn_number)
        .limit(MAX_REPORT_ROWS + 1)
    )
    if wid is not None:
        q = q.where(GR.c.warehouse_id == wid)
    elif (flt := warehouse_filter(p, GR.c.warehouse_id)) is not None:
        q = q.where(flt)
    if dateFrom is not None and dateTo is not None:
        lo, hi = day_range(dateFrom, dateTo, path="")
        q = q.where(RD.c.created_at >= lo, RD.c.created_at < hi)
    elif dateFrom is not None:
        lo, _ = day_range(dateFrom, dateFrom, path="")
        q = q.where(RD.c.created_at >= lo)
    elif dateTo is not None:
        _, hi = day_range(dateTo, dateTo, path="")
        q = q.where(RD.c.created_at < hi)

    rows = (await conn.execute(q)).mappings().all()
    truncated = len(rows) > MAX_REPORT_ROWS
    cols = [
        ("warehouseCode", "Warehouse", "string"),
        ("supplierName", "Supplier", "string"),
        ("grnNumber", "GRN", "string"),
        ("discrepancyType", "Type", "string"),
        ("status", "Status", "string"),
        ("quantity", "Quantity", "integer"),
        ("incidents", "Incidents", "integer"),
    ]
    data = [
        {
            "warehouseCode": r["warehouse_code"],
            "supplierName": r["supplier_name"],
            "grnNumber": r["grn_number"],
            "discrepancyType": r["discrepancy_type"],
            "status": r["status"],
            "quantity": int(r["quantity"]),
            "incidents": int(r["incidents"]),
        }
        for r in rows[:MAX_REPORT_ROWS]
    ]
    return {"columns": [{"key": k, "label": lbl, "type": t} for k, lbl, t in cols], "rows": data, "generatedAt": datetime.now(IST), "truncated": truncated}


__all__ = ["add_stock_batch", "import_supplier_purchases", "discrepancy_report"]
