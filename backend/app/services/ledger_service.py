"""Append-only customer/supplier ledgers and payment recording service."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    AdvancePayment,
    AuditEvent,
    CustomerLedgerEntry,
    LedgerDirection,
    Payment,
    PaymentMethod,
    PaymentStatus,
    ShopkeeperProfile,
    Supplier,
    SupplierLedgerEntry,
)

TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")


class LedgerError(Exception):
    """Domain error for ledger and payment operations."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _q2(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


async def _next_number(db: AsyncSession, model: type, prefix: str) -> str:
    cnt = int((await db.execute(select(func.count()).select_from(model))).scalar() or 0)
    return f"{prefix}-{date.today().strftime('%Y%m%d')}-{cnt + 1:04d}"


async def _current_customer_balance(db: AsyncSession, shopkeeper_profile_id: UUID) -> Decimal:
    entries = list(
        (
            await db.execute(
                select(CustomerLedgerEntry)
                .where(CustomerLedgerEntry.shopkeeper_profile_id == shopkeeper_profile_id)
                .order_by(CustomerLedgerEntry.posted_at.asc())
            )
        )
        .scalars()
        .all()
    )
    balance = ZERO
    for entry in entries:
        if entry.entry_type == LedgerDirection.DEBIT:
            balance += entry.amount
        else:
            balance -= entry.amount
    return _q2(balance)


async def _current_supplier_balance(db: AsyncSession, supplier_id: UUID) -> Decimal:
    entries = list(
        (
            await db.execute(
                select(SupplierLedgerEntry)
                .where(SupplierLedgerEntry.supplier_id == supplier_id)
                .order_by(SupplierLedgerEntry.posted_at.asc())
            )
        )
        .scalars()
        .all()
    )
    balance = ZERO
    for entry in entries:
        if entry.entry_type == LedgerDirection.CREDIT:
            balance += entry.amount
        else:
            balance -= entry.amount
    return _q2(balance)


