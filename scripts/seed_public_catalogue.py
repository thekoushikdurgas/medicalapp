"""Idempotent seed script for PUB-01 public catalogue reference data and 15 medicines.

Seeds tax_rates, categories, manufacturers, brands, and the 15 PUB-01 ACTIVE products
only when the products table is empty. Safe to re-run repeatedly.
"""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from sqlalchemy import func, insert, select
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.db import tables as T  # noqa: E402

TAX_RATES = [
    {"code": "GST_5", "name": "GST 5%", "rate": Decimal("5.00"), "effective_from": date(2024, 1, 1)},
    {"code": "GST_12", "name": "GST 12%", "rate": Decimal("12.00"), "effective_from": date(2024, 1, 1)},
]

CATEGORIES = [
    {"name": "Antibiotics & Anti-Infectives", "slug": "antibiotics-anti-infectives", "sort_order": 10},
    {"name": "Cardiology", "slug": "cardiology", "sort_order": 20},
    {"name": "Diabetology", "slug": "diabetology", "sort_order": 30},
    {"name": "Gastroenterology", "slug": "gastroenterology", "sort_order": 40},
    {"name": "Respiratory & Allergy", "slug": "respiratory-allergy", "sort_order": 50},
    {"name": "Analgesics & Antipyretics", "slug": "analgesics-antipyretics", "sort_order": 60},
    {"name": "Vitamins & Supplements", "slug": "vitamins-supplements", "sort_order": 70},
    {"name": "Cold-Chain & Biologics", "slug": "cold-chain-biologics", "sort_order": 80},
]

MANUFACTURERS = [
    "GSK Pharmaceuticals",
    "Alkem Laboratories",
    "Sanofi India",
    "Glenmark Pharmaceuticals",
    "Cipla Ltd",
    "USV Pvt Ltd",
    "Micro Labs Ltd",
    "Alembic Pharmaceuticals",
    "Novo Nordisk India",
    "Sun Pharmaceutical",
    "Torrent Pharmaceuticals",
]

BRANDS = [
    ("GSK Pharmaceuticals", "Augmentin"),
    ("Alkem Laboratories", "Pan-D"),
    ("Sanofi India", "Lantus"),
    ("Sanofi India", "Allegra"),
    ("Glenmark Pharmaceuticals", "Telma"),
    ("Cipla Ltd", "Montair"),
    ("Cipla Ltd", "Foracort"),
    ("USV Pvt Ltd", "Glycomet"),
    ("USV Pvt Ltd", "Ecosprin"),
    ("Micro Labs Ltd", "Dolo"),
    ("Alembic Pharmaceuticals", "Azithral"),
    ("Novo Nordisk India", "Mixtard"),
    ("Novo Nordisk India", "Ryzodeg"),
    ("Sun Pharmaceutical", "Rosuvas"),
    ("Torrent Pharmaceuticals", "Shelcal"),
]

