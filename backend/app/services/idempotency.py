"""Idempotency keys for REQUIRED mutations, following docs/architecture/api/idempotency-contract.md (ADR-0106)."""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.db.engine import Database
from app.services.audit import jsonable

KEY_RE = re.compile(r"^[A-Za-z0-9._:-]{8,128}$")
STALE_AFTER_SECONDS = 60
RETENTION = timedelta(hours=24)


def request_fingerprint(arguments: dict[str, Any]) -> str:
    """SHA-256 of the canonical JSON of the arguments, excluding the key itself."""
    body = {k: v for k, v in arguments.items() if k != "idempotencyKey"}
    return hashlib.sha256(json.dumps(jsonable(body), sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def validate_key(key: str | None) -> str:
    if not key:
        raise DomainError("IDEMPOTENCY_KEY_REQUIRED")
    if not KEY_RE.match(key):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("idempotencyKey", "FORMAT", "Use 8 to 128 characters from A-Z a-z 0-9 . _ : -")])
    return key


@dataclass
class Claim:
    row_id: uuid.UUID | None  # None means replay
    replay_response: Any = None


async def claim(db: Database, *, actor_user_id: uuid.UUID, operation: str, key: str, fingerprint: str) -> Claim:
    t = T.idempotency_keys
    # Step 1: committed IN_PROGRESS claim in its own transaction.
    async with db.transaction() as conn:
        res = await conn.execute(
            pg_insert(t).values(actor_user_id=actor_user_id, operation=operation, idempotency_key=key, request_hash=fingerprint, status="IN_PROGRESS",
                                expires_at=datetime.now(timezone.utc) + RETENTION)
            .on_conflict_do_nothing(index_elements=["actor_user_id", "operation", "idempotency_key"]).returning(t.c.id)
        )
        new_id = res.scalar_one_or_none()
    if new_id is not None:
        return Claim(row_id=new_id)

    # Step 2: the row existed.
    async with db.transaction() as conn:
        row = (await conn.execute(
            select(t.c.id, t.c.request_hash, t.c.status, t.c.response, (t.c.updated_at < func.now() - timedelta(seconds=STALE_AFTER_SECONDS)).label("stale"))
            .where(and_(t.c.actor_user_id == actor_user_id, t.c.operation == operation, t.c.idempotency_key == key))
        )).mappings().one()
        if row["request_hash"] != fingerprint:
            raise DomainError("IDEMPOTENCY_KEY_REUSED")
        if row["status"] == "COMPLETED":
            return Claim(row_id=None, replay_response=row["response"])
        if row["status"] == "IN_PROGRESS" and not row["stale"]:
            raise DomainError("IDEMPOTENCY_IN_PROGRESS")
        # FAILED, or IN_PROGRESS older than 60 seconds: atomically re-claim. Only one concurrent caller can win the UPDATE.
        won = (await conn.execute(
            update(t).where(and_(t.c.id == row["id"], or_(t.c.status == "FAILED",
                                                          and_(t.c.status == "IN_PROGRESS", t.c.updated_at < func.now() - timedelta(seconds=STALE_AFTER_SECONDS)))))
            .values(status="IN_PROGRESS", response=None).returning(t.c.id)
        )).scalar_one_or_none()
        if won is None:
            raise DomainError("IDEMPOTENCY_IN_PROGRESS")
        return Claim(row_id=won)


async def complete(conn: AsyncConnection, row_id: uuid.UUID, response: Any) -> None:
    """Called inside the business transaction so the effect and the COMPLETED mark commit or roll back together."""
    await conn.execute(update(T.idempotency_keys).where(T.idempotency_keys.c.id == row_id).values(status="COMPLETED", response=jsonable(response)))


async def fail(db: Database, row_id: uuid.UUID, error_code: str) -> None:
    async with db.transaction() as conn:
        await conn.execute(update(T.idempotency_keys).where(T.idempotency_keys.c.id == row_id).values(status="FAILED", response={"error": error_code}))
