from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from app.db.models import (
    BatchQualityStatus,
    CustomerLedgerEntry,
    Invoice,
    InvoiceStatus,
    LedgerDirection,
    ShopkeeperProfile,
    StockBatch,
    Supplier,
    SupplierLedgerEntry,
)
from app.services.reporting_service import (
    ReportingError,
    export_report_csv,
    get_chemist_statement_report,
    get_inventory_health_report,
    get_sales_summary_report,
    get_supplier_settlement_report,
)


class _ScalarResult:
    def __init__(self, items):
        self._items = items

    def all(self):
        return list(self._items)


class _ExecResult:
    def __init__(self, items):
        self._items = items

    def scalar_one_or_none(self):
        return self._items[0] if self._items else None

    def scalars(self):
        return _ScalarResult(self._items)


class _FakeAsyncSession:
    def __init__(self) -> None:
        self.invoices: list[Invoice] = []
        self.batches: list[StockBatch] = []
        self.profiles: dict = {}
        self.customer_ledger: list[CustomerLedgerEntry] = []
        self.suppliers: dict = {}
        self.supplier_ledger: list[SupplierLedgerEntry] = []

    async def execute(self, stmt):
        sql = str(stmt)
        params = stmt.compile().params

        if "FROM invoices" in sql:
            return _ExecResult(self.invoices)
        if "FROM stock_batches" in sql:
            return _ExecResult(self.batches)
        if "FROM shopkeeper_profiles" in sql:
            pid = next((v for k, v in params.items() if "id" in k), None)
            p = self.profiles.get(pid)
            return _ExecResult([p] if p else [])
        if "FROM customer_ledger_entries" in sql:
            pid = next((v for k, v in params.items() if "shopkeeper_profile_id" in k), None)
            return _ExecResult([e for e in self.customer_ledger if e.shopkeeper_profile_id == pid])
        if "FROM suppliers" in sql:
            sid = next((v for k, v in params.items() if "id" in k), None)
            s = self.suppliers.get(sid)
            return _ExecResult([s] if s else [])
        if "FROM supplier_ledger_entries" in sql:
            sid = next((v for k, v in params.items() if "supplier_id" in k), None)
            return _ExecResult([e for e in self.supplier_ledger if e.supplier_id == sid])
        return _ExecResult([])


@pytest.mark.asyncio
async def test_sales_and_inventory_reports_and_csv_export():
    db = _FakeAsyncSession()
    db.invoices.append(
        Invoice(
            id=uuid4(),
            order_id=uuid4(),
            shopkeeper_id=uuid4(),
            shopkeeper_profile_id=uuid4(),
            invoice_number="INV-1",
            invoice_date=date.today(),
            status=InvoiceStatus.POSTED,
            seller_snapshot={},
            buyer_snapshot={},
            subtotal=Decimal("100.00"),
            total_discount=Decimal("0.00"),
            taxable_value=Decimal("100.00"),
            total_sgst=Decimal("6.00"),
            total_cgst=Decimal("6.00"),
            total_igst=Decimal("0.00"),
            grand_total=Decimal("112.00"),
            posted_by=uuid4(),
        )
    )
    db.batches.append(
        StockBatch(
            id=uuid4(),
            product_id=uuid4(),
            warehouse_id=uuid4(),
            batch_number="B-1",
            expiry_date=date.today() + timedelta(days=10),
            quality_status=BatchQualityStatus.ACCEPTED,
        )
    )

    sales = await get_sales_summary_report(db, actor_role="ADMIN")
    assert sales["invoice_count"] == 1
    assert sales["total_grand_total"] == Decimal("112.00")

    csv_text = export_report_csv(sales["rows"])
    assert "invoice_number,invoice_date" in csv_text
    assert "INV-1" in csv_text

    inv = await get_inventory_health_report(db, actor_role="WAREHOUSE")
    assert inv["near_expiry_count"] == 1
    assert inv["low_stock_count"] == 1

    with pytest.raises(ReportingError) as denied:
        await get_sales_summary_report(db, actor_role="DELIVERY")
    assert denied.value.code == "FORBIDDEN"


@pytest.mark.asyncio
async def test_chemist_and_supplier_reports_and_isolation():
    db = _FakeAsyncSession()
    uid = uuid4()
    pid = uuid4()
    sid = uuid4()
    db.profiles[pid] = ShopkeeperProfile(
        id=pid, user_id=uid, shop_name="Care Pharmacy", gstin="27AABCM9999K1Z1"
    )
    db.customer_ledger.append(
        CustomerLedgerEntry(
            id=uuid4(),
            shopkeeper_id=uid,
            shopkeeper_profile_id=pid,
            entry_type=LedgerDirection.DEBIT,
            amount=Decimal("500.00"),
            source_type="INVOICE",
            source_id=uuid4(),
            posted_by=uuid4(),
        )
    )
    db.suppliers[sid] = Supplier(id=sid, legal_name="Sun Pharma", code="SUP-1")
    db.supplier_ledger.append(
        SupplierLedgerEntry(
            id=uuid4(),
            supplier_id=sid,
            entry_type=LedgerDirection.CREDIT,
            amount=Decimal("1200.00"),
            source_type="PURCHASE_INVOICE",
            source_id=uuid4(),
            posted_by=uuid4(),
        )
    )

    chem = await get_chemist_statement_report(
        db, actor_role="SHOPKEEPER", actor_user_id=uid, shopkeeper_profile_id=pid
    )
    assert chem["current_balance"] == Decimal("500.00")

    with pytest.raises(ReportingError) as chem_denied:
        await get_chemist_statement_report(
            db, actor_role="SHOPKEEPER", actor_user_id=uuid4(), shopkeeper_profile_id=pid
        )
    assert chem_denied.value.code == "FORBIDDEN"

    sup = await get_supplier_settlement_report(
        db, actor_role="SUPPLIER", actor_user_id=uuid4(), supplier_id=sid
    )
    assert sup["current_balance"] == Decimal("1200.00")
