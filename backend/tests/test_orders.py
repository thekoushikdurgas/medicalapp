from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import (
    AllocationStatus,
    AuditEvent,
    IdempotencyKey,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    OrderStatusHistory,
    PriceList,
    Product,
    ShopkeeperProfile,
    ShopkeeperStatus,
    StockBatch,
    StockMovement,
    TaxConfiguration,
    User,
    UserRole,
)
from app.services.chemist_service import (
    ChemistError,
    get_credit_headroom,
    register_chemist,
    review_chemist,
    update_credit_limit,
)
from app.services.order_service import (
    CreditLimitExceededError,
    OrderError,
    OrderLineInput,
    ShopkeeperNotApprovedError,
    get_order,
    place_order,
    transition_order_status,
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

    def scalars(self):
        return _FakeScalars(self._value if isinstance(self._value, list) else [])


class _FakeAsyncSession:
    def __init__(self, results=None):
        self._results = list(results or [])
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
        if not self._results:
            return _FakeResult(None)
        return _FakeResult(self._results.pop(0))


def _actor(role: Role, uid=None):
    return SimpleNamespace(id=uid or uuid4(), role=role)


@pytest.mark.asyncio
async def test_chemist_onboarding_approval_and_credit_update():
    db_reg = _FakeAsyncSession([None])
    user, profile = await register_chemist(
        db_reg,
        full_name="Ramesh Gupta",
        phone="9876543210",
        password="StrongChemistPass#2026",
        shop_name="Gupta Pharmacy",
        shop_address="Benachity, Durgapur",
        gstin="19AABCG1234F1Z5",
        drug_license_no="WB-20B-1029",
    )
    assert user.role == UserRole.SHOPKEEPER
    assert profile.verification_status == ShopkeeperStatus.PENDING
    assert profile.credit_limit == Decimal("0.00")

    warehouse = _actor(Role.WAREHOUSE)
    with pytest.raises(PermissionDeniedError):
        await review_chemist(
            _FakeAsyncSession([profile]), actor=warehouse, shopkeeper_profile_id=profile.id, approve=True
        )

    admin = _actor(Role.ADMIN)
    with pytest.raises(ChemistError):
        await review_chemist(
            _FakeAsyncSession([profile]), actor=admin, shopkeeper_profile_id=profile.id, approve=False
        )

    approved = await review_chemist(
        _FakeAsyncSession([profile]),
        actor=admin,
        shopkeeper_profile_id=profile.id,
        approve=True,
        credit_limit=Decimal("25000.00"),
    )
    assert approved.verification_status == ShopkeeperStatus.APPROVED
    assert approved.credit_limit == Decimal("25000.00")

    updated = await update_credit_limit(
        _FakeAsyncSession([approved]),
        actor=admin,
        shopkeeper_profile_id=approved.id,
        new_credit_limit=Decimal("50000.00"),
        reason="Quarterly credit review",
    )
    assert updated.credit_limit == Decimal("50000.00")

    headroom = await get_credit_headroom(
        _FakeAsyncSession([updated]), actor=_actor(Role.SHOPKEEPER, user.id), shopkeeper_user_id=user.id
    )
    assert headroom.available_headroom == Decimal("50000.00")


@pytest.mark.asyncio
async def test_place_order_rejects_unapproved_and_over_credit_and_stores_snapshot():
    shopkeeper_id = uuid4()
    shopkeeper = _actor(Role.SHOPKEEPER, shopkeeper_id)
    user = User(id=shopkeeper_id, phone="9876543210", password_hash="h", role=UserRole.SHOPKEEPER, full_name="S")

    product = Product(
        id=uuid4(),
        name="Azithral 500",
        pack_size="10S",
        tax_configuration_id=uuid4(),
        default_trade_rate=Decimal("100.00"),
        is_active=True,
    )
    price_list = PriceList(
        id=uuid4(),
        code="PL-AZI",
        name="AZI PTR",
        product_id=product.id,
        min_qty=1,
        trade_rate=Decimal("100.00"),
        discount1_pct=Decimal("10.00"),
        discount2_pct=Decimal("0.00"),
        is_tax_inclusive=False,
        currency="INR",
        effective_from=date.today() - timedelta(days=1),
        is_active=True,
    )
    tax_cfg = TaxConfiguration(
        id=product.tax_configuration_id,
        name="GST 12%",
        cgst_rate=Decimal("6.00"),
        sgst_rate=Decimal("6.00"),
        igst_rate=Decimal("12.00"),
        cess_rate=Decimal("0.00"),
        effective_from=date.today() - timedelta(days=10),
        is_active=True,
    )

    pending_profile = ShopkeeperProfile(
        id=uuid4(),
        user_id=shopkeeper_id,
        shop_name="Gupta Pharmacy",
        shop_address="Durgapur",
        credit_limit=Decimal("5000.00"),
        outstanding_balance=Decimal("0.00"),
        verification_status=ShopkeeperStatus.PENDING,
        is_serviceable=True,
    )
    with pytest.raises(ShopkeeperNotApprovedError):
        await place_order(
            _FakeAsyncSession([None, user, pending_profile, product, [price_list], [], tax_cfg]),
            actor=shopkeeper,
            items=[OrderLineInput(product_id=product.id, quantity=2)],
            idempotency_key="idem-pending-1",
        )

    low_credit_profile = ShopkeeperProfile(
        id=uuid4(),
        user_id=shopkeeper_id,
        shop_name="Gupta Pharmacy",
        shop_address="Durgapur",
        credit_limit=Decimal("100.00"),
        outstanding_balance=Decimal("0.00"),
        verification_status=ShopkeeperStatus.APPROVED,
        is_serviceable=True,
    )
    with pytest.raises(CreditLimitExceededError):
        await place_order(
            _FakeAsyncSession([None, user, low_credit_profile, product, [price_list], [], tax_cfg]),
            actor=shopkeeper,
            items=[OrderLineInput(product_id=product.id, quantity=2)],
            idempotency_key="idem-credit-1",
        )

    approved_profile = ShopkeeperProfile(
        id=uuid4(),
        user_id=shopkeeper_id,
        shop_name="Gupta Pharmacy",
        shop_address="Durgapur",
        credit_limit=Decimal("5000.00"),
        outstanding_balance=Decimal("0.00"),
        verification_status=ShopkeeperStatus.APPROVED,
        is_serviceable=True,
    )
    db_ok = _FakeAsyncSession([None, user, approved_profile, product, [price_list], [], tax_cfg])
    order = await place_order(
        db_ok,
        actor=shopkeeper,
        items=[OrderLineInput(product_id=product.id, quantity=2)],
        idempotency_key="idem-ok-1",
    )
    # 2 * 100 = 200 - 10% = 180 + 12% GST (21.60) = 201.60
    assert order.status == OrderStatus.PLACED
    assert order.net_amount == Decimal("201.60")
    assert any(isinstance(x, OrderItem) and x.taxable_value == Decimal("180.00") for x in db_ok.added)
    assert any(isinstance(x, OrderStatusHistory) and x.to_status == OrderStatus.PLACED for x in db_ok.added)
    assert any(isinstance(x, AuditEvent) and x.action == "order.placed" for x in db_ok.added)


@pytest.mark.asyncio
async def test_order_idempotency_returns_existing_order():
    shopkeeper_id = uuid4()
    shopkeeper = _actor(Role.SHOPKEEPER, shopkeeper_id)
    existing_order = Order(
        id=uuid4(),
        order_number="ORD-20261215-ABC123",
        shopkeeper_id=shopkeeper_id,
        status=OrderStatus.PLACED,
        net_amount=Decimal("201.60"),
    )
    idem = IdempotencyKey(id=uuid4(), key="idem-dup", resource_id=existing_order.id)
    db = _FakeAsyncSession([idem, existing_order])
    result = await place_order(
        db,
        actor=shopkeeper,
        items=[OrderLineInput(product_id=uuid4(), quantity=2)],
        idempotency_key="idem-dup",
    )
    assert result.id == existing_order.id
    assert db.committed == 0


@pytest.mark.asyncio
async def test_pre_dispatch_cancellation_releases_fefo_and_cross_chemist_denied():
    chemist_a = _actor(Role.SHOPKEEPER, uuid4())
    chemist_b = _actor(Role.SHOPKEEPER, uuid4())
    warehouse = _actor(Role.WAREHOUSE)

    order = Order(
        id=uuid4(),
        order_number="ORD-20261215-XYZ999",
        shopkeeper_id=chemist_a.id,
        status=OrderStatus.CONFIRMED,
        net_amount=Decimal("500.00"),
    )
    with pytest.raises(PermissionDeniedError):
        await get_order(_FakeAsyncSession([order]), actor=chemist_b, order_id=order.id)

    batch = StockBatch(
        id=uuid4(),
        product_id=uuid4(),
        batch_number="B-1",
        expiry_date=date.today() + timedelta(days=90),
        purchase_rate=Decimal("50.00"),
        mrp=Decimal("80.00"),
        quantity_received=100,
        quantity_available=80,
        quantity_reserved=20,
    )
    alloc = OrderAllocation(
        id=uuid4(),
        order_item_id=uuid4(),
        stock_batch_id=batch.id,
        quantity=20,
        status=AllocationStatus.RESERVED,
    )
    db_cancel = _FakeAsyncSession([order, [alloc], batch])
    cancelled = await transition_order_status(
        db_cancel,
        actor=warehouse,
        order_id=order.id,
        to_status=OrderStatus.CANCELLED,
        reason="Customer requested cancel",
    )
    assert cancelled.status == OrderStatus.CANCELLED
    assert alloc.status == AllocationStatus.RELEASED
    assert batch.quantity_available == 100
    assert batch.quantity_reserved == 0
    assert any(isinstance(x, StockMovement) and x.quantity_delta == 20 for x in db_cancel.added)

    # Dispatched order cannot be cancelled
    dispatched = Order(id=uuid4(), shopkeeper_id=chemist_a.id, status=OrderStatus.DISPATCHED)
    with pytest.raises(OrderError) as exc_inv:
        await transition_order_status(
            _FakeAsyncSession([dispatched]),
            actor=warehouse,
            order_id=dispatched.id,
            to_status=OrderStatus.CANCELLED,
        )
    assert exc_inv.value.code == "INVALID_TRANSITION"
