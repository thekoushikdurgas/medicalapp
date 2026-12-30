"""Keyset pagination with opaque cursors and a hard page size limit (NFR-SEC-05, error PAGE_SIZE_EXCEEDED)."""
from __future__ import annotations

import base64
import json
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Select, func, select, tuple_
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.errors import DomainError, field_error

MAX_PAGE = 100


def check_page_size(first: int | None) -> int:
    n = 25 if first is None else first
    if n < 1:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("first", "MIN", "first must be at least 1")])
    if n > MAX_PAGE:
        raise DomainError("PAGE_SIZE_EXCEEDED")
    return n


def _enc(values: list[Any]) -> str:
    def j(v):
        if isinstance(v, (uuid.UUID, Decimal)):
            return str(v)
        if isinstance(v, (datetime, date)):
            return v.isoformat()
        return v
    return base64.urlsafe_b64encode(json.dumps([j(v) for v in values]).encode()).decode()


def _dec(cursor: str, cols: list) -> list[Any]:
    try:
        raw = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        out = []
        for v, c in zip(raw, cols, strict=True):
            py = c.type.python_type
            out.append(uuid.UUID(v) if py is uuid.UUID else datetime.fromisoformat(v) if py is datetime else date.fromisoformat(v) if py is date else Decimal(v) if py is Decimal else v)
        return out
    except Exception as exc:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("after", "INVALID", "The cursor is not valid.")]) from exc


async def paginate(conn: AsyncConnection, base: Select, order_cols: list, row_to_record, *, first: int | None, after: str | None, descending: bool = False) -> dict[str, Any]:
    """`order_cols` ascending (all descending with `descending`), unique as a tuple (end with the primary key). Returns the contract connection shape."""
    n = check_page_size(first)
    q = base
    if after:
        here, cursor = tuple_(*order_cols), tuple_(*_dec(after, order_cols))
        q = q.where(here < cursor if descending else here > cursor)
    rows = (await conn.execute(q.order_by(*([c.desc() for c in order_cols] if descending else order_cols)).limit(n + 1))).mappings().all()
    has_next = len(rows) > n
    rows = rows[:n]
    total = (await conn.execute(select(func.count()).select_from(base.order_by(None).subquery()))).scalar_one()
    end = _enc([rows[-1][c.key] if c.key in rows[-1] else rows[-1][c.name] for c in order_cols]) if rows else None
    return {"nodes": [row_to_record(r) for r in rows], "pageInfo": {"endCursor": end if has_next else None, "hasNextPage": has_next}, "totalCount": total}