async def post_customer_ledger_entry(
    db: AsyncSession,
    *,
    shopkeeper_id: UUID,
    shopkeeper_profile_id: UUID,
    entry_type: LedgerDirection,
    amount: Decimal,
    source_type: str,
    source_id: UUID,
    posted_by: UUID,
    description: str | None = None,
    idempotency_key: str | None = None,
) -> CustomerLedgerEntry:
    if amount <= ZERO:
        raise LedgerError("INVALID_AMOUNT", "Ledger entry amount must be positive")
    if idempotency_key:
        existing = (
            await db.execute(
                select(CustomerLedgerEntry).where(
                    CustomerLedgerEntry.idempotency_key == idempotency_key
                )
            )
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    prior = await _current_customer_balance(db, shopkeeper_profile_id)
    amt = _q2(amount)
    running = _q2(prior + amt) if entry_type == LedgerDirection.DEBIT else _q2(prior - amt)

    entry = CustomerLedgerEntry(
        id=uuid4(),
        shopkeeper_id=shopkeeper_id,
        shopkeeper_profile_id=shopkeeper_profile_id,
        entry_type=entry_type,
        amount=amt,
        running_balance=running,
        source_type=source_type,
        source_id=source_id,
        description=description,
        idempotency_key=idempotency_key,
        posted_by=posted_by,
    )
    db.add(entry)
    await db.flush()
    return entry


async def record_payment(
    db: AsyncSession,
    *,
    shopkeeper_profile_id: UUID,
    amount: Decimal,
    payment_method: PaymentMethod,
    recorded_by: UUID,
    reference_no: str | None = None,
    notes: str | None = None,
    idempotency_key: str | None = None,
) -> Payment:
    if amount <= ZERO:
        raise LedgerError("INVALID_AMOUNT", "Payment amount must be positive")
    if idempotency_key:
        existing = (
            await db.execute(select(Payment).where(Payment.idempotency_key == idempotency_key))
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(ShopkeeperProfile.id == shopkeeper_profile_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        raise LedgerError("SHOPKEEPER_NOT_FOUND", "Shopkeeper profile not found")

    amt = _q2(amount)
    payment = Payment(
        id=uuid4(),
        payment_number=await _next_number(db, Payment, "PAY"),
        shopkeeper_id=profile.user_id,
        shopkeeper_profile_id=profile.id,
        amount=amt,
        payment_method=payment_method,
        status=PaymentStatus.RECORDED,
        reference_no=reference_no,
        notes=notes,
        idempotency_key=idempotency_key,
        recorded_by=recorded_by,
    )
    db.add(payment)
    await db.flush()

    await post_customer_ledger_entry(
        db,
        shopkeeper_id=profile.user_id,
        shopkeeper_profile_id=profile.id,
        entry_type=LedgerDirection.CREDIT,
        amount=amt,
        source_type="PAYMENT",
        source_id=payment.id,
        posted_by=recorded_by,
        description=f"Payment {payment.payment_number} ({payment_method.value})",
        idempotency_key=f"ledger:{idempotency_key}" if idempotency_key else None,
    )
    db.add(
        AuditEvent(
            actor_id=recorded_by,
            action="payment.recorded",
            entity_type="Payment",
            entity_id=str(payment.id),
            after_state={"payment_number": payment.payment_number, "amount": str(amt)},
        )
    )
    await db.flush()
    return payment


async def record_advance_payment(
    db: AsyncSession,
    *,
    shopkeeper_profile_id: UUID,
    amount: Decimal,
    payment_method: PaymentMethod,
    recorded_by: UUID,
    reference_no: str | None = None,
    notes: str | None = None,
    idempotency_key: str | None = None,
) -> AdvancePayment:
    if amount <= ZERO:
        raise LedgerError("INVALID_AMOUNT", "Advance payment amount must be positive")
    if idempotency_key:
        existing = (
            await db.execute(
                select(AdvancePayment).where(AdvancePayment.idempotency_key == idempotency_key)
            )
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(ShopkeeperProfile.id == shopkeeper_profile_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        raise LedgerError("SHOPKEEPER_NOT_FOUND", "Shopkeeper profile not found")

    amt = _q2(amount)
    adv = AdvancePayment(
        id=uuid4(),
        receipt_number=await _next_number(db, AdvancePayment, "ADV"),
        shopkeeper_id=profile.user_id,
        shopkeeper_profile_id=profile.id,
        amount=amt,
        unapplied_amount=amt,
        payment_method=payment_method,
        reference_no=reference_no,
        notes=notes,
        idempotency_key=idempotency_key,
        recorded_by=recorded_by,
    )
    db.add(adv)
    await db.flush()

    await post_customer_ledger_entry(
        db,
        shopkeeper_id=profile.user_id,
        shopkeeper_profile_id=profile.id,
        entry_type=LedgerDirection.CREDIT,
        amount=amt,
        source_type="ADVANCE_PAYMENT",
        source_id=adv.id,
        posted_by=recorded_by,
        description=f"Advance {adv.receipt_number} ({payment_method.value})",
        idempotency_key=f"ledger:{idempotency_key}" if idempotency_key else None,
    )
    db.add(
        AuditEvent(
            actor_id=recorded_by,
            action="advance_payment.recorded",
            entity_type="AdvancePayment",
            entity_id=str(adv.id),
            after_state={"receipt_number": adv.receipt_number, "amount": str(amt)},
        )
    )
    await db.flush()
    return adv


async def get_customer_statement(
    db: AsyncSession,
    *,
    shopkeeper_profile_id: UUID,
    actor_role: str | None = None,
    actor_user_id: UUID | None = None,
    limit: int = 100,
) -> dict:
    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(ShopkeeperProfile.id == shopkeeper_profile_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        raise LedgerError("SHOPKEEPER_NOT_FOUND", "Shopkeeper profile not found")
    if actor_role == "SHOPKEEPER" and profile.user_id != actor_user_id:
        raise LedgerError("FORBIDDEN", "Cannot access another chemist's ledger")

    entries = list(
        (
            await db.execute(
                select(CustomerLedgerEntry)
                .where(CustomerLedgerEntry.shopkeeper_profile_id == shopkeeper_profile_id)
                .order_by(CustomerLedgerEntry.posted_at.asc())
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    balance = await _current_customer_balance(db, shopkeeper_profile_id)
    return {
        "shopkeeper_profile_id": shopkeeper_profile_id,
        "current_balance": balance,
        "entries": entries,
    }


async def post_supplier_ledger_entry(
    db: AsyncSession,
    *,
    supplier_id: UUID,
    entry_type: LedgerDirection,
    amount: Decimal,
    source_type: str,
    source_id: UUID,
    posted_by: UUID,
    description: str | None = None,
    idempotency_key: str | None = None,
) -> SupplierLedgerEntry:
    if amount <= ZERO:
        raise LedgerError("INVALID_AMOUNT", "Supplier ledger entry amount must be positive")
    if idempotency_key:
        existing = (
            await db.execute(
                select(SupplierLedgerEntry).where(
                    SupplierLedgerEntry.idempotency_key == idempotency_key
                )
            )
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    prior = await _current_supplier_balance(db, supplier_id)
    amt = _q2(amount)
    running = _q2(prior + amt) if entry_type == LedgerDirection.CREDIT else _q2(prior - amt)

    entry = SupplierLedgerEntry(
        id=uuid4(),
        supplier_id=supplier_id,
        entry_type=entry_type,
        amount=amt,
        running_balance=running,
        source_type=source_type,
        source_id=source_id,
        description=description,
        idempotency_key=idempotency_key,
        posted_by=posted_by,
    )
    db.add(entry)
    await db.flush()
    return entry


async def get_supplier_statement(
    db: AsyncSession,
    *,
    supplier_id: UUID,
    actor_role: str | None = None,
    actor_user_id: UUID | None = None,
    limit: int = 100,
) -> dict:
    supplier = (
        await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    ).scalar_one_or_none()
    if supplier is None:
        raise LedgerError("SUPPLIER_NOT_FOUND", "Supplier not found")
    if actor_role == "SUPPLIER" and getattr(supplier, "user_id", None) not in (None, actor_user_id):
        raise LedgerError("FORBIDDEN", "Cannot access another supplier's ledger")

    entries = list(
        (
            await db.execute(
                select(SupplierLedgerEntry)
                .where(SupplierLedgerEntry.supplier_id == supplier_id)
                .order_by(SupplierLedgerEntry.posted_at.asc())
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    balance = await _current_supplier_balance(db, supplier_id)
    return {
        "supplier_id": supplier_id,
        "current_balance": balance,
        "entries": entries,
    }