PUB01_PRODUCTS = [
    {
        "sku": "PUB01-AUG625",
        "name": "Augmentin 625 Duo",
        "generic_name": "Amoxycillin 500mg + Clavulanic Acid 125mg",
        "manufacturer": "GSK Pharmaceuticals",
        "brand": "Augmentin",
        "category": "antibiotics-anti-infectives",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "10s Strip",
        "units_per_pack": 10,
        "mrp": Decimal("223.40"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-PAND",
        "name": "Pan-D Capsule SR",
        "generic_name": "Pantoprazole 40mg + Domperidone 30mg",
        "manufacturer": "Alkem Laboratories",
        "brand": "Pan-D",
        "category": "gastroenterology",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("199.00"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-GLARGINE",
        "name": "Insulin Glargine 100IU",
        "generic_name": "Recombinant Human Insulin Analogue",
        "manufacturer": "Sanofi India",
        "brand": "Lantus",
        "category": "cold-chain-biologics",
        "hsn_code": "3004",
        "tax_code": "GST_5",
        "pack_label": "3mL Cartridge",
        "units_per_pack": 1,
        "mrp": Decimal("780.00"),
        "drug_schedule": "H",
        "requires_cold_chain": True,
    },
    {
        "sku": "PUB01-TELMA40",
        "name": "Telma 40 Tablet",
        "generic_name": "Telmisartan 40mg",
        "manufacturer": "Glenmark Pharmaceuticals",
        "brand": "Telma",
        "category": "cardiology",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("188.50"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-MONTAIRLC",
        "name": "Montair LC Tablet",
        "generic_name": "Montelukast 10mg + Levocetirizine 5mg",
        "manufacturer": "Cipla Ltd",
        "brand": "Montair",
        "category": "respiratory-allergy",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("312.00"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-GLYCOMETGP2",
        "name": "Glycomet-GP 2 Tablet",
        "generic_name": "Glimepiride 2mg + Metformin 500mg SR",
        "manufacturer": "USV Pvt Ltd",
        "brand": "Glycomet",
        "category": "diabetology",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("214.80"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-DOLO650",
        "name": "Dolo 650 Tablet",
        "generic_name": "Paracetamol IP 650mg",
        "manufacturer": "Micro Labs Ltd",
        "brand": "Dolo",
        "category": "analgesics-antipyretics",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("33.75"),
        "drug_schedule": "NONE",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-AZITHRAL500",
        "name": "Azithral 500 Tablet",
        "generic_name": "Azithromycin IP 500mg",
        "manufacturer": "Alembic Pharmaceuticals",
        "brand": "Azithral",
        "category": "antibiotics-anti-infectives",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "5s Strip",
        "units_per_pack": 5,
        "mrp": Decimal("131.60"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-MIXTARD30",
        "name": "Mixtard 30 FlexPen",
        "generic_name": "Biphasic Isophane Insulin 100IU/mL",
        "manufacturer": "Novo Nordisk India",
        "brand": "Mixtard",
        "category": "cold-chain-biologics",
        "hsn_code": "3004",
        "tax_code": "GST_5",
        "pack_label": "3mL Prefilled Pen",
        "units_per_pack": 1,
        "mrp": Decimal("520.00"),
        "drug_schedule": "H",
        "requires_cold_chain": True,
    },
    {
        "sku": "PUB01-ROSUVAS10",
        "name": "Rosuvas 10 Tablet",
        "generic_name": "Rosuvastatin 10mg",
        "manufacturer": "Sun Pharmaceutical",
        "brand": "Rosuvas",
        "category": "cardiology",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("298.00"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-SHELCAL500",
        "name": "Shelcal 500 Tablet",
        "generic_name": "Elemental Calcium 500mg + Vitamin D3 250IU",
        "manufacturer": "Torrent Pharmaceuticals",
        "brand": "Shelcal",
        "category": "vitamins-supplements",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "15s Strip",
        "units_per_pack": 15,
        "mrp": Decimal("144.00"),
        "drug_schedule": "NONE",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-FORACORT200",
        "name": "Foracort 200 Rotacaps",
        "generic_name": "Formoterol 6mcg + Budesonide 200mcg",
        "manufacturer": "Cipla Ltd",
        "brand": "Foracort",
        "category": "respiratory-allergy",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "30s Bottle",
        "units_per_pack": 30,
        "mrp": Decimal("248.50"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-ECOSPRIN75",
        "name": "Ecosprin 75 Tablet",
        "generic_name": "Aspirin 75mg Gastro-Resistant",
        "manufacturer": "USV Pvt Ltd",
        "brand": "Ecosprin",
        "category": "cardiology",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "14s Strip",
        "units_per_pack": 14,
        "mrp": Decimal("5.45"),
        "drug_schedule": "NONE",
        "requires_cold_chain": False,
    },
    {
        "sku": "PUB01-RYZODEG",
        "name": "Ryzodeg FlexTouch",
        "generic_name": "Insulin Degludec 70% + Insulin Aspart 30%",
        "manufacturer": "Novo Nordisk India",
        "brand": "Ryzodeg",
        "category": "cold-chain-biologics",
        "hsn_code": "3004",
        "tax_code": "GST_5",
        "pack_label": "3mL Pen",
        "units_per_pack": 1,
        "mrp": Decimal("1450.00"),
        "drug_schedule": "H",
        "requires_cold_chain": True,
    },
    {
        "sku": "PUB01-ALLEGRA120",
        "name": "Allegra 120 Tablet",
        "generic_name": "Fexofenadine Hydrochloride 120mg",
        "manufacturer": "Sanofi India",
        "brand": "Allegra",
        "category": "respiratory-allergy",
        "hsn_code": "3004",
        "tax_code": "GST_12",
        "pack_label": "10s Strip",
        "units_per_pack": 10,
        "mrp": Decimal("234.90"),
        "drug_schedule": "H",
        "requires_cold_chain": False,
    },
]


def _database_url() -> str:
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    pw_file = ROOT / ".tools" / "pg_password.txt"
    if not pw_file.exists():
        raise RuntimeError("Set DATABASE_URL or provide .tools/pg_password.txt")
    pw = pw_file.read_text(encoding="utf-8").strip()
    return f"postgresql+asyncpg://postgres:{pw}@127.0.0.1:5432/pf_dry_run"


async def main() -> None:
    engine = create_async_engine(_database_url(), future=True)
    async with engine.begin() as conn:
        existing_count = (await conn.execute(select(func.count()).select_from(T.products))).scalar_one()
        if existing_count > 0:
            print(f"products table already has {existing_count} rows; skipping seed.")
            await engine.dispose()
            return

        tax_ids: dict[str, object] = {}
        for tr in TAX_RATES:
            row = (await conn.execute(select(T.tax_rates.c.id).where(T.tax_rates.c.code == tr["code"]))).first()
            tax_ids[tr["code"]] = row[0] if row else (
                await conn.execute(insert(T.tax_rates).values(**tr).returning(T.tax_rates.c.id))
            ).scalar_one()

        cat_ids: dict[str, object] = {}
        for cat in CATEGORIES:
            row = (await conn.execute(select(T.categories.c.id).where(T.categories.c.slug == cat["slug"]))).first()
            cat_ids[cat["slug"]] = row[0] if row else (
                await conn.execute(insert(T.categories).values(**cat, status="ACTIVE").returning(T.categories.c.id))
            ).scalar_one()

        man_ids: dict[str, object] = {}
        for name in MANUFACTURERS:
            row = (await conn.execute(select(T.manufacturers.c.id).where(func.lower(T.manufacturers.c.name) == name.lower()))).first()
            man_ids[name] = row[0] if row else (
                await conn.execute(insert(T.manufacturers).values(name=name, status="ACTIVE").returning(T.manufacturers.c.id))
            ).scalar_one()

        brand_ids: dict[tuple[str, str], object] = {}
        for m_name, b_name in BRANDS:
            mid = man_ids[m_name]
            row = (await conn.execute(
                select(T.brands.c.id).where(T.brands.c.manufacturer_id == mid, func.lower(T.brands.c.name) == b_name.lower())
            )).first()
            brand_ids[(m_name, b_name)] = row[0] if row else (
                await conn.execute(insert(T.brands).values(manufacturer_id=mid, name=b_name, status="ACTIVE").returning(T.brands.c.id))
            ).scalar_one()

        inserted = 0
        for p in PUB01_PRODUCTS:
            exists = (await conn.execute(select(T.products.c.id).where(T.products.c.sku == p["sku"]))).first()
            if exists:
                continue
            await conn.execute(insert(T.products).values(
                sku=p["sku"],
                name=p["name"],
                generic_name=p["generic_name"],
                manufacturer_id=man_ids[p["manufacturer"]],
                brand_id=brand_ids[(p["manufacturer"], p["brand"])],
                category_id=cat_ids[p["category"]],
                hsn_code=p["hsn_code"],
                tax_rate_id=tax_ids[p["tax_code"]],
                pack_label=p["pack_label"],
                units_per_pack=p["units_per_pack"],
                mrp=p["mrp"],
                min_dispatch_shelf_life_days=90,
                drug_schedule=p["drug_schedule"],
                requires_cold_chain=p["requires_cold_chain"],
                status="ACTIVE",
            ))
            inserted += 1

        print(f"Seeded {len(tax_ids)} tax_rates, {len(cat_ids)} categories, {len(man_ids)} manufacturers, {len(brand_ids)} brands, {inserted} products.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
