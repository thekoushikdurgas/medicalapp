"""Batch worker for publishing expiry and low-stock warehouse alerts."""

from __future__ import annotations

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import BatchStatus, StockBatch
from app.events.bus import get_event_bus
from app.services.notification_service import enqueue_notification


async def run_expiry_and_low_stock_scan(
    db: AsyncSession,
    *,
    recipient_user_id: UUID,
    expiry_days: int = 30,
    low_stock_threshold: int = 20,
) -> dict[str, int]:
    """Scan active stock batches for near-expiry or low-stock and emit alerts."""
    cutoff = date.today() + timedelta(days=expiry_days)
    batches = list(
        (
            await db.execute(
                select(StockBatch).where(StockBatch.status == BatchStatus.AVAILABLE)
            )
        )
        .scalars()
        .all()
    )
    bus = get_event_bus()
    expiry_alerts = 0
    low_stock_alerts = 0

    for batch in batches:
        available = max(0, batch.quantity_on_hand - batch.quantity_reserved)
        if batch.expiry_date <= cutoff:
            await enqueue_notification(
                db,
                recipient_user_id=recipient_user_id,
                event_type="EXPIRY_WARNING",
                title=f"Batch {batch.batch_number} expiring soon",
                body=f"Batch {batch.batch_number} expires on {batch.expiry_date.isoformat()}",
                idempotency_key=f"expiry:{batch.id}:{date.today().isoformat()}",
            )
            await bus.publish(
                "EXPIRY_WARNING",
                {"batch_id": str(batch.id), "batch_number": batch.batch_number},
                channel="warehouse.alerts",
            )
            expiry_alerts += 1

        if available <= low_stock_threshold:
            await enqueue_notification(
                db,
                recipient_user_id=recipient_user_id,
                event_type="LOW_STOCK",
                title=f"Low stock on batch {batch.batch_number}",
                body=f"Available quantity is {available}",
                idempotency_key=f"low_stock:{batch.id}:{date.today().isoformat()}",
            )
            await bus.publish(
                "LOW_STOCK",
                {"batch_id": str(batch.id), "available": available},
                channel="warehouse.alerts",
            )
            low_stock_alerts += 1

    return {"expiry_alerts": expiry_alerts, "low_stock_alerts": low_stock_alerts}
