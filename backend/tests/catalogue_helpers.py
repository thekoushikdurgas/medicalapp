"""Direct-to-database builders for catalogue data, so a test of one feature does not depend on another."""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import insert
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.db import tables as T


def uid() -> str:
    return uuid.uuid4().hex[:8].upper()


def iso_now(delta: timedelta = timedelta(0)) -> str:
    return (datetime.now(timezone.utc) + delta).isoformat()


async def make_tax_rate(db, rate: str = "12.00") -> uuid.UUID:
    async with db.transaction() as c:
        return (await c.execute(insert(T.tax_rates).values(code="GST-" + uid(), name=f"GST {rate}%", rate=Decimal(rate), effective_from=date.today() - timedelta(days=30)).returning(T.tax_rates.c.id))).scalar_one()


async def make_manufacturer(db, name: str | None = None) -> uuid.UUID:
    async with db.transaction() as c:
        return (await c.execute(insert(T.manufacturers).values(name=name or f"Maker {uid()}").returning(T.manufacturers.c.id))).scalar_one()


async def make_brand(db, manufacturer_id: uuid.UUID, name: str | None = None) -> uuid.UUID:
    async with db.transaction() as c:
        return (await c.execute(insert(T.brands).values(manufacturer_id=manufacturer_id, name=name or f"Brand {uid()}").returning(T.brands.c.id))).scalar_one()


async def make_category(db, name: str | None = None, parent_id: uuid.UUID | None = None, status: str = "ACTIVE") -> uuid.UUID:
    n = name or f"Category {uid()}"
    async with db.transaction() as c:
        return (await c.execute(insert(T.categories).values(name=n, slug=n.lower().replace(" ", "-"), parent_id=parent_id, status=status).returning(T.categories.c.id))).scalar_one()


async def refs(db) -> dict:
    """A tax rate, manufacturer, brand and category that products can point to."""
    m = await make_manufacturer(db)
    return {"tax": await make_tax_rate(db), "manufacturer": m, "brand": await make_brand(db, m), "category": await make_category(db)}


async def make_product(db, ref: dict, *, status: str = "ACTIVE", mrp: str = "100.00", price: str | None = "80.00", name: str | None = None, created_by: uuid.UUID | None = None) -> dict:
    """A product inserted directly. With `price`, a trade price already in force is added (needs `created_by`, any user id)."""
    sku = "SKU-" + uid()
    async with db.transaction() as c:
        pid = (await c.execute(insert(T.products).values(sku=sku, name=name or f"Medicine {sku}", manufacturer_id=ref["manufacturer"], brand_id=ref["brand"], category_id=ref["category"],
                                                         hsn_code="3004", tax_rate_id=ref["tax"], units_per_pack=10, mrp=Decimal(mrp), status=status).returning(T.products.c.id))).scalar_one()
        if price is not None:
            await c.execute(pg_insert(T.product_prices).values(product_id=pid, trade_price=Decimal(price), effective_from=datetime.now(timezone.utc) - timedelta(days=1), created_by=created_by))
    return {"id": pid, "sku": sku}


def product_input(ref: dict, **over) -> dict:
    base = {"sku": "NEW-" + uid(), "name": "Paracetamol 500 mg", "manufacturerId": str(ref["manufacturer"]), "brandId": str(ref["brand"]), "categoryId": str(ref["category"]),
            "hsnCode": "30049099", "taxRateId": str(ref["tax"]), "packLabel": "strip of 10", "unitsPerPack": 10, "mrp": "100.00"}
    base.update(over)
    return base
