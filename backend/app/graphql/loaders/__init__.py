from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.dataloader import DataLoader

from app.db.models import Product, User


def create_user_loader(db: AsyncSession) -> DataLoader[UUID, User | None]:
    async def _load(keys: list[UUID]) -> list[User | None]:
        rows = (await db.execute(select(User).where(User.id.in_(keys)))).scalars().all()
        by_id = {u.id: u for u in rows}
        return [by_id.get(k) for k in keys]

    return DataLoader(load_fn=_load)


def create_product_loader(db: AsyncSession) -> DataLoader[UUID, Product | None]:
    async def _load(keys: list[UUID]) -> list[Product | None]:
        rows = (await db.execute(select(Product).where(Product.id.in_(keys)))).scalars().all()
        by_id = {p.id: p for p in rows}
        return [by_id.get(k) for k in keys]

    return DataLoader(load_fn=_load)


__all__ = ["create_product_loader", "create_user_loader"]
