from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import (
    PurchaseOrderStatus,
    StockBatch,
    StockMovement,
    SupplierOffer,
    SupplierStatus,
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
from app.services.supplier_service import (
    SupplierError,
    onboard_supplier,
    review_supplier,
    submit_supplier_offer,
)


class _FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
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
            return _FakeScalarResult(None)
        return _FakeScalarResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_supplier_onboarding_and_admin_review():
    db = _FakeAsyncSession()
    supplier = await onboard_supplier(
        db,
        code="sup-001",
        business_name="MedSupply India Pvt Ltd",
        gstin="27AABCU9603R1ZM",
    )
    assert supplier.code == "SUP-001"
    assert supplier.verification_status == SupplierStatus.PENDING

    warehouse = _actor(Role.WAREHOUSE)
    with pytest.raises(PermissionDeniedError):
        await review_supplier(_FakeAsyncSession([supplier]), actor=warehouse, supplier_id=supplier.id, approve=True)

    admin = _actor(Role.ADMIN)
    with pytest.raises(SupplierError):
        await review_supplier(_FakeAsyncSession([supplier]), actor=admin, supplier_id=supplier.id, approve=False)

    approved = await review_supplier(_FakeAsyncSession([supplier]), actor=admin, supplier_id=supplier.id, approve=True)
    assert approved.verification_status == SupplierStatus.APPROVED


@pytest.mark.asyncio
async def test_supplier_offer_tenant_isolation_and_no_stock_batch():
    supplier_a = uuid4()
    supplier_b = uuid4()
    supplier_user = _actor(Role.SUPPLIER)
    db = _FakeAsyncSession()

    with pytest.raises(PermissionDeniedError):
        await submit_supplier_offer(
            db,
            actor=supplier_user,
            supplier_id=supplier_b,
            product_id=uuid4(),
            pack_size="10x10",
            quoted_rate=Decimal("120.00"),
            valid_from=date.today(),
            valid_until=date.today() + timedelta(days=30),
            user_supplier_ids={supplier_a},
        )

    offer = await submit_supplier_offer(
        db,
        actor=supplier_user,
        supplier_id=supplier_a,
        product_id=uuid4(),
        pack_size="10x10",
        quoted_rate=Decimal("120.00"),
        declared_available_qty=5000,
        valid_from=date.today(),
        valid_until=date.today() + timedelta(days=30),
        user_supplier_ids={supplier_a},
    )
    assert isinstance(offer, SupplierOffer)
    assert not any(isinstance(obj, StockBatch) for obj in db.added)


@pytest.mark.asyncio
async def test_po_lifecycle_and_supplier_tenant_guard():
    supplier_id = uuid4()
    other_supplier_id = uuid4()
    warehouse_id = uuid4()
    warehouse = _actor(Role.WAREHOUSE)
    admin = _actor(Role.ADMIN)
    supplier_user = _actor(Role.SUPPLIER)

    po = await create_purchase_order(
        _FakeAsyncSession(),
        actor=warehouse,
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        items=[{"product_id": uuid4(), "ordered_qty": 10, "unit_cost": Decimal("50.00"), "tax_rate_pct": Decimal("12.00")}],
    )
    assert po.status == PurchaseOrderStatus.DRAFT
    assert po.total_amount == Decimal("560.00")

    po = await submit_purchase_order(_FakeAsyncSession([po]), actor=warehouse, po_id=po.id)
    assert po.status == PurchaseOrderStatus.SUBMITTED

    po = await approve_purchase_order(_FakeAsyncSession([po]), actor=admin, po_id=po.id)
    assert po.status == PurchaseOrderStatus.APPROVED

    po = await send_purchase_order_to_supplier(_FakeAsyncSession([po]), actor=warehouse, po_id=po.id)
    assert po.status == PurchaseOrderStatus.SENT_TO_SUPPLIER

    with pytest.raises(PermissionDeniedError):
        await supplier_acknowledge_purchase_order(
            _FakeAsyncSession([po]),
            actor=supplier_user,
            po_id=po.id,
            accept=True,
            user_supplier_ids={other_supplier_id},
        )

    po = await supplier_acknowledge_purchase_order(
        _FakeAsyncSession([po]),
        actor=supplier_user,
        po_id=po.id,
        accept=True,
        user_supplier_ids={supplier_id},
    )
    assert po.status == PurchaseOrderStatus.ACKNOWLEDGED


@pytest.mark.asyncio
async def test_physical_receiving_creates_stock_batch_only_for_accepted_qty():
    warehouse = _actor(Role.WAREHOUSE)
    db = _FakeAsyncSession()
    grn = await receive_goods(
        db,
        actor=warehouse,
        supplier_id=uuid4(),
        warehouse_id=uuid4(),
        lines=[
            {
                "product_id": uuid4(),
                "batch_number": "BATCH-GOOD-1",
                "expiry_date": date.today() + timedelta(days=365),
                "received_qty": 100,
                "accepted_qty": 90,
                "rejected_qty": 10,
                "free_qty": 5,
                "purchase_rate": Decimal("45.00"),
                "mrp": Decimal("75.00"),
            },
            {
                "product_id": uuid4(),
                "batch_number": "BATCH-BAD-1",
                "expiry_date": date.today() + timedelta(days=365),
                "received_qty": 20,
                "accepted_qty": 0,
                "rejected_qty": 20,
                "purchase_rate": Decimal("45.00"),
                "mrp": Decimal("75.00"),
            },
        ],
    )
    assert grn.grn_number.startswith("GRN-")
    batches = [obj for obj in db.added if isinstance(obj, StockBatch)]
    movements = [obj for obj in db.added if isinstance(obj, StockMovement)]
    assert len(batches) == 1
    assert batches[0].batch_number == "BATCH-GOOD-1"
    assert batches[0].quantity_available == 90
    assert batches[0].free_quantity_received == 5
    assert len(movements) == 1
    assert movements[0].quantity_delta == 90

    with pytest.raises(ProcurementError):
        await receive_goods(
            _FakeAsyncSession(),
            actor=warehouse,
            supplier_id=uuid4(),
            warehouse_id=uuid4(),
            lines=[
                {
                    "product_id": uuid4(),
                    "batch_number": "BATCH-ERR",
                    "expiry_date": date.today() + timedelta(days=365),
                    "received_qty": 10,
                    "accepted_qty": 8,
                    "rejected_qty": 5,
                    "purchase_rate": Decimal("10.00"),
                    "mrp": Decimal("20.00"),
                }
            ],
        )


@pytest.mark.asyncio
async def test_expired_inward_batch_rejected():
    warehouse = _actor(Role.WAREHOUSE)
    with pytest.raises(ProcurementError, match="expired"):
        await receive_goods(
            _FakeAsyncSession(),
            actor=warehouse,
            supplier_id=uuid4(),
            warehouse_id=uuid4(),
            lines=[
                {
                    "product_id": uuid4(),
                    "batch_number": "BATCH-EXPIRED",
                    "expiry_date": date.today() - timedelta(days=1),
                    "received_qty": 10,
                    "accepted_qty": 10,
                    "rejected_qty": 0,
                    "purchase_rate": Decimal("10.00"),
                    "mrp": Decimal("20.00"),
                }
            ],
        )


@pytest.mark.asyncio
async def test_po_mismatch_partial_receipt_and_close():
    from app.db.models import GoodsReceiptStatus
    from app.services.procurement_service import close_purchase_order

    supplier_id = uuid4()
    warehouse_id = uuid4()
    warehouse = _actor(Role.WAREHOUSE)
    admin = _actor(Role.ADMIN)

    po = await create_purchase_order(
        _FakeAsyncSession(),
        actor=warehouse,
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        items=[{"product_id": uuid4(), "ordered_qty": 10, "unit_cost": Decimal("50.00")}],
    )
    po.status = PurchaseOrderStatus.ACKNOWLEDGED

    # Supplier mismatch rejected
    with pytest.raises(ProcurementError, match="does not match"):
        await receive_goods(
            _FakeAsyncSession([po]),
            actor=warehouse,
            supplier_id=uuid4(),
            warehouse_id=warehouse_id,
            purchase_order_id=po.id,
            lines=[
                {
                    "product_id": uuid4(),
                    "batch_number": "B1",
                    "expiry_date": date.today() + timedelta(days=90),
                    "received_qty": 5,
                    "accepted_qty": 5,
                    "rejected_qty": 0,
                    "purchase_rate": Decimal("50.00"),
                    "mrp": Decimal("70.00"),
                }
            ],
        )

    # Partial receipt sets PARTIALLY_RECEIVED and PARTIALLY_ACCEPTED
    grn = await receive_goods(
        _FakeAsyncSession([po]),
        actor=warehouse,
        supplier_id=supplier_id,
        warehouse_id=warehouse_id,
        purchase_order_id=po.id,
        partial_receipt=True,
        lines=[
            {
                "product_id": uuid4(),
                "batch_number": "B1",
                "expiry_date": date.today() + timedelta(days=90),
                "received_qty": 5,
                "accepted_qty": 4,
                "rejected_qty": 1,
                "purchase_rate": Decimal("50.00"),
                "mrp": Decimal("70.00"),
            }
        ],
    )
    assert grn.status == GoodsReceiptStatus.PARTIALLY_ACCEPTED
    assert po.status == PurchaseOrderStatus.PARTIALLY_RECEIVED

    closed_po = await close_purchase_order(_FakeAsyncSession([po]), actor=admin, po_id=po.id)
    assert closed_po.status == PurchaseOrderStatus.CLOSED


@pytest.mark.asyncio
async def test_graphql_procurement_invalid_uuid_and_rbac():
    from app.graphql.schema import schema

    admin = _actor(Role.ADMIN)
    res = await schema.execute(
        'mutation { reviewSupplier(supplierId: "not-a-uuid", approve: true) { __typename ... on AuthErrorType { code message } } }',
        context_value={"db": _FakeAsyncSession(), "user": admin, "request": None},
    )
    assert res.errors is None
    assert res.data["reviewSupplier"]["__typename"] == "AuthErrorType"
    assert res.data["reviewSupplier"]["code"] == "VALIDATION_ERROR"

    shopkeeper = _actor(Role.SHOPKEEPER)
    res2 = await schema.execute(
        'query { goodsReceipts { id } }',
        context_value={"db": _FakeAsyncSession(), "user": shopkeeper, "request": None},
    )
    assert res2.errors is not None
    assert res2.errors[0].extensions["code"] == "FORBIDDEN"


@pytest.mark.asyncio
async def test_delivery_role_forbidden_on_procurement_queries():
    from app.graphql.schema import schema

    delivery = _actor(Role.DELIVERY)
    for query_str in ("query { purchaseOrders { id } }", "query { goodsReceipts { id } }"):
        res = await schema.execute(
            query_str,
            context_value={"db": _FakeAsyncSession(), "user": delivery, "request": None},
        )
        assert res.errors is not None
        assert res.errors[0].extensions["code"] == "FORBIDDEN"
