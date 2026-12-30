from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import (
    AllocationStatus,
    BatchQualityStatus,
    ChallanItem,
    DeliveryChallan,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    StockBatch,
)
from app.services.warehouse_service import (
    WarehouseError,
    confirm_order_and_allocate,
    generate_delivery_challan,
    pack_order,
    verify_picking,
)


class _FakeResult:
    def __init__(self, value):
        self._value = value

    def scalars(self):
        return self

    def all(self):
        return self._value if isinstance(self._value, list) else ([] if self._value is None else [self._value])

    def scalar_one_or_none(self):
        if isinstance(self._value, list):
            return self._value[0] if self._value else None
        return self._value


class _FakeAsyncSession:
    def __init__(self, results=None):
        self._results = list(results or [])
        self.added = []
        self.committed = 0

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        self.committed += 1

    async def execute(self, stmt):
        if not self._results:
            return _FakeResult(None)
        return _FakeResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_confirm_order_and_fefo_allocate():
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)
    oid = uuid4()
    pid = uuid4()
    order = Order(id=oid, order_number="ORD-1", shopkeeper_id=uuid4(), status=OrderStatus.PLACED)
    item = OrderItem(id=uuid4(), order_id=oid, product_id=pid, quantity=10, unit_rate=Decimal("50.00"))
    batch = StockBatch(
        id=uuid4(),
        product_id=pid,
        warehouse_id=uuid4(),
        batch_number="B1",
        expiry_date=date.today() + timedelta(days=60),
        purchase_rate=Decimal("30.00"),
        mrp=Decimal("60.00"),
        quantity_received=20,
        quantity_available=20,
        quantity_reserved=0,
        quality_status=BatchQualityStatus.ACCEPTED,
    )

    with pytest.raises(PermissionDeniedError):
        await confirm_order_and_allocate(_FakeAsyncSession([order]), actor=shopkeeper, order_id=oid)

    db = _FakeAsyncSession([order, [item], [batch]])
    confirmed = await confirm_order_and_allocate(db, actor=warehouse, order_id=oid)
    assert confirmed.status == OrderStatus.CONFIRMED
    assert batch.quantity_available == 10
    assert batch.quantity_reserved == 10
    assert any(isinstance(x, OrderAllocation) and x.quantity == 10 for x in db.added)


@pytest.mark.asyncio
async def test_picking_verification_shortage_and_packing_gate():
    warehouse = _actor(Role.WAREHOUSE)
    oid = uuid4()
    order = Order(id=oid, order_number="ORD-2", shopkeeper_id=uuid4(), status=OrderStatus.CONFIRMED)
    item = OrderItem(id=uuid4(), order_id=oid, product_id=uuid4(), quantity=10, picked_quantity=0, unit_rate=Decimal("50.00"))
    alloc = OrderAllocation(id=uuid4(), order_item_id=item.id, stock_batch_id=uuid4(), quantity=10, status=AllocationStatus.RESERVED)

    # Shortage without reason rejected
    with pytest.raises(WarehouseError, match="short_pick_reason"):
        await verify_picking(
            _FakeAsyncSession([order, [item]]),
            actor=warehouse,
            order_id=oid,
            picked_items=[{"order_item_id": item.id, "picked_quantity": 8}],
        )

    # Valid picking with shortage reason
    await verify_picking(
        _FakeAsyncSession([order, [item], [alloc]]),
        actor=warehouse,
        order_id=oid,
        picked_items=[{"order_item_id": item.id, "picked_quantity": 8, "short_pick_reason": "damaged_in_bin"}],
    )
    assert order.status == OrderStatus.PICKING
    assert item.picked_quantity == 8
    assert alloc.status == AllocationStatus.PICKED

    # Packing gate: unpicked item without short_pick_reason blocks PACKED
    unpicked = OrderItem(id=uuid4(), order_id=oid, product_id=uuid4(), quantity=5, picked_quantity=0, unit_rate=Decimal("20.00"))
    with pytest.raises(WarehouseError, match="picking checks"):
        await pack_order(_FakeAsyncSession([order, [unpicked]]), actor=warehouse, order_id=oid, total_cartons=2)

    packed = await pack_order(_FakeAsyncSession([order, [item]]), actor=warehouse, order_id=oid, total_cartons=2)
    assert packed.status == OrderStatus.PACKED


@pytest.mark.asyncio
async def test_generate_delivery_challan_and_dispatch():
    warehouse = _actor(Role.WAREHOUSE)
    oid = uuid4()
    order = Order(id=oid, order_number="ORD-3", shopkeeper_id=uuid4(), status=OrderStatus.PACKED)
    item = OrderItem(id=uuid4(), order_id=oid, product_id=uuid4(), quantity=5, picked_quantity=5, unit_rate=Decimal("20.00"))
    alloc = OrderAllocation(id=uuid4(), order_item_id=item.id, stock_batch_id=uuid4(), quantity=5, status=AllocationStatus.PICKED)

    db = _FakeAsyncSession([order, [item], [alloc]])
    challan = await generate_delivery_challan(db, actor=warehouse, order_id=oid, total_cartons=1)
    assert isinstance(challan, DeliveryChallan)
    assert challan.challan_number.startswith("DC-")
    assert order.status == OrderStatus.DISPATCHED
    assert alloc.status == AllocationStatus.DISPATCHED
    assert any(isinstance(x, ChallanItem) and x.quantity == 5 for x in db.added)
