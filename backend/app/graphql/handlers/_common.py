"""Helpers shared by handler modules."""
from __future__ import annotations

import uuid

from sqlalchemy import select

from app.core.context import RequestContext
from app.graphql.registry import to_gql


async def one(ctx: RequestContext, table, row_id, *, key: str = "id"):
    """Load one parent row for a nested field. The root operation has already authorised the parent; this runs in a short transaction of its own."""
    if row_id is None:
        return None
    async with ctx.db.transaction() as conn:
        row = (await conn.execute(select(table).where(table.c[key] == uuid.UUID(str(row_id))))).mappings().first()
    return to_gql(row) if row else None


async def many(ctx: RequestContext, query):
    async with ctx.db.transaction() as conn:
        rows = (await conn.execute(query)).mappings().all()
    return [to_gql(r) for r in rows]
