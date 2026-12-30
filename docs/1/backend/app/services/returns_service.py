from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.permissions import Role, require_roles
from app.db.models import (
    CreditNote,
    CustomerLedgerEntry,
    Invoice,
    InvoiceLine,
    InvoiceReturn,
    InvoiceReturnItem,
    LedgerDirection,
    ReturnDispositionStatus,
    StockBatch,
    StockMovement,
)
from app.services.auth_service import record_audit_event

TWO_PLACES = Decimal("0.01")


class ReturnsError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def _q(val: Decimal) -> Decimal:
    return val.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _actor_role(actor) -> str | None:
    if actor is None:
        return None
    role = getattr(actor, "role", None)
    return role.value if hasattr(role, "value") else (str(role) if role is not None else None)


async def create_invoice_return(
    db: AsyncSession,
    *,
    actor,
    invoice_id: UUID,
    reason: str,
    items: list[dict],
    ip_address: str | None = None,
) -> tuple[InvoiceReturn, CreditNote]:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    if not reason.strip() or not items:
        raise ReturnsError("VALIDATION_ERROR", "Return reason and at least one item are required")

    invoice = (await db.execute(select(Invoice).where(Invoice.id == invoice_id))).scalar_one_or_none()
    if invoice is None:
        raise ReturnsError("NOT_FOUND", "Invoice not found")

    inv_lines = list((await db.execute(select(InvoiceLine).where(InvoiceLine.invoice_id == invoice.id))).scalars().all())
    line_by_id = {ln.id: ln for ln in inv_lines}

    ret_id = uuid4()
    now = datetime.now(UTC)
    refund_subtotal = Decimal("0.00")
    refund_cgst = Decimal("0.00")
    refund_sgst = Decimal("0.00")
    refund_igst = Decimal("0.00")
    ret_items: list[InvoiceReturnItem] = []

    for entry in items:
        line_id = entry["invoice_line_id"]
        qty = int(entry["quantity"])
        inv_line = line_by_id.get(line_id)
        if inv_line is None:
            raise ReturnsError("VALIDATION_ERROR", f"InvoiceLine {line_id} not found on invoice")
        if qty <= 0 or qty > inv_line.quantity:
            raise ReturnsError("VALIDATION_ERROR", "Return quantity must be between 1 and invoiced quantity")

        ratio = Decimal(qty) / Decimal(inv_line.quantity)
        taxable_ref = _q(inv_line.taxable_value * ratio)
        cgst_ref = _q(inv_line.cgst_amount * ratio)
        sgst_ref = _q(inv_line.sgst_amount * ratio)
        igst_ref = _q(inv_line.igst_amount * ratio)
        line_ref = _q(taxable_ref + cgst_ref + sgst_ref + igst_ref)

        refund_subtotal += taxable_ref
        refund_cgst += cgst_ref
        refund_sgst += sgst_ref
        refund_igst += igst_ref

        ret_items.append(
            InvoiceReturnItem(
                invoice_return_id=ret_id,
                invoice_line_id=inv_line.id,
                product_id=inv_line.product_id,
                stock_batch_id=inv_line.stock_batch_id,
                quantity=qty,
                unit_rate_snapshot=inv_line.unit_rate,
                taxable_refund=taxable_ref,
                sgst_refund=sgst_ref,
                cgst_refund=cgst_ref,
                igst_refund=igst_ref,
                refund_amount=line_ref,
            )
        )

    grand_refund = _q(refund_subtotal + refund_cgst + refund_sgst + refund_igst)
    inv_return = InvoiceReturn(
        id=ret_id,
        invoice_id=invoice.id,
        return_number=f"RET-{now.strftime('%Y%m%d')}-{str(ret_id)[:8].upper()}",
        return_date=date.today(),
        reason=reason.strip(),
        restock_status=ReturnDispositionStatus.QUARANTINED,
        refund_subtotal=_q(refund_subtotal),
        refund_sgst=_q(refund_sgst),
        refund_cgst=_q(refund_cgst),
        refund_igst=_q(refund_igst),
        grand_refund=grand_refund,
        created_by=actor.id,
    )
    db.add(inv_return)
    for ri in ret_items:
        db.add(ri)

    cn_id = uuid4()
    credit_note = CreditNote(
        id=cn_id,
        credit_note_number=f"CN-{now.strftime('%Y%m%d')}-{str(cn_id)[:8].upper()}",
        invoice_id=invoice.id,
        invoice_return_id=ret_id,
        shopkeeper_id=invoice.shopkeeper_id,
        shopkeeper_profile_id=invoice.shopkeeper_profile_id,
        issue_date=date.today(),
        currency=invoice.currency or "INR",
        subtotal=_q(refund_subtotal),
        sgst_amount=_q(refund_sgst),
        cgst_amount=_q(refund_cgst),
        igst_amount=_q(refund_igst),
        grand_total=grand_refund,
        reason=reason.strip(),
    )
    db.add(credit_note)

    if grand_refund > Decimal("0.00"):
        db.add(
            CustomerLedgerEntry(
                shopkeeper_id=invoice.shopkeeper_id,
                shopkeeper_profile_id=invoice.shopkeeper_profile_id,
                entry_type=LedgerDirection.CREDIT,
                amount=grand_refund,
                currency=invoice.currency or "INR",
                source_type="credit_note",
                source_id=cn_id,
                description=f"Credit note {credit_note.credit_note_number} for return {inv_return.return_number}",
                posted_by=actor.id,
            )
        )

    await record_audit_event(
        db,
        action="returns.credit_note_issued",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="credit_note",
        entity_id=str(cn_id),
        metadata={"return_number": inv_return.return_number, "grand_total": str(grand_refund)},
        ip_address=ip_address,
    )
    await db.commit()
    return inv_return, credit_note


