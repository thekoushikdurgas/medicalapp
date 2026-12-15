from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import (
    BatchQualityStatus,
    CreditNote,
    CustomerLedgerEntry,
    Invoice,
    InvoiceLine,
    InvoiceReturn,
    LedgerDirection,
    ReturnDispositionStatus,
    StockBatch,
    StockMovement,
)
from app.services.returns_service import (
    ReturnsError,
    approve_return_disposition,
    create_invoice_return,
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
async def test_create_invoice_return_quarantines_and_issues_credit_note():
    warehouse = _actor(Role.WAREHOUSE)
    shopkeeper = _actor(Role.SHOPKEEPER)
    inv_id = uuid4()
    line_id = uuid4()
    batch_id = uuid4()

    invoice = Invoice(
        id=inv_id,
        invoice_number="INV-1",
        shopkeeper_id=uuid4(),
        shopkeeper_profile_id=uuid4(),
        invoice_date=date.today(),
        subtotal=Decimal("100.00"),
        grand_total=Decimal("112.00"),
    )
    inv_line = InvoiceLine(
        id=line_id,
        invoice_id=inv_id,
        product_id=uuid4(),
        stock_batch_id=batch_id,
        quantity=10,
        unit_rate=Decimal("10.00"),
        taxable_value=Decimal("100.00"),
        cgst_amount=Decimal("6.00"),
        sgst_amount=Decimal("6.00"),
        igst_amount=Decimal("0.00"),
        line_total=Decimal("112.00"),
    )

    with pytest.raises(PermissionDeniedError):
        await create_invoice_return(
            _FakeAsyncSession([invoice]),
            actor=shopkeeper,
            invoice_id=inv_id,
            reason="damaged",
            items=[{"invoice_line_id": line_id, "quantity": 5}],
        )

    db = _FakeAsyncSession([invoice, [inv_line]])
    ret, cn = await create_invoice_return(
        db,
        actor=warehouse,
        invoice_id=inv_id,
        reason="near_expiry",
        items=[{"invoice_line_id": line_id, "quantity": 5}],
    )
    assert isinstance(ret, InvoiceReturn)
    assert ret.restock_status == ReturnDispositionStatus.QUARANTINED
    assert ret.grand_refund == Decimal("56.00")
    assert isinstance(cn, CreditNote)
    assert cn.grand_total == Decimal("56.00")
    assert any(isinstance(x, CustomerLedgerEntry) and x.entry_type == LedgerDirection.CREDIT and x.amount == Decimal("56.00") for x in db.added)
    assert not any(isinstance(x, StockMovement) for x in db.added)


@pytest.mark.asyncio
async def test_approve_return_disposition_restock_and_immutability():
    warehouse = _actor(Role.WAREHOUSE)
    ret_id = uuid4()
    batch_id = uuid4()
    inv_ret = InvoiceReturn(
        id=ret_id,
        invoice_id=uuid4(),
        return_number="RET-1",
        return_date=date.today(),
        reason="damaged",
        restock_status=ReturnDispositionStatus.QUARANTINED,
        refund_subtotal=Decimal("50.00"),
        refund_sgst=Decimal("3.00"),
        refund_cgst=Decimal("3.00"),
        grand_refund=Decimal("56.00"),
        created_by=warehouse.id,
    )
    ret_item = SimpleNamespace(stock_batch_id=batch_id, quantity=5)
    batch = StockBatch(
        id=batch_id,
        product_id=uuid4(),
        warehouse_id=uuid4(),
        batch_number="B1",
        expiry_date=date.today() + timedelta(days=90),
        purchase_rate=Decimal("8.00"),
        mrp=Decimal("12.00"),
        quantity_received=20,
        quantity_available=10,
        quality_status=BatchQualityStatus.ACCEPTED,
    )

    db = _FakeAsyncSession([inv_ret, [ret_item], batch])
    approved = await approve_return_disposition(
        db,
        actor=warehouse,
        invoice_return_id=ret_id,
        disposition=ReturnDispositionStatus.RESTOCKED,
    )
    assert approved.restock_status == ReturnDispositionStatus.RESTOCKED
    assert batch.quantity_available == 15
    assert any(isinstance(x, StockMovement) and x.movement_type == "RETURN_RESTOCK" for x in db.added)

    # Cannot approve twice
    with pytest.raises(ReturnsError, match="already been approved"):
        await approve_return_disposition(
            _FakeAsyncSession([inv_ret]),
            actor=warehouse,
            invoice_return_id=ret_id,
            disposition=ReturnDispositionStatus.SCRAPPED,
        )
