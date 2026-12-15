from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import AuditEvent, PriceList, Product, Scheme, SchemeType, TaxConfiguration
from app.services.catalog_service import (
    BulkProductRow,
    CatalogError,
    bulk_import_products,
    create_product,
    deactivate_product,
    get_product,
    search_products,
    update_product,
    validate_bulk_import_rows,
)
from app.services.pricing_service import (
    ChemistPricingView,
    PricingError,
    StaffPricingView,
    TaxRateSet,
    calculate_pricing_breakdown,
    create_tax_configuration,
    evaluate_scheme,
    resolve_product_pricing,
    upsert_price_list,
)


class _FakeScalars:
    def __init__(self, items):
        self._items = list(items)

    def all(self):
        return list(self._items)


class _FakeResult:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value

    def scalar_one(self):
        return self._value

    def scalars(self):
        return _FakeScalars(self._value if isinstance(self._value, list) else [])


class _FakeAsyncSession:
    def __init__(self, results=None):
        self._results = list(results or [])
        self.statements = []
        self.added = []
        self.committed = 0
        self.rolled_back = 0

    def add(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = uuid4()
        self.added.append(obj)

    async def flush(self):
        return None

    async def commit(self):
        self.committed += 1

    async def rollback(self):
        self.rolled_back += 1

    async def execute(self, stmt):
        self.statements.append(stmt)
        if not self._results:
            return _FakeResult(None)
        return _FakeResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_catalog_crud_and_duplicate_detection():
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)

    with pytest.raises(PermissionDeniedError):
        await create_product(
            _FakeAsyncSession(),
            actor=shopkeeper,
            name="Azithral 500",
            pack_size="10S",
        )

    db_create = _FakeAsyncSession([None])
    product = await create_product(
        db_create,
        actor=warehouse,
        name="Azithral 500MG Tab",
        pack_size="10S",
        barcode="8901234567890",
        composition="Azithromycin 500mg",
        manufacturer="Alembic",
        category="Antibiotics",
        hsn_code="30041090",
        default_mrp=Decimal("126.73"),
        default_trade_rate=Decimal("96.56"),
        cgst_rate=Decimal("6.00"),
        sgst_rate=Decimal("6.00"),
        igst_rate=Decimal("12.00"),
    )
    assert product.sku_code == "8901234567890"
    assert db_create.committed == 1
    assert any(isinstance(x, AuditEvent) and x.action == "catalog.product_created" for x in db_create.added)

    # Duplicate name/pack or barcode triggers CONFLICT
    with pytest.raises(CatalogError) as exc_dup:
        await create_product(
            _FakeAsyncSession([product]),
            actor=warehouse,
            name="azithral 500mg tab",
            pack_size="10s",
        )
    assert exc_dup.value.code == "CONFLICT"

    updated = await update_product(
        _FakeAsyncSession([product, None]),
        actor=warehouse,
        product_id=product.id,
        display_priority=10,
        default_trade_rate=Decimal("98.00"),
    )
    assert updated.display_priority == 10
    assert updated.default_trade_rate == Decimal("98.00")

    deactivated = await deactivate_product(
        _FakeAsyncSession([product]),
        actor=warehouse,
        product_id=product.id,
        reason="Discontinued pack",
    )
    assert deactivated.is_active is False
    assert deactivated.deleted_at is not None


@pytest.mark.asyncio
async def test_catalog_bulk_import_validation_and_skip():
    warehouse = _actor(Role.WAREHOUSE)
    rows = [
        BulkProductRow(
            name="Paracetamol 650",
            pack_size="15S",
            barcode="EAN-001",
            default_mrp=Decimal("32.00"),
            default_trade_rate=Decimal("24.00"),
            cgst_rate=Decimal("6.00"),
            sgst_rate=Decimal("6.00"),
            igst_rate=Decimal("12.00"),
        ),
        BulkProductRow(
            name="paracetamol 650",
            pack_size="15s",
            barcode="EAN-002",
        ),  # intra-batch duplicate
        BulkProductRow(
            name="",
            pack_size="10S",
            default_mrp=Decimal("-5.00"),
        ),  # invalid name
        BulkProductRow(
            name="Existing Med",
            pack_size="10S",
            barcode="EAN-EXISTS",
        ),
    ]

    val_errors = validate_bulk_import_rows(rows)
    assert [e.row_number for e in val_errors] == [2, 3]
    assert val_errors[0].code == "DUPLICATE_IN_BATCH"
    assert val_errors[1].code == "VALIDATION_ERROR"

    existing_product = Product(id=uuid4(), name="Existing Med", pack_size="10S", sku_code="EAN-EXISTS")
    # Row 1 duplicate check -> None; Row 4 duplicate check -> existing_product
    db = _FakeAsyncSession([None, existing_product])
    result = await bulk_import_products(db, actor=warehouse, rows=rows, skip_existing=True)
    assert result.created_count == 1
    assert result.skipped_count == 1
    assert len(result.errors) == 3
    assert result.products[0].sku_code == "EAN-001"


