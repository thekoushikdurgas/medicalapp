"""Transactional notification outbox, recipient-scoped queries, and retry/dead-letter handling."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Notification, NotificationOutbox, OutboxStatus
from app.events.bus import get_event_bus


class NotificationError(Exception):
    """Domain error for notification operations."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


async def enqueue_notification(
    db: AsyncSession,
    *,
    recipient_user_id: UUID,
    event_type: str,
    title: str,
    body: str,
    channel: str = "IN_APP",
    payload: dict | None = None,
    idempotency_key: str | None = None,
) -> tuple[Notification | None, NotificationOutbox]:
    """Create a Notification and queued NotificationOutbox entry idempotently."""
    if idempotency_key:
        existing = (
            await db.execute(
                select(NotificationOutbox).where(
                    NotificationOutbox.idempotency_key == idempotency_key
                )
            )
        ).scalar_one_or_none()
        if existing is not None:
            return None, existing

    notif_id = uuid4()
    notification = Notification(
        id=notif_id,
        recipient_user_id=recipient_user_id,
        category=event_type,
        title=title,
        body=body,
        channel=channel,
        is_read=False,
    )
    outbox = NotificationOutbox(
        id=uuid4(),
        event_type=event_type,
        aggregate_type="Notification",
        aggregate_id=notif_id,
        recipient_user_id=recipient_user_id,
        channel=channel,
        payload=payload or {},
        status=OutboxStatus.QUEUED,
        retry_count=0,
        idempotency_key=idempotency_key or f"notif:{notif_id}",
    )
    db.add(notification)
    db.add(outbox)
    await db.flush()
    return notification, outbox


async def list_my_notifications(
    db: AsyncSession,
    *,
    user_id: UUID,
    unread_only: bool = False,
    limit: int = 50,
) -> list[Notification]:
    stmt = (
        select(Notification)
        .where(Notification.recipient_user_id == user_id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    return list((await db.execute(stmt)).scalars().all())


async def mark_notification_read(
    db: AsyncSession,
    *,
    notification_id: UUID,
    user_id: UUID,
) -> Notification:
    notification = (
        await db.execute(select(Notification).where(Notification.id == notification_id))
    ).scalar_one_or_none()
    if notification is None:
        raise NotificationError("NOTIFICATION_NOT_FOUND", "Notification not found")
    if notification.recipient_user_id != user_id:
        raise NotificationError("FORBIDDEN", "Cannot mark another user's notification as read")
    notification.is_read = True
    notification.read_at = datetime.now(UTC)
    await db.flush()
    return notification


async def process_outbox_item(
    db: AsyncSession,
    outbox: NotificationOutbox,
    *,
    deliver_fn: Callable[[NotificationOutbox], Awaitable[None]] | None = None,
    max_attempts: int = 3,
) -> OutboxStatus:
    """Dispatch a single outbox item with retry and dead-letter (FAILED) handling."""
    try:
        if deliver_fn is not None:
            await deliver_fn(outbox)
        else:
            await get_event_bus().publish(
                "NOTIFICATION_DISPATCHED",
                {"outbox_id": str(outbox.id), "channel": outbox.channel},
            )
        outbox.status = OutboxStatus.SENT
        outbox.sent_at = datetime.now(UTC)
        outbox.last_error = None
    except (RuntimeError, OSError, ValueError) as exc:
        outbox.retry_count = (outbox.retry_count or 0) + 1
        outbox.last_error = str(exc)
        if outbox.retry_count >= max_attempts:
            outbox.status = OutboxStatus.FAILED
        else:
            outbox.status = OutboxStatus.QUEUED
    await db.flush()
    return outbox.status
