"""Realtime event bus abstraction with in-memory fallback for tests."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

EVENT_TYPES: frozenset[str] = frozenset(
    {
        "ORDER_PLACED",
        "ORDER_CONFIRMED",
        "PICKING_STARTED",
        "ORDER_PACKED",
        "DELIVERY_ASSIGNED",
        "DELIVERY_PICKED_UP",
        "DELIVERY_UPDATED",
        "ORDER_DELIVERED",
        "PAYMENT_RECORDED",
        "LOW_STOCK",
        "EXPIRY_WARNING",
    }
)


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_type: str
    payload: dict[str, Any]
    channel: str = "pharmacy.events"
    event_id: str = field(default_factory=lambda: uuid4().hex)


class InMemoryEventBus:
    """Async Pub/Sub event bus for local/test execution."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue[DomainEvent]]] = defaultdict(list)

    async def publish(
        self,
        event_type: str,
        payload: dict[str, Any],
        *,
        channel: str = "pharmacy.events",
    ) -> DomainEvent:
        event = DomainEvent(event_type=event_type, payload=payload, channel=channel)
        for queue in list(self._subscribers.get(channel, [])):
            await queue.put(event)
        return event

    async def subscribe(self, channel: str = "pharmacy.events") -> AsyncIterator[DomainEvent]:
        queue: asyncio.Queue[DomainEvent] = asyncio.Queue()
        self._subscribers[channel].append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            if queue in self._subscribers.get(channel, []):
                self._subscribers[channel].remove(queue)


_default_bus = InMemoryEventBus()


def get_event_bus() -> InMemoryEventBus:
    """Return the process-wide event bus instance."""
    return _default_bus