@pytest.mark.asyncio
async def test_catalog_search_filtering_sorting_and_pagination():
    shopkeeper = _actor(Role.SHOPKEEPER)
    p1 = Product(id=uuid4(), name="Amoxycillin 500", pack_size="10S", sku_code="BAR-111", is_active=True)
    db = _FakeAsyncSession([25, [p1]])

    page = await search_products(
        db,
        actor=shopkeeper,
        search="Amoxy",
        barcode="BAR-111",
        category="Antibiotics",
        manufacturer="Cipla",
        is_cold_chain=False,
        include_inactive=True,  # shopkeeper must still get active-only filter in SQL
        sort_by="name_asc",
        page=1,
        per_page=10,
    )
    assert page.total_count == 25
    assert page.has_next_page is True
    assert len(page.items) == 1

    compiled_sql = str(db.statements[1])
    assert "products.is_active IS true" in compiled_sql
    assert "products.sku_code" in compiled_sql
    assert "ORDER BY products.name ASC" in compiled_sql

    with pytest.raises(CatalogError):
        await search_products(_FakeAsyncSession(), actor=shopkeeper, sort_by="invalid_sort")

    with pytest.raises(CatalogError):
        await get_product(_FakeAsyncSession([None]), actor=shopkeeper, product_id=uuid4())


def test_decimal_sequential_dis1_dis2_scheme_and_gst_math():
    # Uses configured 6% CGST + 6% SGST (12% slab), proving no hardcoded 2.5% GST.
    breakdown = calculate_pricing_breakdown(
        quantity=20,
        wholesale_selling_price=Decimal("100.00"),
        tax_rates=TaxRateSet(cgst_pct=Decimal("6.00"), sgst_pct=Decimal("6.00"), igst_pct=Decimal("12.00")),
        dis1_pct=Decimal("10.00"),
        dis2_pct=Decimal("5.00"),
        scheme_free_qty=2,
        mrp=Decimal("140.00"),
        supplier_purchase_cost=Decimal("70.00"),
        internal_landed_cost=Decimal("75.00"),
        is_inter_state=False,
    )
    # Gross = 2000.00 -> DIS1 (10%) = 200.00 -> 1800.00 -> DIS2 (5%) = 90.00 -> Taxable = 1710.00
    assert breakdown.gross_amount == Decimal("2000.00")
    assert breakdown.dis1_amount == Decimal("200.00")
    assert breakdown.dis2_amount == Decimal("90.00")
    assert breakdown.total_discount == Decimal("290.00")
    assert breakdown.taxable_value == Decimal("1710.00")
    assert breakdown.cgst_amount == Decimal("102.60")
    assert breakdown.sgst_amount == Decimal("102.60")
    assert breakdown.igst_amount == Decimal("0.00")
    assert breakdown.total_tax == Decimal("205.20")
    assert breakdown.line_total == Decimal("1915.20")
    # Cost across 20 billed + 2 free = 22 * 75.00 = 1650.00 -> Margin = 1710 - 1650 = 60.00
    assert breakdown.margin_amount == Decimal("60.00")
    assert isinstance(breakdown.line_total, Decimal)

    # Inter-state IGST check
    igst_breakdown = calculate_pricing_breakdown(
        quantity=10,
        wholesale_selling_price=Decimal("100.00"),
        tax_rates=TaxRateSet(cgst_pct=Decimal("9.00"), sgst_pct=Decimal("9.00"), igst_pct=Decimal("18.00")),
        is_inter_state=True,
    )
    assert igst_breakdown.cgst_amount == Decimal("0.00")
    assert igst_breakdown.sgst_amount == Decimal("0.00")
    assert igst_breakdown.igst_amount == Decimal("180.00")
    assert igst_breakdown.line_total == Decimal("1180.00")


def test_scheme_evaluation_bonus_and_non_stackable_rules():
    today = date.today()
    scheme = Scheme(
        id=uuid4(),
        code="SCH-10PLUS1",
        name="Buy 10 Get 1 + 3% Cash",
        product_id=uuid4(),
        scheme_type=SchemeType.COMBINED,
        min_qty=10,
        free_qty=1,
        extra_discount_pct=Decimal("3.00"),
        is_stackable=False,
        valid_from=today - timedelta(days=1),
        valid_to=today + timedelta(days=10),
        is_active=True,
    )
    app = evaluate_scheme(quantity=25, scheme=scheme, base_dis2_pct=Decimal("1.00"), pricing_date=today)
    assert app.free_qty == 2
    assert app.extra_discount_pct == Decimal("2.00")


