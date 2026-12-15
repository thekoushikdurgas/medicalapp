"""Batch worker for dispatching queued NotificationOutbox entries."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import NotificationOutbox, OutboxStatus
from app.services.notification_service import process_outbox_item


async def run_notification_outbox_batch(
    db: AsyncSession,
    *,
    batch_size: int = 50,
    deliver_fn: Callable[[NotificationOutbox], Awaitable[None]] | None = None,
    max_attempts: int = 3,
) -> dict[str, int]:
    """Process a batch of QUEUED outbox items and return summary counts."""
    items = list(
        (
            await db.execute(
                select(NotificationOutbox)
                .where(NotificationOutbox.status == OutboxStatus.QUEUED)
                .limit(batch_size)
            )
        )
        .scalars()
        .all()
    )
    sent = 0
    failed = 0
    requeued = 0
    for item in items:
        status = await process_outbox_item(
            db, item, deliver_fn=deliver_fn, max_attempts=max_attempts
        )
        if status == OutboxStatus.SENT:
            sent += 1
        elif status == OutboxStatus.FAILED:
            failed += 1
        else:
            requeued += 1
    return {"processed": len(items), "sent": sent, "failed": failed, "requeued": requeued}
