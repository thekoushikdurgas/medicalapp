"""Audit trail, security events and the transactional outbox. All writes use the caller's transaction (ADR-0110, ADR-0113)."""
from __future__ import annotations

import json
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from sqlalchemy import func, insert
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.manifest import OPERATIONS

SECRET_KEYS = {"password_hash", "refresh_token_hash", "code_hash", "destination_hash", "storage_key", "password", "newPassword", "currentPassword",
               "refreshToken", "accessToken", "token"}
MASK_KEYS = {"email", "phone"}


def _mask(key: str, value: Any) -> Any:
    if not isinstance(value, str) or not value:
        return value
    if key == "email" and "@" in value:
        name, _, domain = value.partition("@")
        return f"{name[:1]}***@{domain}"
    if key == "phone":
        return "*" * max(len(value) - 4, 0) + value[-4:]
    return value


def scrub(value: Any) -> Any:
    """Remove secrets and mask personal data before anything is written to an audit row (FR-GOV-01)."""
    if isinstance(value, dict):
        return {k: ("[removed]" if k in SECRET_KEYS else (_mask(k, scrub(v)) if k in MASK_KEYS else scrub(v))) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [scrub(v) for v in value]
    return jsonable(value)


def jsonable(value: Any) -> Any:
    if isinstance(value, (uuid.UUID,)):
        return str(value)
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, date):  # datetime is a date
        return value.isoformat()
    if isinstance(value, (set, frozenset)):
        return sorted(jsonable(v) for v in value)
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


async def write_audit(conn: AsyncConnection, ctx: RequestContext, *, action: str, entity_type: str, entity_id: uuid.UUID | None,
                      before: dict | None = None, after: dict | None = None, reason: str | None = None, outcome: str = "SUCCESS",
                      warehouse_id: uuid.UUID | None = None, shop_id: uuid.UUID | None = None, actor_user_id: uuid.UUID | None = None,
                      actor_role: str | None = None) -> None:
    p = ctx.principal
    await conn.execute(insert(T.audit_logs).values(
        actor_user_id=actor_user_id or (p.user_id if p else None), actor_role=actor_role or (p.role if p else None), action=action,
        entity_type=entity_type, entity_id=entity_id, warehouse_id=warehouse_id, shop_id=shop_id, outcome=outcome,
        before_data=scrub(before) if before is not None else None, after_data=scrub(after) if after is not None else None, reason=reason,
        correlation_id=uuid.UUID(ctx.correlation_id), ip_address=ctx.ip_address, user_agent=ctx.user_agent,
    ))


async def write_security_event(conn: AsyncConnection, ctx: RequestContext, *, event_type: str, user_id: uuid.UUID | None, detail: dict | None = None) -> None:
    await conn.execute(insert(T.security_events).values(
        user_id=user_id, event_type=event_type, ip_address=ctx.ip_address, user_agent=ctx.user_agent,
        detail=scrub({**(detail or {}), "correlationId": ctx.correlation_id}),
    ))


# ----------------------------------------------------------------------------------------------------------------- outbox
@lru_cache(maxsize=1)
def _event_validators() -> tuple[dict, Any]:
    schema = json.loads((Path(__file__).resolve().parents[1] / "contracts" / "events.schema.json").read_text(encoding="utf-8"))
    registry = Registry().with_resource(schema["$id"], Resource.from_contents(schema))
    return schema, registry


def validate_event(envelope: dict) -> None:
    schema, registry = _event_validators()
    name = envelope["eventType"]
    if name not in schema["$defs"]:
        raise ValueError(f"event {name} is not in the approved event contract")
    Draft202012Validator({"$ref": f"{schema['$id']}#/$defs/{name}"}, registry=registry).validate(envelope)


def declared_events() -> set[str]:
    return {e for op in OPERATIONS.values() for e in op["events"]}


async def emit_event(conn: AsyncConnection, ctx: RequestContext, *, aggregate_type: str, aggregate_id: uuid.UUID, event_type: str, data: dict,
                     event_version: int = 1) -> None:
    """Write an event to the outbox in the business transaction. The payload is the contract envelope, validated before insert."""
    p = ctx.principal
    envelope = {
        "eventId": str(uuid.uuid4()), "eventType": event_type, "eventVersion": event_version,
        "occurredAt": datetime.now(timezone.utc).isoformat(), "correlationId": ctx.correlation_id,
        "aggregateType": aggregate_type, "aggregateId": str(aggregate_id),
        "actor": {"type": "USER", "userId": str(p.user_id), "role": p.role} if p else {"type": "SYSTEM"},
        "data": jsonable(data),
    }
    validate_event(envelope)
    await conn.execute(insert(T.outbox_events).values(
        aggregate_type=aggregate_type, aggregate_id=aggregate_id, event_type=event_type, event_version=event_version, payload=envelope,
        correlation_id=uuid.UUID(ctx.correlation_id), created_at=func.clock_timestamp(),  # not now(): events of one transaction must keep the order they were raised in
    ))