@pytest.mark.asyncio
async def test_pricing_role_redaction_and_price_change_audit():
    admin = _actor(Role.ADMIN)
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)
    delivery = _actor(Role.DELIVERY)
    supplier = _actor(Role.SUPPLIER)

    product = Product(
        id=uuid4(),
        name="Cefixime 200",
        pack_size="10S",
        tax_configuration_id=uuid4(),
        default_mrp=Decimal("150.00"),
        default_trade_rate=Decimal("105.00"),
        is_active=True,
    )
    price_list = PriceList(
        id=uuid4(),
        code="PL-CEFIX-GEN",
        name="General PTR",
        product_id=product.id,
        min_qty=10,
        trade_rate=Decimal("100.00"),
        discount1_pct=Decimal("10.00"),
        discount2_pct=Decimal("2.00"),
        is_tax_inclusive=False,
        currency="INR",
        effective_from=date.today() - timedelta(days=5),
        is_active=True,
    )
    tax_cfg = TaxConfiguration(
        id=product.tax_configuration_id,
        name="GST 12%",
        hsn_code="30042019",
        cgst_rate=Decimal("6.00"),
        sgst_rate=Decimal("6.00"),
        igst_rate=Decimal("12.00"),
        cess_rate=Decimal("0.00"),
        effective_from=date.today() - timedelta(days=30),
        is_active=True,
    )

    chemist_view = await resolve_product_pricing(
        _FakeAsyncSession([product, [price_list], [], tax_cfg]),
        actor=shopkeeper,
        product_id=product.id,
        quantity=10,
        supplier_purchase_cost=Decimal("68.00"),
        internal_landed_cost=Decimal("72.00"),
    )
    assert isinstance(chemist_view, ChemistPricingView)
    assert not hasattr(chemist_view, "supplier_purchase_cost")
    assert not hasattr(chemist_view, "internal_landed_cost")
    assert not hasattr(chemist_view, "margin_amount")
    assert not hasattr(chemist_view, "margin_pct")
    assert chemist_view.chemist_visible_price == Decimal("100.00")
    assert chemist_view.line_total == Decimal("987.84")

    staff_view = await resolve_product_pricing(
        _FakeAsyncSession([product, [price_list], [], tax_cfg]),
        actor=warehouse,
        product_id=product.id,
        quantity=10,
        supplier_purchase_cost=Decimal("68.00"),
        internal_landed_cost=Decimal("72.00"),
    )
    assert isinstance(staff_view, StaffPricingView)
    assert staff_view.supplier_purchase_cost == Decimal("68.00")
    assert staff_view.internal_landed_cost == Decimal("72.00")
    assert staff_view.margin_amount == Decimal("162.00")

    for forbidden_actor in (delivery, supplier):
        with pytest.raises(PermissionDeniedError):
            await resolve_product_pricing(
                _FakeAsyncSession(), actor=forbidden_actor, product_id=product.id, quantity=10
            )

    # Missing TaxConfiguration / product tax rates raises PricingError (never hardcoded 2.5%)
    unconfigured = Product(
        id=uuid4(), name="NoTax Med", pack_size="10S", default_trade_rate=Decimal("50.00"), is_active=True
    )
    with pytest.raises(PricingError) as exc_tax:
        await resolve_product_pricing(
            _FakeAsyncSession([unconfigured, [], []]),
            actor=admin,
            product_id=unconfigured.id,
            quantity=1,
        )
    assert exc_tax.value.code == "TAX_CONFIG_MISSING"

    # Price update records AuditEvent with before/after + reason, and denies WAREHOUSE
    with pytest.raises(PermissionDeniedError):
        await upsert_price_list(
            _FakeAsyncSession(),
            actor=warehouse,
            code="PL-CEFIX-GEN",
            name="Updated PTR",
            product_id=product.id,
            trade_rate=Decimal("102.00"),
            effective_from=date.today(),
            reason="Vendor hike",
        )

    db_upsert = _FakeAsyncSession([price_list])
    updated_pl = await upsert_price_list(
        db_upsert,
        actor=admin,
        code="PL-CEFIX-GEN",
        name="Updated PTR",
        product_id=product.id,
        trade_rate=Decimal("102.00"),
        discount1_pct=Decimal("12.00"),
        discount2_pct=Decimal("2.00"),
        effective_from=date.today(),
        reason="Quarterly manufacturer revision",
    )
    assert updated_pl.trade_rate == Decimal("102.00")
    audits = [obj for obj in db_upsert.added if isinstance(obj, AuditEvent)]
    assert len(audits) == 1
    assert audits[0].action == "pricing.price_list_upserted"
    assert audits[0].after_state["reason"] == "Quarterly manufacturer revision"
    assert audits[0].after_state["before"]["trade_rate"] == "100.00"
    assert audits[0].after_state["after"]["trade_rate"] == "102.00"

    db_tax = _FakeAsyncSession()
    created_tax = await create_tax_configuration(
        db_tax,
        actor=admin,
        name="GST 5%",
        cgst_rate=Decimal("2.50"),
        sgst_rate=Decimal("2.50"),
        igst_rate=Decimal("5.00"),
        effective_from=date.today(),
        hsn_code="30049099",
    )
    assert created_tax.igst_rate == Decimal("5.00")
    assert db_tax.committed == 1
