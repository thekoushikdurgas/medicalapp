from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import BatchQualityStatus, StockBatch, StockMovement
from app.services.inventory_service import (
    InsufficientStockError,
    InventoryError,
    adjust_stock,
    allocate_fefo,
    allocate_order_fefo,
    quarantine_batch,
    recall_batch,
    record_damage,
    release_batch_allocations,
)


class _FakeScalarListResult:
    def __init__(self, items):
        self._items = items

    def scalars(self):
        return self

    def all(self):
        return self._items

    def scalar_one_or_none(self):
        return self._items[0] if self._items else None


class _FakeAsyncSession:
    def __init__(self, batches=None):
        self._batches = list(batches or [])
        self.added = []
        self.executed = []
        self.committed = 0

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        self.committed += 1

    async def execute(self, stmt):
        self.executed.append(stmt)
        if self._batches and isinstance(self._batches[0], list):
            return _FakeScalarListResult(self._batches.pop(0))
        return _FakeScalarListResult(self._batches)


def _batch(
    *,
    product_id=None,
    batch_number="B1",
    expiry_days=60,
    qty_avail=50,
    qty_res=0,
):
    return StockBatch(
        id=uuid4(),
        product_id=product_id or uuid4(),
        warehouse_id=uuid4(),
        batch_number=batch_number,
        expiry_date=date.today() + timedelta(days=expiry_days),
        purchase_rate=Decimal("10.00"),
        mrp=Decimal("15.00"),
        quantity_received=qty_avail,
        quantity_available=qty_avail,
        quantity_reserved=qty_res,
        quality_status=BatchQualityStatus.ACCEPTED,
    )


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_fefo_ordering_and_multi_batch_allocation():
    pid = uuid4()
    b_early = _batch(product_id=pid, batch_number="B-EARLY", expiry_days=30, qty_avail=20)
    b_late = _batch(product_id=pid, batch_number="B-LATE", expiry_days=90, qty_avail=40)

    db = _FakeAsyncSession([b_early, b_late])
    allocs = await allocate_fefo(db, pid, 35)

    assert len(allocs) == 2
    assert allocs[0].batch_number == "B-EARLY"
    assert allocs[0].quantity == 20
    assert allocs[1].batch_number == "B-LATE"
    assert allocs[1].quantity == 15
    assert b_early.quantity_available == 0
    assert b_early.quantity_reserved == 20
    assert b_late.quantity_available == 25
    assert b_late.quantity_reserved == 15


@pytest.mark.asyncio
async def test_insufficient_stock_raises():
    pid = uuid4()
    b1 = _batch(product_id=pid, qty_avail=10)
    with pytest.raises(InsufficientStockError):
        await allocate_fefo(_FakeAsyncSession([b1]), pid, 15)


@pytest.mark.asyncio
async def test_allocate_order_fefo_sorts_product_ids_for_deadlock_prevention():
    p1 = UUID("00000000-0000-0000-0000-000000000001")
    p2 = UUID("00000000-0000-0000-0000-000000000002")
    b1 = _batch(product_id=p1, batch_number="B1", qty_avail=10)
    b2 = _batch(product_id=p2, batch_number="B2", qty_avail=10)

    # Pass p2 before p1; allocate_order_fefo must allocate p1 first
    db = _FakeAsyncSession([[b1], [b2]])
    res = await allocate_order_fefo(db, order_items=[(p2, 5), (p1, 5)])
    assert list(res.keys()) == [p1, p2]


@pytest.mark.asyncio
async def test_release_batch_allocations_restores_stock():
    pid = uuid4()
    b = _batch(product_id=pid, qty_avail=30, qty_res=20)
    db = _FakeAsyncSession([b])
    allocs = await allocate_fefo(db, pid, 10)
    assert b.quantity_available == 20
    assert b.quantity_reserved == 30

    db_rel = _FakeAsyncSession([b])
    await release_batch_allocations(db_rel, allocations=allocs, actor_id=uuid4(), reason="order_cancelled")
    assert b.quantity_available == 30
    assert b.quantity_reserved == 20
    assert any(isinstance(x, StockMovement) and x.movement_type == "RESERVATION_RELEASE" for x in db_rel.added)


@pytest.mark.asyncio
async def test_quarantine_recall_damage_and_adjust_rbac():
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)
    b = _batch(qty_avail=20)

    with pytest.raises(PermissionDeniedError):
        await adjust_stock(_FakeAsyncSession([b]), actor=shopkeeper, batch_id=b.id, quantity_delta=5, reason="count")

    await quarantine_batch(_FakeAsyncSession([b]), actor=warehouse, batch_id=b.id, quarantine=True, reason="qa_hold")
    assert b.is_quarantined is True
    assert b.quality_status == BatchQualityStatus.QUARANTINED

    await recall_batch(_FakeAsyncSession([b]), actor=warehouse, batch_id=b.id, reason="manufacturer_recall")
    assert b.is_recalled is True
    assert b.quality_status == BatchQualityStatus.RECALLED

    await record_damage(_FakeAsyncSession([b]), actor=warehouse, batch_id=b.id, damaged_qty=20, reason="broken_vials")
    assert b.quantity_available == 0
    assert b.quantity_damaged == 20
    assert b.is_damaged is True

    with pytest.raises(InventoryError):
        await adjust_stock(_FakeAsyncSession([b]), actor=warehouse, batch_id=b.id, quantity_delta=-1, reason="negative")


