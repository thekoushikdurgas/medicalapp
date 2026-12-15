from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.db.models import (
    AdvancePayment,
    CustomerLedgerEntry,
    Invoice,
    InvoiceLine,
    LedgerDirection,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentMethod,
    Product,
    ShopkeeperProfile,
    Supplier,
    SupplierLedgerEntry,
)
from app.services.invoice_service import (
    InvoiceError,
    SellerDetails,
    assert_invoice_mutable,
    build_invoice_print_payload,
    generate_invoice_from_order,
    get_invoice,
)
from app.services.ledger_service import (
    LedgerError,
    get_customer_statement,
    get_supplier_statement,
    post_customer_ledger_entry,
    post_supplier_ledger_entry,
    record_advance_payment,
    record_payment,
)


class _ScalarResult:
    def __init__(self, items):
        self._items = items

    def all(self):
        return list(self._items)

    def first(self):
        return self._items[0] if self._items else None


class _ExecResult:
    def __init__(self, items):
        self._items = items

    def scalar(self):
        return self._items[0] if self._items else None

    def scalar_one_or_none(self):
        return self._items[0] if self._items else None

    def scalars(self):
        return _ScalarResult(self._items)


class _FakeAsyncSession:
    def __init__(self) -> None:
        self.invoices: dict = {}
        self.invoice_lines: list[InvoiceLine] = []
        self.orders: dict = {}
        self.order_items: list[OrderItem] = []
        self.allocations: list[OrderAllocation] = []
        self.profiles: dict = {}
        self.products: dict = {}
        self.payments: dict = {}
        self.advances: dict = {}
        self.customer_ledger: list[CustomerLedgerEntry] = []
        self.suppliers: dict = {}
        self.supplier_ledger: list[SupplierLedgerEntry] = []
        self.audits: list = []

    def add(self, obj) -> None:
        if isinstance(obj, Invoice):
            self.invoices[obj.id] = obj
        elif isinstance(obj, InvoiceLine):
            self.invoice_lines.append(obj)
        elif isinstance(obj, Payment):
            self.payments[obj.id] = obj
        elif isinstance(obj, AdvancePayment):
            self.advances[obj.id] = obj
        elif isinstance(obj, CustomerLedgerEntry):
            if obj.posted_at is None:
                obj.posted_at = datetime.now(UTC)
            self.customer_ledger.append(obj)
        elif isinstance(obj, SupplierLedgerEntry):
            if obj.posted_at is None:
                obj.posted_at = datetime.now(UTC)
            self.supplier_ledger.append(obj)
        else:
            self.audits.append(obj)

    async def flush(self) -> None:
        return None

    async def execute(self, stmt):
        sql = str(stmt)
        params = stmt.compile().params

        if "count(*)" in sql.lower():
            if "FROM invoices" in sql:
                return _ExecResult([len(self.invoices)])
            if "FROM payments" in sql:
                return _ExecResult([len(self.payments)])
            if "FROM advance_payments" in sql:
                return _ExecResult([len(self.advances)])
            return _ExecResult([0])

        if "FROM invoices" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([i for i in self.invoices.values() if i.idempotency_key == key])
            if "order_id =" in sql:
                oid = next((v for k, v in params.items() if "order_id" in k), None)
                return _ExecResult([i for i in self.invoices.values() if i.order_id == oid])
            iid = next((v for k, v in params.items() if "id" in k), None)
            if iid is not None:
                inv = self.invoices.get(iid)
                return _ExecResult([inv] if inv else [])
            return _ExecResult(list(self.invoices.values()))

        if "FROM invoice_lines" in sql:
            iid = next((v for k, v in params.items() if "invoice_id" in k), None)
            return _ExecResult([ln for ln in self.invoice_lines if ln.invoice_id == iid])

        if "FROM orders" in sql:
            ord_obj = self.orders.get(next(iter(params.values()), None))
            return _ExecResult([ord_obj] if ord_obj else [])

        if "FROM order_items" in sql:
            oid = next(iter(params.values()), None)
            return _ExecResult([it for it in self.order_items if it.order_id == oid])

        if "FROM order_allocations" in sql:
            oiid = next(iter(params.values()), None)
            return _ExecResult([a for a in self.allocations if a.order_item_id == oiid])

        if "FROM shopkeeper_profiles" in sql:
            prof = self.profiles.get(next(iter(params.values()), None))
            return _ExecResult([prof] if prof else [])

        if "FROM products" in sql:
            prod = self.products.get(next(iter(params.values()), None))
            return _ExecResult([prod] if prod else [])

        if "FROM payments" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([p for p in self.payments.values() if p.idempotency_key == key])
            return _ExecResult(list(self.payments.values()))

        if "FROM advance_payments" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([a for a in self.advances.values() if a.idempotency_key == key])
            return _ExecResult(list(self.advances.values()))

        if "FROM customer_ledger_entries" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([e for e in self.customer_ledger if e.idempotency_key == key])
            pid = next((v for k, v in params.items() if "shopkeeper_profile_id" in k), None)
            return _ExecResult([e for e in self.customer_ledger if e.shopkeeper_profile_id == pid])

        if "FROM suppliers" in sql:
            sup = self.suppliers.get(next(iter(params.values()), None))
            return _ExecResult([sup] if sup else [])

        if "FROM supplier_ledger_entries" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([e for e in self.supplier_ledger if e.idempotency_key == key])
            sid = next((v for k, v in params.items() if "supplier_id" in k), None)
            return _ExecResult([e for e in self.supplier_ledger if e.supplier_id == sid])

        return _ExecResult([])


