"""Commit reviewed bill drafts into goods receipts / product catalog via root domain services."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import (
    BillDocClass,
    BillDocument,
    BillParseStatus,
    Product,
    Supplier,
    SupplierStatus,
    Warehouse,
)
from app.services.catalog_service import create_product
from app.services.procurement_service import ProcurementError, receive_goods


class BillImportError(Exception):
    def __init__(self, message: str, code: str = "BILL_IMPORT_ERROR"):
        super().__init__(message)
        self.message = message
        self.code = code


def _parse_date(value: Any) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if not value:
        raise BillImportError("invoice_date / expiry_date is required", "VALIDATION_ERROR")
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%y", "%m/%Y"):
        try:
            parsed = datetime.strptime(text, fmt)
            if fmt in ("%m/%y", "%m/%Y"):
                # treat as end of month approx — use day 28
                return date(parsed.year, parsed.month, 28)
            return parsed.date()
        except ValueError:
            continue
    raise BillImportError(f"Invalid date: {value}", "VALIDATION_ERROR")


def _as_int(value: Any, default: int = 0) -> int:
    try:
        return round(float(value))
    except (TypeError, ValueError):
        return default


def _as_decimal(value: Any, default: str = "0") -> Decimal:
    try:
        return Decimal(str(value if value is not None else default))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(default)


async def upsert_product(
    session: AsyncSession,
    *,
    actor,
    name: str,
    pack_size: str | None = None,
    manufacturer: str | None = None,
    hsn_code: str | None = None,
    default_mrp: Decimal | None = None,
) -> Product:
    pack = (pack_size or "1").strip() or "1"
    name_clean = name.strip()
    existing = (
        await session.execute(
            select(Product).where(
                and_(
                    func.lower(Product.name) == name_clean.lower(),
                    func.lower(Product.pack_size) == pack.lower(),
                    Product.deleted_at.is_(None),
                )
            )
        )
    ).scalar_one_or_none()
    if existing:
        if manufacturer and not existing.manufacturer:
            existing.manufacturer = manufacturer
        if hsn_code and not existing.hsn_code:
            existing.hsn_code = hsn_code
        if default_mrp is not None and existing.default_mrp is None:
            existing.default_mrp = default_mrp
        return existing
    return await create_product(
        session,
        actor=actor,
        name=name_clean,
        pack_size=pack,
        manufacturer=manufacturer,
        hsn_code=hsn_code,
        default_mrp=default_mrp,
    )


async def _resolve_supplier(session: AsyncSession, supplier_name: str | None) -> Supplier:
    if supplier_name:
        found = (
            await session.execute(
                select(Supplier).where(
                    and_(
                        func.lower(Supplier.business_name) == supplier_name.strip().lower(),
                        Supplier.deleted_at.is_(None),
                    )
                )
            )
        ).scalar_one_or_none()
        if found:
            return found
    approved = (
        await session.execute(
            select(Supplier)
            .where(
                and_(
                    Supplier.verification_status == SupplierStatus.APPROVED,
                    Supplier.is_active.is_(True),
                    Supplier.deleted_at.is_(None),
                )
            )
            .order_by(Supplier.created_at.asc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if approved:
        return approved
    any_sup = (
        await session.execute(
            select(Supplier)
            .where(and_(Supplier.is_active.is_(True), Supplier.deleted_at.is_(None)))
            .order_by(Supplier.created_at.asc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if any_sup is None:
        raise BillImportError(
            "No supplier configured — create an approved supplier before confirming purchase bills",
            "SUPPLIER_REQUIRED",
        )
    return any_sup


async def _resolve_warehouse(session: AsyncSession) -> Warehouse:
    wh = (
        await session.execute(
            select(Warehouse)
            .where(and_(Warehouse.is_active.is_(True)))
            .order_by(Warehouse.is_default.desc(), Warehouse.created_at.asc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if wh is None:
        raise BillImportError("No warehouse configured", "WAREHOUSE_REQUIRED")
    return wh


async def commit_purchase_draft(
    session: AsyncSession,
    *,
    actor,
    draft: dict[str, Any],
    source_note: str | None = None,
):
    header = draft.get("header") or {}
    lines = draft.get("lines") or []
    if not lines:
        raise BillImportError("Purchase draft has no line items", "VALIDATION_ERROR")

    supplier = await _resolve_supplier(session, header.get("supplier_name"))
    warehouse = await _resolve_warehouse(session)

    receipt_lines: list[dict] = []
    for line in lines:
        product_name = (line.get("product_name") or "").strip()
        if not product_name:
            raise BillImportError("Each line requires product_name", "VALIDATION_ERROR")
        qty = _as_int(line.get("quantity"))
        if qty <= 0:
            continue
        product = await upsert_product(
            session,
            actor=actor,
            name=product_name,
            pack_size=line.get("pack_size"),
            manufacturer=line.get("manufacturer"),
            hsn_code=line.get("hsn_code"),
            default_mrp=_as_decimal(line.get("mrp")) or None,
        )
        expiry = _parse_date(line.get("expiry_date") or "2028-12-31")
        receipt_lines.append(
            {
                "product_id": product.id,
                "batch_number": str(line.get("batch_number") or "UNKNOWN"),
                "expiry_date": expiry,
                "received_qty": qty + _as_int(line.get("free_quantity")),
                "accepted_qty": qty + _as_int(line.get("free_quantity")),
                "rejected_qty": 0,
                "free_qty": _as_int(line.get("free_quantity")),
                "purchase_rate": _as_decimal(line.get("rate")),
                "mrp": _as_decimal(line.get("mrp")),
            }
        )

    if not receipt_lines:
        raise BillImportError("No positive-quantity lines to receive", "VALIDATION_ERROR")

    try:
        grn = await receive_goods(
            session,
            actor=actor,
            supplier_id=supplier.id,
            warehouse_id=warehouse.id,
            lines=receipt_lines,
            notes=source_note
            or f"Bill import {header.get('invoice_number') or ''} from {header.get('supplier_name') or supplier.business_name}",
        )
    except ProcurementError as exc:
        raise BillImportError(exc.message, getattr(exc, "code", "PROCUREMENT_ERROR")) from exc
    return grn


async def commit_closing_stock_draft(session: AsyncSession, *, actor, draft: dict[str, Any]) -> list[uuid.UUID]:
    products = draft.get("products") or []
    ids: list[uuid.UUID] = []
    for row in products:
        name = (row.get("name") or row.get("product_name") or "").strip()
        if not name:
            continue
        product = await upsert_product(
            session,
            actor=actor,
            name=name,
            pack_size=row.get("pack_size"),
            manufacturer=row.get("manufacturer"),
            hsn_code=row.get("hsn_code"),
        )
        ids.append(product.id)
    if not ids:
        raise BillImportError("Closing stock draft has no products", "VALIDATION_ERROR")
    return ids


async def confirm_bill_import(
    session: AsyncSession,
    *,
    actor,
    bill: BillDocument,
    reviewed_draft: dict[str, Any],
) -> BillDocument:
    if bill.parse_status == BillParseStatus.COMMITTED:
        raise BillImportError("Bill already committed", "ALREADY_COMMITTED")

    doc_class_raw = (reviewed_draft.get("doc_class") or bill.doc_class.value or "UNKNOWN").upper()
    try:
        doc_class = BillDocClass(doc_class_raw)
    except ValueError as exc:
        raise BillImportError(f"Invalid doc_class: {doc_class_raw}", "VALIDATION_ERROR") from exc

    bill.parsed_json = reviewed_draft
    bill.doc_class = doc_class

    if doc_class == BillDocClass.PURCHASE:
        grn = await commit_purchase_draft(
            session,
            actor=actor,
            draft=reviewed_draft,
            source_note=f"bill:{bill.id}:{bill.original_filename}",
        )
        bill.committed_ref_type = "goods_receipt"
        bill.committed_ref_id = grn.id
    elif doc_class == BillDocClass.CLOSING_STOCK:
        ids = await commit_closing_stock_draft(session, actor=actor, draft=reviewed_draft)
        bill.committed_ref_type = "product_catalog"
        bill.committed_ref_id = ids[0] if ids else None
    elif doc_class == BillDocClass.SALE:
        raise BillImportError(
            "Sale bill import is not supported on web inventory — use order/invoice flows",
            "UNSUPPORTED_DOC_CLASS",
        )
    else:
        raise BillImportError("Set document class to PURCHASE or CLOSING_STOCK before confirm", "VALIDATION_ERROR")

    bill.parse_status = BillParseStatus.COMMITTED
    bill.error_message = None
    await session.flush()
    return bill
