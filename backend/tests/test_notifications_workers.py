from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.db.models import Notification, NotificationOutbox, OutboxStatus
from app.events.bus import InMemoryEventBus
from app.services.notification_service import (
    NotificationError,
    enqueue_notification,
    list_my_notifications,
    mark_notification_read,
)
from app.workers.notification_worker import run_notification_outbox_batch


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
        self.notifications: dict = {}
        self.outbox: dict = {}

    def add(self, obj) -> None:
        if isinstance(obj, Notification):
            if obj.created_at is None:
                obj.created_at = datetime.now(UTC)
            self.notifications[obj.id] = obj
        elif isinstance(obj, NotificationOutbox):
            self.outbox[obj.id] = obj

    async def flush(self) -> None:
        return None

    async def execute(self, stmt):
        sql = str(stmt)
        params = stmt.compile().params

        if "FROM notification_outbox" in sql:
            if "idempotency_key =" in sql:
                key = next((v for k, v in params.items() if "idempotency_key" in k), None)
                return _ExecResult([o for o in self.outbox.values() if o.idempotency_key == key])
            if "status =" in sql:
                return _ExecResult(
                    [o for o in self.outbox.values() if o.status == OutboxStatus.QUEUED]
                )
            return _ExecResult(list(self.outbox.values()))

        if "FROM notifications" in sql:
            if "WHERE notifications.id =" in sql:
                nid = next((v for k, v in params.items() if "id" in k), None)
                n = self.notifications.get(nid)
                return _ExecResult([n] if n else [])
            uid = next((v for k, v in params.items() if "recipient_user_id" in k), None)
            return _ExecResult([n for n in self.notifications.values() if n.recipient_user_id == uid])

        return _ExecResult([])


@pytest.mark.asyncio
async def test_event_bus_pubsub():
    bus = InMemoryEventBus()
    received = []

    async def _consume():
        async for ev in bus.subscribe("orders"):
            received.append(ev)
            break

    task = asyncio.create_task(_consume())
    await asyncio.sleep(0)
    await bus.publish("ORDER_PLACED", {"order_id": "123"}, channel="orders")
    await task
    assert len(received) == 1
    assert received[0].event_type == "ORDER_PLACED"


@pytest.mark.asyncio
async def test_idempotent_enqueue_and_retry_dead_letter():
    db = _FakeAsyncSession()
    uid = uuid4()

    n1, o1 = await enqueue_notification(
        db,
        recipient_user_id=uid,
        event_type="ORDER_PLACED",
        title="Order Placed",
        body="Order ORD-1 placed",
        idempotency_key="evt-1",
    )
    n2, o2 = await enqueue_notification(
        db,
        recipient_user_id=uid,
        event_type="ORDER_PLACED",
        title="Order Placed",
        body="Order ORD-1 placed",
        idempotency_key="evt-1",
    )
    assert n1 is not None
    assert n2 is None
    assert o1.id == o2.id

    async def _always_fail(_item):
        raise RuntimeError("smtp down")

    res1 = await run_notification_outbox_batch(db, deliver_fn=_always_fail, max_attempts=2)
    assert res1["requeued"] == 1
    assert o1.status == OutboxStatus.QUEUED

    res2 = await run_notification_outbox_batch(db, deliver_fn=_always_fail, max_attempts=2)
    assert res2["failed"] == 1
    assert o1.status == OutboxStatus.FAILED


@pytest.mark.asyncio
async def test_recipient_scoping_on_notifications():
    db = _FakeAsyncSession()
    owner = uuid4()
    other = uuid4()

    notif, _ = await enqueue_notification(
        db,
        recipient_user_id=owner,
        event_type="PAYMENT_RECORDED",
        title="Payment",
        body="Received",
    )
    assert notif is not None
    assert len(await list_my_notifications(db, user_id=owner)) == 1
    assert len(await list_my_notifications(db, user_id=other)) == 0

    with pytest.raises(NotificationError) as exc:
        await mark_notification_read(db, notification_id=notif.id, user_id=other)
    assert exc.value.code == "FORBIDDEN"

    updated = await mark_notification_read(db, notification_id=notif.id, user_id=owner)
    assert updated.is_read is True