def _seed_order(db: _FakeAsyncSession, *, buyer_gstin: str) -> tuple[Order, ShopkeeperProfile]:
    uid = uuid4()
    pid = uuid4()
    oid = uuid4()
    prod_id = uuid4()
    profile = ShopkeeperProfile(
        id=pid,
        user_id=uid,
        shop_name="MedCare Chemists",
        gstin=buyer_gstin,
        credit_limit=Decimal("50000.00"),
    )
    db.profiles[pid] = profile
    db.products[prod_id] = Product(
        id=prod_id,
        name="Amoxicillin 500",
        pack_size="1x10",
        hsn_code="3004",
    )
    order = Order(
        id=oid,
        order_number="ORD-20261215-0001",
        shopkeeper_id=uid,
        shopkeeper_profile_id=pid,
        status=OrderStatus.CONFIRMED,
    )
    db.orders[oid] = order
    db.order_items.append(
        OrderItem(
            id=uuid4(),
            order_id=oid,
            product_id=prod_id,
            quantity=10,
            free_quantity=0,
            unit_rate=Decimal("100.00"),
            taxable_value=Decimal("1000.00"),
            line_total=Decimal("1120.00"),
        )
    )
    return order, profile


@pytest.mark.asyncio
async def test_gst_invoice_cgst_sgst_vs_igst_and_immutability():
    db = _FakeAsyncSession()
    seller = SellerDetails("PharmaDist", "27AABCP1234F1Z5", "27", "DL-MH-1", "Mumbai")

    # Intra-state (27 -> 27): CGST 6% + SGST 6%
    order_intra, _ = _seed_order(db, buyer_gstin="27AABCM9999K1Z1")
    inv_intra = await generate_invoice_from_order(
        db, order_id=order_intra.id, actor_id=uuid4(), seller=seller, idempotency_key="inv-intra"
    )
    assert inv_intra.total_cgst == Decimal("60.00")
    assert inv_intra.total_sgst == Decimal("60.00")
    assert inv_intra.total_igst == Decimal("0.00")
    assert inv_intra.grand_total == Decimal("1120.00")

    # Inter-state (27 -> 29): IGST 12%
    order_inter, _ = _seed_order(db, buyer_gstin="29AABCM9999K1Z1")
    inv_inter = await generate_invoice_from_order(
        db, order_id=order_inter.id, actor_id=uuid4(), seller=seller, idempotency_key="inv-inter"
    )
    assert inv_inter.total_cgst == Decimal("0.00")
    assert inv_inter.total_sgst == Decimal("0.00")
    assert inv_inter.total_igst == Decimal("120.00")
    assert inv_inter.grand_total == Decimal("1120.00")

    # Immutability & print payload
    with pytest.raises(InvoiceError) as exc:
        assert_invoice_mutable(inv_intra)
    assert exc.value.code == "INVOICE_IMMUTABLE"

    inv, lines = await get_invoice(db, invoice_id=inv_intra.id)
    payload = build_invoice_print_payload(inv, lines)
    assert payload["invoice_number"] == inv.invoice_number
    assert len(payload["lines"]) == 1

    # Cross-chemist isolation
    with pytest.raises(InvoiceError) as forbidden:
        await get_invoice(db, invoice_id=inv_intra.id, actor_role="SHOPKEEPER", actor_user_id=uuid4())
    assert forbidden.value.code == "FORBIDDEN"


