from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import (
    PermissionDeniedError,
    Role,
    require_chemist_access,
    require_delivery_access,
    require_supplier_access,
)
from app.db.models import (
    AllocationStatus,
    BatchQualityStatus,
    DeliveryStatus,
    Invoice,
    InvoiceLine,
    Order,
    OrderAllocation,
    OrderItem,
    OrderStatus,
    PodEvidenceType,
    PurchaseOrderStatus,
    ReturnDispositionStatus,
    ShopkeeperProfile,
    ShopkeeperStatus,
    StockBatch,
    SupplierStatus,
)
from app.services.delivery_service import (
    assign_delivery,
    confirm_delivery_pickup,
    submit_proof_of_delivery,
    update_delivery_status,
)
from app.services.inventory_service import (
    InsufficientStockError,
    allocate_fefo,
    release_batch_allocations,
)
from app.services.order_service import (
    CreditLimitExceededError,
    ShopkeeperNotApprovedError,
    validate_order_eligibility,
)
from app.services.procurement_service import (
    ProcurementError,
    approve_purchase_order,
    create_purchase_order,
    receive_goods,
    send_purchase_order_to_supplier,
    submit_purchase_order,
    supplier_acknowledge_purchase_order,
)
from app.services.returns_service import approve_return_disposition, create_invoice_return
from app.services.supplier_service import onboard_supplier, review_supplier, submit_supplier_offer
from app.services.warehouse_service import (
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

    async def flush(self):
        return None

    async def commit(self):
        self.committed += 1

    async def rollback(self):
        return None

    async def execute(self, stmt):
        if not self._results:
            return _FakeResult(None)
        return _FakeResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_e2e_happy_path_procurement_to_delivery_and_return():
    admin = _actor(Role.ADMIN)
    warehouse = _actor(Role.WAREHOUSE)
    supplier_user = _actor(Role.SUPPLIER)
    driver = _actor(Role.DELIVERY)
    shopkeeper = _actor(Role.SHOPKEEPER)
    wh_id = uuid4()
    prod_id = uuid4()

    # 1. Supplier onboarding -> approval -> offer -> PO -> receiving -> StockBatch
    sup_db = _FakeAsyncSession()
    supplier = await onboard_supplier(sup_db, code="E2E-SUP", business_name="E2E Pharma")
    await review_supplier(_FakeAsyncSession([supplier]), actor=admin, supplier_id=supplier.id, approve=True)
    assert supplier.verification_status == SupplierStatus.APPROVED

    offer_db = _FakeAsyncSession()
    await submit_supplier_offer(
        offer_db,
        actor=supplier_user,
        supplier_id=supplier.id,
        product_id=prod_id,
        pack_size="10x10",
        quoted_rate=Decimal("80.00"),
        valid_from=date.today(),
        valid_until=date.today() + timedelta(days=30),
        user_supplier_ids={supplier.id},
    )
    assert not any(isinstance(x, StockBatch) for x in offer_db.added)

    po = await create_purchase_order(
        _FakeAsyncSession(),
        actor=warehouse,
        supplier_id=supplier.id,
        warehouse_id=wh_id,
        items=[{"product_id": prod_id, "ordered_qty": 50, "unit_cost": Decimal("80.00")}],
    )
    await submit_purchase_order(_FakeAsyncSession([po]), actor=warehouse, po_id=po.id)
    await approve_purchase_order(_FakeAsyncSession([po]), actor=admin, po_id=po.id)
    await send_purchase_order_to_supplier(_FakeAsyncSession([po]), actor=warehouse, po_id=po.id)
    await supplier_acknowledge_purchase_order(
        _FakeAsyncSession([po]), actor=supplier_user, po_id=po.id, accept=True, user_supplier_ids={supplier.id}
    )
    assert po.status == PurchaseOrderStatus.ACKNOWLEDGED

    grn_db = _FakeAsyncSession([po])
    await receive_goods(
        grn_db,
        actor=warehouse,
        supplier_id=supplier.id,
        warehouse_id=wh_id,
        purchase_order_id=po.id,
        lines=[
            {
                "product_id": prod_id,
                "batch_number": "E2E-B1",
                "expiry_date": date.today() + timedelta(days=180),
                "received_qty": 50,
                "accepted_qty": 50,
                "rejected_qty": 0,
                "purchase_rate": Decimal("80.00"),
                "mrp": Decimal("120.00"),
            }
        ],
    )
    batch = next(x for x in grn_db.added if isinstance(x, StockBatch))
    batch.quantity_reserved = batch.quantity_reserved or 0
    assert batch.quantity_available == 50

    # 2. Order -> FEFO allocation -> picking -> packing -> challan
    oid = uuid4()
    order = Order(id=oid, order_number="ORD-E2E", shopkeeper_id=shopkeeper.id, warehouse_id=wh_id, status=OrderStatus.PLACED)
    item = OrderItem(id=uuid4(), order_id=oid, product_id=prod_id, quantity=10, picked_quantity=0, unit_rate=Decimal("100.00"))
    await confirm_order_and_allocate(_FakeAsyncSession([order, [item], [batch]]), actor=warehouse, order_id=oid)
    assert order.status == OrderStatus.CONFIRMED
    assert batch.quantity_available == 40

    alloc = OrderAllocation(id=uuid4(), order_item_id=item.id, stock_batch_id=batch.id, quantity=10, status=AllocationStatus.RESERVED)
    await verify_picking(
        _FakeAsyncSession([order, [item], [alloc]]),
        actor=warehouse,
        order_id=oid,
        picked_items=[{"order_item_id": item.id, "picked_quantity": 10}],
    )
    await pack_order(_FakeAsyncSession([order, [item]]), actor=warehouse, order_id=oid, total_cartons=1)
    await generate_delivery_challan(_FakeAsyncSession([order, [item], [alloc]]), actor=warehouse, order_id=oid, total_cartons=1)
    assert order.status == OrderStatus.DISPATCHED

    # 3. Delivery -> pickup -> POD -> delivered
    assignment = await assign_delivery(_FakeAsyncSession(), actor=warehouse, order_id=oid, delivery_boy_id=driver.id)
    await confirm_delivery_pickup(_FakeAsyncSession([assignment]), actor=driver, assignment_id=assignment.id)
    pod = await submit_proof_of_delivery(
        _FakeAsyncSession([assignment]),
        actor=driver,
        assignment_id=assignment.id,
        evidence_type=PodEvidenceType.DIGITAL_SIGNATURE,
        document_id=uuid4(),
        recipient_name="E2E Chemist",
    )
    await update_delivery_status(_FakeAsyncSession([assignment, pod]), actor=driver, assignment_id=assignment.id, status=DeliveryStatus.DELIVERED)
    assert assignment.status == DeliveryStatus.DELIVERED

    # 4. Return (quarantined) -> credit note -> restock disposition
    inv_id = uuid4()
    inv = Invoice(
        id=inv_id,
        invoice_number="INV-E2E",
        shopkeeper_id=shopkeeper.id,
        shopkeeper_profile_id=uuid4(),
        invoice_date=date.today(),
        subtotal=Decimal("1000.00"),
        grand_total=Decimal("1120.00"),
    )
    inv_line = InvoiceLine(
        id=uuid4(),
        invoice_id=inv_id,
        product_id=prod_id,
        stock_batch_id=batch.id,
        quantity=10,
        unit_rate=Decimal("100.00"),
        taxable_value=Decimal("1000.00"),
        cgst_amount=Decimal("60.00"),
        sgst_amount=Decimal("60.00"),
        igst_amount=Decimal("0.00"),
        line_total=Decimal("1120.00"),
    )
    ret, cn = await create_invoice_return(
        _FakeAsyncSession([inv, [inv_line]]),
        actor=warehouse,
        invoice_id=inv_id,
        reason="excess_stock",
        items=[{"invoice_line_id": inv_line.id, "quantity": 2}],
    )
    assert ret.restock_status == ReturnDispositionStatus.QUARANTINED
    assert cn.grand_total == Decimal("224.00")

    ret_item = SimpleNamespace(stock_batch_id=batch.id, quantity=2)
    await approve_return_disposition(
        _FakeAsyncSession([ret, [ret_item], batch]),
        actor=warehouse,
        invoice_return_id=ret.id,
        disposition=ReturnDispositionStatus.RESTOCKED,
    )
    assert batch.quantity_available == 42


@pytest.mark.asyncio
async def test_e2e_failure_cases_and_safeguards():
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)
    supplier = _actor(Role.SUPPLIER)
    driver = _actor(Role.DELIVERY)

    # Unapproved chemist & exceeded credit limit
    unapproved = ShopkeeperProfile(
        id=uuid4(), user_id=shopkeeper.id, shop_name="S1", shop_address="A1", verification_status=ShopkeeperStatus.PENDING
    )
    with pytest.raises(ShopkeeperNotApprovedError):
        validate_order_eligibility(unapproved, Decimal("100.00"))

    approved = ShopkeeperProfile(
        id=uuid4(),
        user_id=shopkeeper.id,
        shop_name="S1",
        shop_address="A1",
        verification_status=ShopkeeperStatus.APPROVED,
        credit_limit=Decimal("500.00"),
        outstanding_balance=Decimal("450.00"),
    )
    with pytest.raises(CreditLimitExceededError):
        validate_order_eligibility(approved, Decimal("100.00"))

    # Cross-tenant isolation
    with pytest.raises(PermissionDeniedError):
        require_chemist_access(shopkeeper, uuid4())
    with pytest.raises(PermissionDeniedError):
        require_supplier_access(supplier, uuid4(), {uuid4()})
    with pytest.raises(PermissionDeniedError):
        require_delivery_access(driver, uuid4())

    # Expired batch rejection
    with pytest.raises(ProcurementError, match="expired"):
        await receive_goods(
            _FakeAsyncSession(),
            actor=warehouse,
            supplier_id=uuid4(),
            warehouse_id=uuid4(),
            lines=[
                {
                    "product_id": uuid4(),
                    "batch_number": "EXP-1",
                    "expiry_date": date.today() - timedelta(days=1),
                    "received_qty": 10,
                    "accepted_qty": 10,
                    "rejected_qty": 0,
                    "purchase_rate": Decimal("10.00"),
                    "mrp": Decimal("20.00"),
                }
            ],
        )

    # Insufficient stock & cancellation release
    pid = uuid4()
    b = StockBatch(
        id=uuid4(),
        product_id=pid,
        warehouse_id=uuid4(),
        batch_number="B1",
        expiry_date=date.today() + timedelta(days=60),
        purchase_rate=Decimal("10.00"),
        mrp=Decimal("15.00"),
        quantity_received=5,
        quantity_available=5,
        quantity_reserved=0,
        quality_status=BatchQualityStatus.ACCEPTED,
    )
    with pytest.raises(InsufficientStockError):
        await allocate_fefo(_FakeAsyncSession([b]), pid, 10)

    allocs = await allocate_fefo(_FakeAsyncSession([b]), pid, 3)
    assert b.quantity_available == 2
    await release_batch_allocations(_FakeAsyncSession([b]), allocations=allocs, actor_id=shopkeeper.id)
    assert b.quantity_available == 5