async def approve_return_disposition(
    db: AsyncSession,
    *,
    actor,
    invoice_return_id: UUID,
    disposition: ReturnDispositionStatus,
    ip_address: str | None = None,
) -> InvoiceReturn:
    require_roles(actor, Role.SUPER_ADMIN, Role.ADMIN, Role.WAREHOUSE)
    inv_return = (
        await db.execute(select(InvoiceReturn).where(InvoiceReturn.id == invoice_return_id).with_for_update())
    ).scalar_one_or_none()
    if inv_return is None:
        raise ReturnsError("NOT_FOUND", "InvoiceReturn not found")
    if inv_return.disposition_approved_by is not None:
        raise ReturnsError("INVALID_STATE", "Return disposition has already been approved")
    if disposition == ReturnDispositionStatus.QUARANTINED:
        raise ReturnsError("VALIDATION_ERROR", "Disposition must be RESTOCKED, SCRAPPED, or SUPPLIER_RETURNED")

    now = datetime.now(UTC)
    inv_return.restock_status = disposition
    inv_return.disposition_approved_by = actor.id
    inv_return.disposition_approved_at = now

    if disposition == ReturnDispositionStatus.RESTOCKED:
        ret_items = list(
            (await db.execute(select(InvoiceReturnItem).where(InvoiceReturnItem.invoice_return_id == inv_return.id)))
            .scalars()
            .all()
        )
        for ri in ret_items:
            if ri.stock_batch_id is None:
                continue
            batch = (
                await db.execute(select(StockBatch).where(StockBatch.id == ri.stock_batch_id).with_for_update())
            ).scalar_one_or_none()
            if batch is not None:
                before = batch.quantity_available
                batch.quantity_available += ri.quantity
                db.add(
                    StockMovement(
                        stock_batch_id=batch.id,
                        warehouse_id=batch.warehouse_id,
                        movement_type="RETURN_RESTOCK",
                        quantity_delta=ri.quantity,
                        before_qty=before,
                        after_qty=batch.quantity_available,
                        reference_type="invoice_return",
                        reference_id=inv_return.id,
                        created_by=actor.id,
                    )
                )

    await record_audit_event(
        db,
        action="returns.disposition_approved",
        actor_id=actor.id,
        actor_role=_actor_role(actor),
        entity_type="invoice_return",
        entity_id=str(inv_return.id),
        metadata={"disposition": disposition.value},
        ip_address=ip_address,
    )
    await db.commit()
    return inv_return