@pytest.mark.asyncio
async def test_customer_ledger_reconciliation_and_payment_idempotency():
    db = _FakeAsyncSession()
    order, profile = _seed_order(db, buyer_gstin="27AABCM9999K1Z1")
    admin_id = uuid4()

    # Invoice debit: +1120.00
    await post_customer_ledger_entry(
        db,
        shopkeeper_id=profile.user_id,
        shopkeeper_profile_id=profile.id,
        entry_type=LedgerDirection.DEBIT,
        amount=Decimal("1120.00"),
        source_type="INVOICE",
        source_id=order.id,
        posted_by=admin_id,
        idempotency_key="led-inv-1",
    )

    # Payment credit: -500.00 (duplicate idempotency key must not double-credit)
    p1 = await record_payment(
        db,
        shopkeeper_profile_id=profile.id,
        amount=Decimal("500.00"),
        payment_method=PaymentMethod.UPI,
        recorded_by=admin_id,
        reference_no="UTR123",
        idempotency_key="pay-1",
    )
    p2 = await record_payment(
        db,
        shopkeeper_profile_id=profile.id,
        amount=Decimal("500.00"),
        payment_method=PaymentMethod.UPI,
        recorded_by=admin_id,
        reference_no="UTR123",
        idempotency_key="pay-1",
    )
    assert p1.id == p2.id

    # Advance payment credit: -200.00
    await record_advance_payment(
        db,
        shopkeeper_profile_id=profile.id,
        amount=Decimal("200.00"),
        payment_method=PaymentMethod.BANK_TRANSFER,
        recorded_by=admin_id,
        idempotency_key="adv-1",
    )

    stmt = await get_customer_statement(
        db, shopkeeper_profile_id=profile.id, actor_role="SHOPKEEPER", actor_user_id=profile.user_id
    )
    assert stmt["current_balance"] == Decimal("420.00")
    assert len(stmt["entries"]) == 3

    with pytest.raises(LedgerError) as exc:
        await get_customer_statement(
            db, shopkeeper_profile_id=profile.id, actor_role="SHOPKEEPER", actor_user_id=uuid4()
        )
    assert exc.value.code == "FORBIDDEN"


@pytest.mark.asyncio
async def test_supplier_ledger_statement():
    db = _FakeAsyncSession()
    sup_id = uuid4()
    db.suppliers[sup_id] = Supplier(id=sup_id, legal_name="Cipla Distributors", code="SUP-1")
    admin_id = uuid4()

    await post_supplier_ledger_entry(
        db,
        supplier_id=sup_id,
        entry_type=LedgerDirection.CREDIT,
        amount=Decimal("5000.00"),
        source_type="PURCHASE_INVOICE",
        source_id=uuid4(),
        posted_by=admin_id,
        idempotency_key="sup-inv-1",
    )
    await post_supplier_ledger_entry(
        db,
        supplier_id=sup_id,
        entry_type=LedgerDirection.DEBIT,
        amount=Decimal("2000.00"),
        source_type="SUPPLIER_PAYMENT",
        source_id=uuid4(),
        posted_by=admin_id,
        idempotency_key="sup-pay-1",
    )

    stmt = await get_supplier_statement(db, supplier_id=sup_id)
    assert stmt["current_balance"] == Decimal("3000.00")
    assert len(stmt["entries"]) == 2
