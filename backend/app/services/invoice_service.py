"""Immutable GST invoice generation and read/print service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    AuditEvent,
    Invoice,
    InvoiceLine,
    InvoiceStatus,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    Product,
    ShopkeeperProfile,
    StockBatch,
)

TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")
HUNDRED = Decimal(100)


class InvoiceError(Exception):
    """Domain error for GST invoice operations."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True, slots=True)
class SellerDetails:
    legal_name: str
    gstin: str
    state_code: str
    drug_licence_no: str
    address: str


DEFAULT_SELLER = SellerDetails(
    legal_name="Pharmacy Fantasy Wholesale Pvt Ltd",
    gstin="27AABCP1234F1Z5",
    state_code="27",
    drug_licence_no="MH-MZ1-123456",
    address="Mumbai, Maharashtra",
)


def _q2(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


async def _next_invoice_number(db: AsyncSession) -> str:
    count_stmt = select(func.count()).select_from(Invoice)
    existing_count = int((await db.execute(count_stmt)).scalar() or 0)
    return f"INV-{date.today().strftime('%Y%m%d')}-{existing_count + 1:04d}"


def assert_invoice_mutable(invoice: Invoice) -> None:
    """Posted invoices are strictly immutable; corrections require credit notes."""
    raise InvoiceError(
        "INVOICE_IMMUTABLE",
        f"Invoice {invoice.invoice_number} ({invoice.status.value}) is immutable; use credit notes or reversals",
    )


async def generate_invoice_from_order(
    db: AsyncSession,
    *,
    order_id: UUID,
    actor_id: UUID,
    seller: SellerDetails | None = None,
    idempotency_key: str | None = None,
) -> Invoice:
    """Generate an immutable GST Invoice and InvoiceLines from an Order's snapshots."""
    if idempotency_key:
        existing = (
            await db.execute(select(Invoice).where(Invoice.idempotency_key == idempotency_key))
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if order is None:
        raise InvoiceError("ORDER_NOT_FOUND", "Order not found")
    if order.status in (OrderStatus.DRAFT, OrderStatus.CANCELLED):
        raise InvoiceError("INVALID_ORDER_STATUS", f"Cannot invoice order in {order.status.value} status")

    existing_for_order = (
        await db.execute(select(Invoice).where(Invoice.order_id == order_id))
    ).scalar_one_or_none()
    if existing_for_order is not None:
        return existing_for_order

    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(ShopkeeperProfile.id == order.shopkeeper_profile_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        raise InvoiceError("SHOPKEEPER_NOT_FOUND", "Shopkeeper profile not found")

    items = list(
        (await db.execute(select(OrderItem).where(OrderItem.order_id == order_id))).scalars().all()
    )
    if not items:
        raise InvoiceError("EMPTY_ORDER", "Cannot generate invoice for an order with no items")

    seller_info = seller or DEFAULT_SELLER
    buyer_gstin = profile.gstin or ""
    buyer_state_code = buyer_gstin[:2] if len(buyer_gstin) >= 2 else seller_info.state_code
    is_interstate = buyer_state_code != seller_info.state_code

    invoice_number = await _next_invoice_number(db)
    invoice_id = uuid4()

    subtotal = ZERO
    total_discount = ZERO
    taxable_value = ZERO
    total_cgst = ZERO
    total_sgst = ZERO
    total_igst = ZERO

    invoice_lines: list[InvoiceLine] = []
    for item in items:
        product = (
            await db.execute(select(Product).where(Product.id == item.product_id))
        ).scalar_one_or_none()
        alloc = (
            await db.execute(
                select(OrderAllocation).where(OrderAllocation.order_item_id == item.id)
            )
        ).scalars().first()
        batch = None
        if alloc is not None:
            batch = (
                await db.execute(select(StockBatch).where(StockBatch.id == alloc.stock_batch_id))
            ).scalar_one_or_none()

        gross = _q2(Decimal(item.quantity) * item.unit_rate)
        line_taxable = _q2(item.taxable_value)
        line_discount = _q2(max(ZERO, gross - line_taxable))

        # Derive total GST rate from the order item's stored GST rate snapshot or tax delta.
        total_gst_rate = getattr(item, "gst_rate", None)
        if total_gst_rate is None:
            total_gst_rate = (
                getattr(item, "cgst_rate", ZERO)
                + getattr(item, "sgst_rate", ZERO)
                + getattr(item, "igst_rate", ZERO)
            )
        if total_gst_rate == ZERO and line_taxable > ZERO and item.line_total > line_taxable:
            total_gst_rate = _q2(((item.line_total - line_taxable) / line_taxable) * HUNDRED)
        if is_interstate:
            cgst_rate = ZERO
            sgst_rate = ZERO
            igst_rate = total_gst_rate
            cgst_amt = ZERO
            sgst_amt = ZERO
            igst_amt = _q2(line_taxable * igst_rate / HUNDRED)
        else:
            half_rate = total_gst_rate / Decimal(2)
            cgst_rate = half_rate
            sgst_rate = half_rate
            igst_rate = ZERO
            cgst_amt = _q2(line_taxable * cgst_rate / HUNDRED)
            sgst_amt = _q2(line_taxable * sgst_rate / HUNDRED)
            igst_amt = ZERO

        line_total = _q2(line_taxable + cgst_amt + sgst_amt + igst_amt)

        subtotal += gross
        total_discount += line_discount
        taxable_value += line_taxable
        total_cgst += cgst_amt
        total_sgst += sgst_amt
        total_igst += igst_amt

        invoice_lines.append(
            InvoiceLine(
                id=uuid4(),
                invoice_id=invoice_id,
                order_item_id=item.id,
                product_id=item.product_id,
                stock_batch_id=batch.id if batch else None,
                product_name_snapshot=product.name if product else getattr(item, "product_name_snapshot", "Unknown Product"),
                pack_size_snapshot=product.pack_size if product else "1x10",
                hsn_code_snapshot=product.hsn_code if product else None,
                batch_number_snapshot=batch.batch_number if batch else None,
                expiry_date_snapshot=batch.expiry_date if batch else None,
                quantity=item.quantity,
                free_quantity=item.free_quantity,
                mrp=getattr(item, "mrp", None) or getattr(product, "mrp", None) or item.unit_rate,
                unit_rate=item.unit_rate,
                discount1_pct=getattr(item, "discount1_pct", ZERO),
                discount2_pct=getattr(item, "discount2_pct", ZERO),
                taxable_value=line_taxable,
                cgst_rate=cgst_rate,
                cgst_amount=cgst_amt,
                sgst_rate=sgst_rate,
                sgst_amount=sgst_amt,
                igst_rate=igst_rate,
                igst_amount=igst_amt,
                line_total=line_total,
            )
        )

    raw_total = taxable_value + total_cgst + total_sgst + total_igst
    rounded_total = raw_total.quantize(Decimal(1), rounding=ROUND_HALF_UP).quantize(TWO_PLACES)
    round_off = _q2(rounded_total - raw_total)

    invoice = Invoice(
        id=invoice_id,
        order_id=order.id,
        shopkeeper_id=order.shopkeeper_id,
        shopkeeper_profile_id=order.shopkeeper_profile_id,
        warehouse_id=order.warehouse_id,
        invoice_number=invoice_number,
        invoice_date=date.today(),
        status=InvoiceStatus.POSTED,
        currency=order.currency,
        seller_snapshot={
            "legal_name": seller_info.legal_name,
            "gstin": seller_info.gstin,
            "state_code": seller_info.state_code,
            "drug_licence_no": seller_info.drug_licence_no,
            "address": seller_info.address,
        },
        buyer_snapshot={
            "business_name": profile.shop_name,
            "gstin": profile.gstin,
            "state_code": buyer_state_code,
            "drug_licence_no": getattr(profile, "drug_license_number", None),
        },
        subtotal=_q2(subtotal),
        total_discount=_q2(total_discount),
        taxable_value=_q2(taxable_value),
        total_sgst=_q2(total_sgst),
        total_cgst=_q2(total_cgst),
        total_igst=_q2(total_igst),
        round_off_amount=round_off,
        grand_total=rounded_total,
        idempotency_key=idempotency_key,
        posted_by=actor_id,
    )
    db.add(invoice)
    for line in invoice_lines:
        db.add(line)

    db.add(
        AuditEvent(
            actor_id=actor_id,
            action="invoice.posted",
            entity_type="Invoice",
            entity_id=str(invoice.id),
            after_state={"invoice_number": invoice.invoice_number, "grand_total": str(invoice.grand_total)},
        )
    )
    await db.flush()
    return invoice


async def get_invoice(
    db: AsyncSession,
    *,
    invoice_id: UUID,
    actor_role: str | None = None,
    actor_user_id: UUID | None = None,
) -> tuple[Invoice, list[InvoiceLine]]:
    invoice = (await db.execute(select(Invoice).where(Invoice.id == invoice_id))).scalar_one_or_none()
    if invoice is None:
        raise InvoiceError("INVOICE_NOT_FOUND", "Invoice not found")
    if actor_role == "SHOPKEEPER" and invoice.shopkeeper_id != actor_user_id:
        raise InvoiceError("FORBIDDEN", "Cannot access another chemist's invoice")
    lines = list(
        (await db.execute(select(InvoiceLine).where(InvoiceLine.invoice_id == invoice_id)))
        .scalars()
        .all()
    )
    return invoice, lines


async def list_invoices(
    db: AsyncSession,
    *,
    shopkeeper_id: UUID | None = None,
    status: InvoiceStatus | None = None,
    limit: int = 50,
) -> list[Invoice]:
    stmt = select(Invoice).order_by(Invoice.created_at.desc()).limit(limit)
    if shopkeeper_id is not None:
        stmt = stmt.where(Invoice.shopkeeper_id == shopkeeper_id)
    if status is not None:
        stmt = stmt.where(Invoice.status == status)
    return list((await db.execute(stmt)).scalars().all())


def build_invoice_print_payload(invoice: Invoice, lines: list[InvoiceLine]) -> dict:
    """Build a structured printable/PDF payload from an immutable invoice snapshot."""
    return {
        "invoice_number": invoice.invoice_number,
        "invoice_date": invoice.invoice_date.isoformat(),
        "status": invoice.status.value,
        "currency": invoice.currency,
        "seller": invoice.seller_snapshot,
        "buyer": invoice.buyer_snapshot,
        "totals": {
            "subtotal": str(invoice.subtotal),
            "total_discount": str(invoice.total_discount),
            "taxable_value": str(invoice.taxable_value),
            "total_cgst": str(invoice.total_cgst),
            "total_sgst": str(invoice.total_sgst),
            "total_igst": str(invoice.total_igst),
            "round_off_amount": str(invoice.round_off_amount),
            "grand_total": str(invoice.grand_total),
        },
        "lines": [
            {
                "product_name": line.product_name_snapshot,
                "pack_size": line.pack_size_snapshot,
                "hsn_code": line.hsn_code_snapshot,
                "batch_number": line.batch_number_snapshot,
                "expiry_date": line.expiry_date_snapshot.isoformat() if line.expiry_date_snapshot else None,
                "quantity": line.quantity,
                "free_quantity": line.free_quantity,
                "mrp": str(line.mrp),
                "unit_rate": str(line.unit_rate),
                "taxable_value": str(line.taxable_value),
                "cgst_rate": str(line.cgst_rate),
                "cgst_amount": str(line.cgst_amount),
                "sgst_rate": str(line.sgst_rate),
                "sgst_amount": str(line.sgst_amount),
                "igst_rate": str(line.igst_rate),
                "igst_amount": str(line.igst_amount),
                "line_total": str(line.line_total),
            }
            for line in lines
        ],
    }
