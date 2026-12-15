from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.core.permissions import Role
from app.events.bus import get_event_bus
from app.graphql.schema import Subscription, schema


class _FakeResult:
    def __init__(self, items):
        self._items = items

    def scalars(self):
        return self

    def all(self):
        return self._items if isinstance(self._items, list) else [self._items]

    def scalar_one_or_none(self):
        return self._items[0] if isinstance(self._items, list) and self._items else self._items


class _FakeAsyncSession:
    def __init__(self, results=None):
        self._results = list(results or [])
        self.committed = 0

    async def flush(self):
        return None

    async def commit(self):
        self.committed += 1

    async def execute(self, stmt):
        if not self._results:
            return _FakeResult([])
        return _FakeResult(self._results.pop(0))


def _actor(role: Role):
    return SimpleNamespace(id=uuid4(), role=role)


@pytest.mark.asyncio
async def test_my_notifications_and_mark_read():
    actor = _actor(Role.SHOPKEEPER)
    nid = uuid4()
    notif = SimpleNamespace(
        id=nid,
        recipient_user_id=actor.id,
        title="Order Confirmed",
        message="ORD-1 confirmed",
        event_type="ORDER_CONFIRMED",
        is_read=False,
    )

    res = await schema.execute(
        "query { myNotifications { id title isRead } }",
        context_value={"db": _FakeAsyncSession([[notif]]), "user": actor, "request": None},
    )
    assert res.errors is None
    assert len(res.data["myNotifications"]) == 1
    assert res.data["myNotifications"][0]["title"] == "Order Confirmed"

    res2 = await schema.execute(
        f'mutation {{ markNotificationRead(notificationId: "{nid}") {{ __typename ... on MessagePayload {{ message }} }} }}',
        context_value={"db": _FakeAsyncSession([notif]), "user": actor, "request": None},
    )
    assert res2.errors is None
    assert res2.data["markNotificationRead"]["__typename"] == "MessagePayload"
    assert notif.is_read is True


@pytest.mark.asyncio
async def test_subscription_fields_and_event_bus_stream():
    sub_fields = {f.name for f in Subscription.__strawberry_definition__.fields}
    assert {"warehouse_alerts", "order_events"}.issubset(sub_fields)

    bus = get_event_bus()
    await bus.publish("LOW_STOCK", {"entity_id": "prod-1", "message": "Low stock"})
