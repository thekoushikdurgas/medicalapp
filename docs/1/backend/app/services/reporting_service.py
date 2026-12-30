"""Role-scoped DB-backed reporting and CSV export service."""

from __future__ import annotations

import csv
import io
from datetime import date, timedelta
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    BatchQualityStatus,
    CustomerLedgerEntry,
    Invoice,
    LedgerDirection,
    ShopkeeperProfile,
    StockBatch,
    Supplier,
    SupplierLedgerEntry,
)

ZERO = Decimal(0)


class ReportingError(Exception):
    """Domain error for reporting and analytics operations."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _require_role(actor_role: str, allowed: frozenset[str]) -> None:
    if actor_role not in allowed:
        raise ReportingError("FORBIDDEN", f"Role '{actor_role}' is not authorized for this report")


async def get_sales_summary_report(
    db: AsyncSession,
    *,
    actor_role: str,
    date_from: date | None = None,
    date_to: date | None = None,
    warehouse_id: UUID | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Return sales summary aggregated from posted GST invoices (ADMIN/SUPER_ADMIN)."""
    _require_role(actor_role, frozenset({"ADMIN", "SUPER_ADMIN"}))
    stmt = select(Invoice).order_by(Invoice.invoice_date.desc()).offset(offset).limit(limit)
    if date_from is not None:
        stmt = stmt.where(Invoice.invoice_date >= date_from)
    if date_to is not None:
        stmt = stmt.where(Invoice.invoice_date <= date_to)
    if warehouse_id is not None:
        stmt = stmt.where(Invoice.warehouse_id == warehouse_id)

    invoices = list((await db.execute(stmt)).scalars().all())
    total_taxable = sum((inv.taxable_value for inv in invoices), ZERO)
    total_tax = sum((inv.total_cgst + inv.total_sgst + inv.total_igst for inv in invoices), ZERO)
    total_grand = sum((inv.grand_total for inv in invoices), ZERO)
    return {
        "invoice_count": len(invoices),
        "total_taxable_value": str(total_taxable),
        "total_tax": str(total_tax),
        "total_grand_total": str(total_grand),
        "rows": [
            {
                "invoice_number": inv.invoice_number,
                "invoice_date": inv.invoice_date.isoformat(),
                "taxable_value": str(inv.taxable_value),
                "grand_total": str(inv.grand_total),
                "status": inv.status.value if hasattr(inv.status, "value") else str(inv.status),
            }
            for inv in invoices
        ],
    }


