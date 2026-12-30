"""Finance operations: challans and GST invoices (FR-FIN-01, FR-FIN-02). Thin handlers; rules in services/billing.py."""
from __future__ import annotations

from sqlalchemy import select

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import many, one
from app.graphql.registry import field, operation
from app.services import billing, payments


@operation("generateDeliveryChallan")
async def generate_delivery_challan(ctx: RequestContext, orderId: str, idempotencyKey: str):
    return await billing.generate_challan(ctx, orderId=orderId)


@operation("generateGstInvoice")
async def generate_gst_invoice(ctx: RequestContext, orderId: str, idempotencyKey: str, stopId: str | None = None):
    return await billing.generate_invoice(ctx, orderId=orderId, stopId=stopId)


@operation("invoices")
async def invoices(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await billing.list_invoices(ctx, filter=filter, first=first, after=after)


@operation("challans")
async def challans(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await billing.list_challans(ctx, filter=filter, first=first, after=after)


@operation("payments")
async def list_payments(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await payments.list_payments(ctx, filter=filter, first=first, after=after)


@operation("recordPayment")
async def record_payment(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await payments.record_payment(ctx, input=input, idempotency_key=idempotencyKey)


@operation("confirmPayment")
async def confirm_payment(ctx: RequestContext, paymentId: str, decision: str, reason: str | None = None):
    return await payments.confirm_payment(ctx, paymentId=paymentId, decision=decision, reason=reason)


@operation("allocatePayment")
async def allocate_payment(ctx: RequestContext, paymentId: str, allocations: list[dict], idempotencyKey: str):
    return await payments.allocate_payment(ctx, payment_id=paymentId, allocations=allocations, idempotency_key=idempotencyKey)


@operation("reconcilePaymentUtr")
async def reconcile_payment_utr(ctx: RequestContext, fileId: str, idempotencyKey: str):
    return await payments.reconcile_payment_utr(ctx, file_id=fileId, idempotency_key=idempotencyKey)


@operation("paymentCollectionReports")
async def payment_collection_reports(ctx: RequestContext, asOf: str | None = None, shopId: str | None = None, warehouseId: str | None = None):
    return await payments.payment_collection_reports(ctx, as_of=asOf, shop_id=shopId, warehouse_id=warehouseId)


@operation("gstSummaryReport")
async def gst_summary_report(ctx: RequestContext, dateFrom: str, dateTo: str, warehouseId: str | None = None):
    return await payments.gst_summary_report(ctx, date_from=dateFrom, date_to=dateTo, warehouse_id=warehouseId)


@field("Invoice", "lines")
async def invoice_lines(source: dict, ctx: RequestContext):
    L = T.invoice_lines
    return await many(ctx, select(L).where(L.c.invoice_id == source["id"]).order_by(L.c.line_no))


@field("Invoice", "challan")
async def invoice_challan(source: dict, ctx: RequestContext):
    return await one(ctx, T.challans, source.get("challanId"))


@field("Challan", "lines")
async def challan_lines(source: dict, ctx: RequestContext):
    L = T.challan_lines
    return await many(ctx, select(L).where(L.c.challan_id == source["id"]).order_by(L.c.batch_no, L.c.id))


@field("DeliveryStop", "invoice")
async def stop_invoice(source: dict, ctx: RequestContext):
    return await one(ctx, T.invoices, source.get("invoiceId"))


@field("DeliveryStop", "challan")
async def stop_challan(source: dict, ctx: RequestContext):
    return await one(ctx, T.challans, source.get("challanId"))
