from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import PermissionDeniedError, Role
from app.db.models import DeliveryAssignment, DeliveryStatus, PodEvidenceType, ProofOfDelivery
from app.services.delivery_service import (
    DeliveryError,
    assign_delivery,
    confirm_delivery_pickup,
    mark_delivery_failed,
    submit_proof_of_delivery,
    update_delivery_status,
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

    async def execute(self, stmt):
        if not self._results:
            return _FakeResult(None)
        return _FakeResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_delivery_transitions_and_pod_gate():
    warehouse = _actor(Role.WAREHOUSE)
    driver_a = _actor(Role.DELIVERY)
    driver_b = _actor(Role.DELIVERY)

    assignment = await assign_delivery(
        _FakeAsyncSession(),
        actor=warehouse,
        order_id=uuid4(),
        delivery_boy_id=driver_a.id,
    )
    assert assignment.status == DeliveryStatus.ASSIGNED

    # Cross-driver isolation
    with pytest.raises(PermissionDeniedError):
        await confirm_delivery_pickup(_FakeAsyncSession([assignment]), actor=driver_b, assignment_id=assignment.id)

    await confirm_delivery_pickup(_FakeAsyncSession([assignment]), actor=driver_a, assignment_id=assignment.id)
    assert assignment.status == DeliveryStatus.PICKED_UP

    await update_delivery_status(
        _FakeAsyncSession([assignment]),
        actor=driver_a,
        assignment_id=assignment.id,
        status=DeliveryStatus.IN_TRANSIT,
    )
    assert assignment.status == DeliveryStatus.IN_TRANSIT

    # POD gate: cannot mark DELIVERED without validated ProofOfDelivery
    with pytest.raises(DeliveryError, match="Proof of Delivery"):
        await update_delivery_status(
            _FakeAsyncSession([assignment, None]),
            actor=driver_a,
            assignment_id=assignment.id,
            status=DeliveryStatus.DELIVERED,
        )

    # Submit POD then mark DELIVERED
    pod = await submit_proof_of_delivery(
        _FakeAsyncSession([assignment]),
        actor=driver_a,
        assignment_id=assignment.id,
        evidence_type=PodEvidenceType.DIGITAL_SIGNATURE,
        document_id=uuid4(),
        recipient_name="Ramesh Medicals",
    )
    assert isinstance(pod, ProofOfDelivery)
    assert pod.is_validated is True

    await update_delivery_status(
        _FakeAsyncSession([assignment, pod]),
        actor=driver_a,
        assignment_id=assignment.id,
        status=DeliveryStatus.DELIVERED,
    )
    assert assignment.status == DeliveryStatus.DELIVERED


@pytest.mark.asyncio
async def test_mark_delivery_failed_and_reattempt():
    driver = _actor(Role.DELIVERY)
    assignment = DeliveryAssignment(
        id=uuid4(),
        order_id=uuid4(),
        delivery_boy_id=driver.id,
        assigned_by=uuid4(),
        status=DeliveryStatus.IN_TRANSIT,
    )
    failed = await mark_delivery_failed(
        _FakeAsyncSession([assignment]),
        actor=driver,
        assignment_id=assignment.id,
        failure_reason="Shop closed",
        disposition_action="REATTEMPT_SCHEDULED",
    )
    assert failed.status == DeliveryStatus.FAILED
    assert failed.disposition_action == "REATTEMPT_SCHEDULED"
