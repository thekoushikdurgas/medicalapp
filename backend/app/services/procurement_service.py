from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles, require_supplier_access
from app.db.models import (
    BatchQualityStatus,
    GoodsReceipt,
    GoodsReceiptLine,
    GoodsReceiptStatus,
    InspectionStatus,
    PurchaseInvoice,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseOrderStatus,
    StockBatch,
    StockMovement,
)
from app.services.auth_service import record_audit_event

TWO_PLACES = Decimal("0.01")


class ProcurementError(Exception):
    """Domain error for procurement, POs, and goods receiving."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


def _q(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


async def create_purchase_order(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    warehouse_id: UUID,
    items: list[dict],
    expected_delivery_date: date | None = None,
    notes: str | None = None,
    ip_address: str | None = None,
) -> PurchaseOrder:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not items:
        raise ProcurementError("VALIDATION_ERROR", "Purchase order must contain at least one item")

    po_id = uuid4()
    po_number = f"PO-{datetime.now(UTC).strftime('%Y%m%d')}-{str(po_id)[:8].upper()}"
    subtotal = Decimal("0.00")
    discount_total = Decimal("0.00")
    tax_total = Decimal("0.00")

    po_items: list[PurchaseOrderItem] = []
    for item in items:
        ordered_qty = int(item["ordered_qty"])
        free_qty = int(item.get("free_qty", 0))
        unit_cost = Decimal(str(item["unit_cost"]))
        discount_pct = Decimal(str(item.get("discount_pct", "0.00")))
        tax_rate_pct = Decimal(str(item.get("tax_rate_pct", "0.00")))
        if ordered_qty <= 0 or free_qty < 0 or unit_cost < Decimal(0):
            raise ProcurementError("VALIDATION_ERROR", "Invalid item quantity or unit_cost")

        gross = _q(unit_cost * ordered_qty)
        disc = _q(gross * discount_pct / Decimal(100))
        taxable = gross - disc
        tax = _q(taxable * tax_rate_pct / Decimal(100))
        line_total = _q(taxable + tax)

        subtotal += gross
        discount_total += disc
        tax_total += tax

        po_items.append(
            PurchaseOrderItem(
                purchase_order_id=po_id,
                product_id=item["product_id"],
                supplier_offer_id=item.get("supplier_offer_id"),
                ordered_qty=ordered_qty,
                free_qty=free_qty,
                unit_cost=unit_cost,
                discount_pct=discount_pct,
                tax_rate_pct=tax_rate_pct,
                line_total=line_total,
            )
        )

    po = PurchaseOrder(
        id=po_id,
        po_number=po_number,
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        status=PurchaseOrderStatus.DRAFT,
        subtotal=_q(subtotal),
        discount_amount=_q(discount_total),
        tax_amount=_q(tax_total),
        total_amount=_q(subtotal - discount_total + tax_total),
        expected_delivery_date=expected_delivery_date,
        notes=notes,
        created_by=actor.id,
    )
    db.add(po)
    for po_item in po_items:
        db.add(po_item)

    await db.flush()
    await record_audit_event(
        db,
        action="po.created",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        metadata={"po_number": po.po_number, "supplier_id": str(supplier_id)},
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def _get_po(db: AsyncSession, po_id: UUID) -> PurchaseOrder:
    po = (await db.execute(select(PurchaseOrder).where(PurchaseOrder.id == po_id))).scalar_one_or_none()
    if po is None:
        raise ProcurementError("NOT_FOUND", "Purchase order not found")
    return po


async def submit_purchase_order(db: AsyncSession, *, actor, po_id: UUID, ip_address: str | None = None) -> PurchaseOrder:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    po = await _get_po(db, po_id)
    if po.status != PurchaseOrderStatus.DRAFT:
        raise ProcurementError("INVALID_STATE", f"Cannot submit PO in status {po.status.value}")
    po.status = PurchaseOrderStatus.SUBMITTED
    await record_audit_event(
        db,
        action="po.submitted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def approve_purchase_order(db: AsyncSession, *, actor, po_id: UUID, ip_address: str | None = None) -> PurchaseOrder:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    po = await _get_po(db, po_id)
    if po.status != PurchaseOrderStatus.SUBMITTED:
        raise ProcurementError("INVALID_STATE", f"Cannot approve PO in status {po.status.value}")
    now = datetime.now(UTC)
    po.status = PurchaseOrderStatus.APPROVED
    po.approved_by = actor.id
    po.approved_at = now
    await record_audit_event(
        db,
        action="po.approved",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def send_purchase_order_to_supplier(
    db: AsyncSession, *, actor, po_id: UUID, ip_address: str | None = None
) -> PurchaseOrder:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    po = await _get_po(db, po_id)
    if po.status != PurchaseOrderStatus.APPROVED:
        raise ProcurementError("INVALID_STATE", f"Cannot send PO in status {po.status.value}")
    po.status = PurchaseOrderStatus.SENT_TO_SUPPLIER
    po.sent_at = datetime.now(UTC)
    await record_audit_event(
        db,
        action="po.sent_to_supplier",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def supplier_acknowledge_purchase_order(
    db: AsyncSession,
    *,
    actor,
    po_id: UUID,
    accept: bool,
    rejection_reason: str | None = None,
    user_supplier_ids: set[UUID] | None = None,
    ip_address: str | None = None,
) -> PurchaseOrder:
    po = await _get_po(db, po_id)
    require_supplier_access(actor, po.supplier_id, user_supplier_ids)
    if po.status != PurchaseOrderStatus.SENT_TO_SUPPLIER:
        raise ProcurementError("INVALID_STATE", f"Cannot acknowledge/reject PO in status {po.status.value}")

    if accept:
        po.status = PurchaseOrderStatus.ACKNOWLEDGED
        po.acknowledged_at = datetime.now(UTC)
        action = "po.acknowledged"
    else:
        if not (rejection_reason and rejection_reason.strip()):
            raise ProcurementError("VALIDATION_ERROR", "Rejection reason is required")
        po.status = PurchaseOrderStatus.CANCELLED
        po.notes = f"Supplier rejected: {rejection_reason.strip()}"
        action = "po.rejected_by_supplier"

    await record_audit_event(
        db,
        action=action,
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def close_purchase_order(db: AsyncSession, *, actor, po_id: UUID, ip_address: str | None = None) -> PurchaseOrder:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN)
    po = await _get_po(db, po_id)
    if po.status not in (PurchaseOrderStatus.RECEIVED, PurchaseOrderStatus.PARTIALLY_RECEIVED):
        raise ProcurementError("INVALID_STATE", f"Cannot close PO in status {po.status.value}")
    po.status = PurchaseOrderStatus.CLOSED
    await record_audit_event(
        db,
        action="po.closed",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_order",
        entity_id=str(po.id),
        ip_address=ip_address,
    )
    await db.commit()
    return po


async def submit_purchase_invoice(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    supplier_invoice_number: str,
    invoice_date: date,
    subtotal: Decimal,
    grand_total: Decimal,
    discount_amount: Decimal = Decimal("0.00"),
    tax_amount: Decimal = Decimal("0.00"),
    purchase_order_id: UUID | None = None,
    user_supplier_ids: set[UUID] | None = None,
    ip_address: str | None = None,
) -> PurchaseInvoice:
    require_supplier_access(actor, supplier_id, user_supplier_ids)
    if grand_total < Decimal(0) or not supplier_invoice_number.strip():
        raise ProcurementError("VALIDATION_ERROR", "Valid invoice number and non-negative grand_total are required")

    invoice = PurchaseInvoice(
        purchase_order_id=purchase_order_id,
        supplier_id=supplier_id,
        supplier_invoice_number=supplier_invoice_number.strip(),
        invoice_date=invoice_date,
        subtotal=_q(subtotal),
        discount_amount=_q(discount_amount),
        tax_amount=_q(tax_amount),
        grand_total=_q(grand_total),
        recorded_by=actor.id,
    )
    db.add(invoice)
    await db.flush()
    await record_audit_event(
        db,
        action="purchase_invoice.submitted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="purchase_invoice",
        entity_id=str(invoice.id),
        metadata={"supplier_id": str(supplier_id), "invoice_no": invoice.supplier_invoice_number},
        ip_address=ip_address,
    )
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise ProcurementError("CONFLICT", "Duplicate supplier invoice number")
    return invoice


async def receive_goods(
    db: AsyncSession,
    *,
    actor,
    supplier_id: UUID,
    warehouse_id: UUID,
    lines: list[dict],
    purchase_order_id: UUID | None = None,
    purchase_invoice_id: UUID | None = None,
    partial_receipt: bool = False,
    notes: str | None = None,
    ip_address: str | None = None,
) -> GoodsReceipt:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not lines:
        raise ProcurementError("VALIDATION_ERROR", "Goods receipt must contain at least one line")

    po: PurchaseOrder | None = None
    if purchase_order_id is not None:
        po = await _get_po(db, purchase_order_id)
        if po.supplier_id != supplier_id or po.warehouse_id != warehouse_id:
            raise ProcurementError("VALIDATION_ERROR", "PO supplier_id/warehouse_id does not match goods receipt")
        if po.status in (PurchaseOrderStatus.DRAFT, PurchaseOrderStatus.CANCELLED, PurchaseOrderStatus.CLOSED):
            raise ProcurementError("INVALID_STATE", f"Cannot receive goods for PO in status {po.status.value}")

    grn_id = uuid4()
    now = datetime.now(UTC)
    grn = GoodsReceipt(
        id=grn_id,
        grn_number=f"GRN-{now.strftime('%Y%m%d')}-{str(grn_id)[:8].upper()}",
        purchase_order_id=purchase_order_id,
        purchase_invoice_id=purchase_invoice_id,
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        status=GoodsReceiptStatus.DRAFT,
        notes=notes,
        received_at=now,
        inspected_by=actor.id,
        posted_by=actor.id,
        posted_at=now,
    )
    db.add(grn)

    total_accepted = 0
    total_rejected = 0
    for line in lines:
        received_qty = int(line["received_qty"])
        accepted_qty = int(line.get("accepted_qty", 0))
        rejected_qty = int(line.get("rejected_qty", 0))
        free_qty = int(line.get("free_qty", 0))
        if received_qty <= 0 or accepted_qty < 0 or rejected_qty < 0 or free_qty < 0:
            raise ProcurementError("VALIDATION_ERROR", "Invalid receipt line quantities")
        if accepted_qty + rejected_qty > received_qty:
            raise ProcurementError("VALIDATION_ERROR", "accepted_qty + rejected_qty cannot exceed received_qty")
        if accepted_qty > 0 and line["expiry_date"] <= date.today():
            raise ProcurementError("VALIDATION_ERROR", "Cannot accept expired stock batch")

        total_accepted += accepted_qty
        total_rejected += rejected_qty
        line_id = uuid4()
        insp_status = (
            InspectionStatus.ACCEPTED
            if accepted_qty > 0
            else (InspectionStatus.REJECTED if rejected_qty > 0 else InspectionStatus.PENDING)
        )
        grn_line = GoodsReceiptLine(
            id=line_id,
            goods_receipt_id=grn_id,
            purchase_order_item_id=line.get("purchase_order_item_id"),
            product_id=line["product_id"],
            storage_location_id=line.get("storage_location_id"),
            batch_number=line["batch_number"].strip(),
            expiry_date=line["expiry_date"],
            received_qty=received_qty,
            accepted_qty=accepted_qty,
            rejected_qty=rejected_qty,
            free_qty=free_qty,
            purchase_rate=Decimal(str(line["purchase_rate"])),
            mrp=Decimal(str(line["mrp"])),
            inspection_status=insp_status,
            rejection_reason=line.get("rejection_reason"),
        )
        db.add(grn_line)

        # CRITICAL: Only physically accepted, non-expired stock enters sellable StockBatch.
        if accepted_qty > 0:
            batch_id = uuid4()
            batch = StockBatch(
                id=batch_id,
                product_id=line["product_id"],
                warehouse_id=warehouse_id,
                storage_location_id=line.get("storage_location_id"),
                goods_receipt_line_id=line_id,
                batch_number=line["batch_number"].strip(),
                expiry_date=line["expiry_date"],
                purchase_rate=Decimal(str(line["purchase_rate"])),
                mrp=Decimal(str(line["mrp"])),
                quantity_received=accepted_qty,
                quantity_available=accepted_qty,
                free_quantity_received=free_qty,
                quality_status=BatchQualityStatus.ACCEPTED,
            )
            db.add(batch)
            db.add(
                StockMovement(
                    stock_batch_id=batch_id,
                    warehouse_id=warehouse_id,
                    movement_type="GRN_RECEIPT",
                    quantity_delta=accepted_qty,
                    before_qty=0,
                    after_qty=accepted_qty,
                    reference_type="goods_receipt",
                    reference_id=grn_id,
                    created_by=actor.id,
                )
            )

    if total_accepted > 0 and total_rejected == 0:
        grn.status = GoodsReceiptStatus.POSTED
    elif total_accepted > 0:
        grn.status = GoodsReceiptStatus.PARTIALLY_ACCEPTED
    else:
        grn.status = GoodsReceiptStatus.REJECTED

    if po is not None:
        po.status = PurchaseOrderStatus.PARTIALLY_RECEIVED if partial_receipt else PurchaseOrderStatus.RECEIVED

    await record_audit_event(
        db,
        action="grn.posted",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="goods_receipt",
        entity_id=str(grn_id),
        metadata={"grn_number": grn.grn_number, "supplier_id": str(supplier_id)},
        ip_address=ip_address,
    )
    await db.commit()
    return grn
