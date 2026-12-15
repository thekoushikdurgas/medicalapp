from dataclasses import dataclass
from datetime import date
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import StockBatch

class InsufficientStockError(Exception):
    pass

@dataclass(frozen=True)
class BatchAllocation:
    stock_batch_id: UUID
    batch_number: str
    expiry_date: date
    quantity: int

async def allocate_fefo(db: AsyncSession, product_id: UUID, requested_quantity: int, *, today: date | None = None) -> list[BatchAllocation]:
    """Reserve valid stock in FEFO order. Caller owns transaction/commit."""
    if requested_quantity <= 0:
        raise ValueError("Requested quantity must be positive")
    current_date = today or date.today()
    stmt = (select(StockBatch)
        .where(StockBatch.product_id == product_id,
               StockBatch.expiry_date > current_date,
               StockBatch.quantity_available > 0,
               StockBatch.is_quarantined.is_(False))
        .order_by(StockBatch.expiry_date.asc(), StockBatch.received_at.asc())
        .with_for_update())
    batches = (await db.execute(stmt)).scalars().all()
    available_total = sum(batch.quantity_available for batch in batches)
    if available_total < requested_quantity:
        raise InsufficientStockError(f"Insufficient available stock for product {product_id}; available {available_total}, requested {requested_quantity}")
    remaining = requested_quantity
    allocations: list[BatchAllocation] = []
    for batch in batches:
        if remaining == 0:
            break
        take = min(batch.quantity_available, remaining)
        batch.quantity_available -= take
        allocations.append(BatchAllocation(batch.id, batch.batch_number, batch.expiry_date, take))
        remaining -= take
    if remaining:
        raise InsufficientStockError(f"Insufficient available stock for product {product_id}; short by {remaining}")
    return allocations