async def get_inventory_health_report(
    db: AsyncSession,
    *,
    actor_role: str,
    warehouse_id: UUID | None = None,
    expiry_days: int = 30,
    low_stock_threshold: int = 20,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Return inventory health summary (ADMIN/SUPER_ADMIN/WAREHOUSE)."""
    _require_role(actor_role, frozenset({"ADMIN", "SUPER_ADMIN", "WAREHOUSE"}))
    stmt = select(StockBatch).offset(offset).limit(limit)
    if warehouse_id is not None:
        stmt = stmt.where(StockBatch.warehouse_id == warehouse_id)

    batches = list((await db.execute(stmt)).scalars().all())
    cutoff = date.today() + timedelta(days=expiry_days)
    near_expiry = 0
    low_stock = 0
    quarantined = 0
    rows: list[dict] = []

    for batch in batches:
        on_hand = getattr(batch, "quantity_on_hand", getattr(batch, "available_quantity", 0)) or 0
        reserved = getattr(batch, "quantity_reserved", getattr(batch, "reserved_quantity", 0)) or 0
        available = max(0, on_hand - reserved)
        b_status = getattr(batch, "quality_status", getattr(batch, "status", BatchQualityStatus.ACCEPTED))
        if b_status == BatchQualityStatus.QUARANTINED:
            quarantined += 1
        if b_status == BatchQualityStatus.ACCEPTED and batch.expiry_date <= cutoff:
            near_expiry += 1
        if b_status == BatchQualityStatus.ACCEPTED and available <= low_stock_threshold:
            low_stock += 1
        rows.append(
            {
                "batch_number": batch.batch_number,
                "status": b_status.value if hasattr(b_status, "value") else str(b_status),
                "expiry_date": batch.expiry_date.isoformat(),
                "available_quantity": available,
            }
        )

    return {
        "total_batches": len(batches),
        "near_expiry_count": near_expiry,
        "low_stock_count": low_stock,
        "quarantined_count": quarantined,
        "rows": rows,
    }


async def get_chemist_statement_report(
    db: AsyncSession,
    *,
    actor_role: str,
    actor_user_id: UUID,
    shopkeeper_profile_id: UUID,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Return customer ledger statement (SHOPKEEPER own profile, or ADMIN/SUPER_ADMIN)."""
    _require_role(actor_role, frozenset({"ADMIN", "SUPER_ADMIN", "SHOPKEEPER"}))
    profile = (
        await db.execute(
            select(ShopkeeperProfile).where(ShopkeeperProfile.id == shopkeeper_profile_id)
        )
    ).scalar_one_or_none()
    if profile is None:
        raise ReportingError("SHOPKEEPER_NOT_FOUND", "Shopkeeper profile not found")
    if actor_role == "SHOPKEEPER" and profile.user_id != actor_user_id:
        raise ReportingError("FORBIDDEN", "Cannot access another chemist's statement")

    entries = list(
        (
            await db.execute(
                select(CustomerLedgerEntry)
                .where(CustomerLedgerEntry.shopkeeper_profile_id == shopkeeper_profile_id)
                .order_by(CustomerLedgerEntry.posted_at.asc())
                .offset(offset)
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    balance = sum(
        (e.amount if e.entry_type == LedgerDirection.DEBIT else -e.amount for e in entries),
        ZERO,
    )
    return {
        "shopkeeper_profile_id": str(shopkeeper_profile_id),
        "current_balance": str(balance),
        "rows": [
            {
                "entry_type": e.entry_type.value if hasattr(e.entry_type, "value") else str(e.entry_type),
                "amount": str(e.amount),
                "source_type": e.source_type,
                "description": e.description or "",
            }
            for e in entries
        ],
    }


async def get_supplier_settlement_report(
    db: AsyncSession,
    *,
    actor_role: str,
    actor_user_id: UUID,
    supplier_id: UUID,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    """Return supplier settlement statement (SUPPLIER own account, or ADMIN/SUPER_ADMIN)."""
    _require_role(actor_role, frozenset({"ADMIN", "SUPER_ADMIN", "SUPPLIER"}))
    supplier = (
        await db.execute(select(Supplier).where(Supplier.id == supplier_id))
    ).scalar_one_or_none()
    if supplier is None:
        raise ReportingError("SUPPLIER_NOT_FOUND", "Supplier not found")
    if actor_role == "SUPPLIER" and getattr(supplier, "user_id", None) not in (None, actor_user_id):
        raise ReportingError("FORBIDDEN", "Cannot access another supplier's settlement report")

    entries = list(
        (
            await db.execute(
                select(SupplierLedgerEntry)
                .where(SupplierLedgerEntry.supplier_id == supplier_id)
                .order_by(SupplierLedgerEntry.posted_at.asc())
                .offset(offset)
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    balance = sum(
        (e.amount if e.entry_type == LedgerDirection.CREDIT else -e.amount for e in entries),
        ZERO,
    )
    return {
        "supplier_id": str(supplier_id),
        "current_balance": str(balance),
        "rows": [
            {
                "entry_type": e.entry_type.value if hasattr(e.entry_type, "value") else str(e.entry_type),
                "amount": str(e.amount),
                "source_type": e.source_type,
                "description": e.description or "",
            }
            for e in entries
        ],
    }


def export_report_csv(rows: list[dict], fieldnames: list[str] | None = None) -> str:
    """Serialize report rows to RFC-4180 CSV."""
    if not rows:
        return ""
    cols = fieldnames or list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()