@pytest.mark.asyncio
async def test_transfer_stock_and_quarantine_release_guards():
    from app.services.inventory_service import transfer_stock

    warehouse = _actor(Role.WAREHOUSE)
    b = _batch(qty_avail=30)
    target_wh = uuid4()

    # Happy path transfer
    moved = await transfer_stock(
        _FakeAsyncSession([b]),
        actor=warehouse,
        source_batch_id=b.id,
        target_warehouse_id=target_wh,
        quantity=10,
        reason="rebalance",
    )
    assert b.quantity_available == 20
    assert moved.warehouse_id == target_wh
    assert moved.quantity_available == 10

    # Same warehouse rejected
    with pytest.raises(InventoryError, match="differ"):
        await transfer_stock(
            _FakeAsyncSession([b]),
            actor=warehouse,
            source_batch_id=b.id,
            target_warehouse_id=b.warehouse_id,
            quantity=5,
            reason="same_wh",
        )

    # Quarantined/recalled/expired source rejected
    b.is_quarantined = True
    with pytest.raises(InventoryError, match="Cannot transfer"):
        await transfer_stock(
            _FakeAsyncSession([b]),
            actor=warehouse,
            source_batch_id=b.id,
            target_warehouse_id=target_wh,
            quantity=5,
            reason="quarantined",
        )

    # Recalled batch cannot be released from quarantine
    b.is_recalled = True
    with pytest.raises(InventoryError, match="recalled"):
        await quarantine_batch(
            _FakeAsyncSession([b]),
            actor=warehouse,
            batch_id=b.id,
            quarantine=False,
            reason="release_attempt",
        )


def test_graphql_schema_exposes_phase2_and_phase3_fields():
    from app.graphql.schema import Mutation, Query

    mutation_fields = {f.name for f in Mutation.__strawberry_definition__.fields}
    query_fields = {f.name for f in Query.__strawberry_definition__.fields}

    assert {"receive_goods", "submit_purchase_order", "adjust_stock", "transfer_stock"}.issubset(mutation_fields)
    assert {"expiry_alerts", "low_stock_alerts", "purchase_orders", "goods_receipts"}.issubset(query_fields)


@pytest.mark.asyncio
async def test_graphql_product_pricing_redacts_cost_for_shopkeeper(monkeypatch):
    from app.graphql import schema as schema_mod
    from app.services.pricing_service import (
        TaxRateSet,
        calculate_pricing_breakdown,
        project_pricing_for_role,
    )

    pid = uuid4()

    async def _fake_resolve(db, *, actor, product_id, quantity=1, **kwargs):
        bd = calculate_pricing_breakdown(
            quantity=quantity,
            mrp=Decimal("100.00"),
            wholesale_selling_price=Decimal("80.00"),
            tax_rates=TaxRateSet(cgst_pct=Decimal("6.00"), sgst_pct=Decimal("6.00"), igst_pct=Decimal("0.00")),
            supplier_purchase_cost=Decimal("60.00"),
            internal_landed_cost=Decimal("62.00"),
        )
        return project_pricing_for_role(actor=actor, product_id=product_id, breakdown=bd)

    monkeypatch.setattr(schema_mod, "svc_resolve_pricing", _fake_resolve)
    q = f'query {{ productPricing(productId: "{pid}", quantity: 1) {{ freeQuantity unitTradeRate taxableAmount grandTotal supplierPurchaseCost marginAmount }} }}'

    res_shop = await schema_mod.schema.execute(q, context_value={"db": _FakeAsyncSession(), "user": _actor(Role.SHOPKEEPER), "request": None})
    assert res_shop.errors is None
    assert res_shop.data["productPricing"]["grandTotal"] == "89.60"
    assert res_shop.data["productPricing"]["supplierPurchaseCost"] is None
    assert res_shop.data["productPricing"]["marginAmount"] is None

    res_staff = await schema_mod.schema.execute(q, context_value={"db": _FakeAsyncSession(), "user": _actor(Role.ADMIN), "request": None})
    assert res_staff.errors is None
    assert res_staff.data["productPricing"]["supplierPurchaseCost"] == "60.00"
    assert res_staff.data["productPricing"]["marginAmount"] == "18.00"
