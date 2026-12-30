"""Gapless document numbers (number_series). The counter row is locked by the issuing transaction, so a rollback gives the number back."""
from __future__ import annotations

import uuid
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

IST = ZoneInfo("Asia/Kolkata")


def today_ist() -> date:
    return datetime.now(IST).date()


def financial_year(day: date | None = None) -> str:
    """Indian financial year, April to March, as '2026-27' (OQ-15 default)."""
    d = day or today_ist()
    start = d.year if d.month >= 4 else d.year - 1
    return f"{start}-{(start + 1) % 100:02d}"


async def next_number(conn: AsyncConnection, document_type: str, *, prefix: str, warehouse_id: uuid.UUID | None = None, padding: int = 6) -> str:
    """Issue the next number: '<prefix><financial year>/<zero padded counter>'. `prefix` should carry the warehouse code for warehouse series
    so that numbers are unique across warehouses (the document tables hold a global unique constraint)."""
    fy = financial_year()
    n = (await conn.execute(text(
        "INSERT INTO number_series (document_type, warehouse_id, financial_year, prefix, last_value, padding) "
        "VALUES (:t, :w, :fy, :p, 1, :pad) "
        "ON CONFLICT (document_type, coalesce(warehouse_id, '00000000-0000-0000-0000-000000000000'::uuid), financial_year) "
        "DO UPDATE SET last_value = number_series.last_value + 1 RETURNING last_value"
    ), {"t": document_type, "w": warehouse_id, "fy": fy, "p": prefix, "pad": padding})).scalar_one()
    return f"{prefix}{fy}/{n:0{padding}d}"
