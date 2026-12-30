"""Generated table metadata vs the migrated database, and the HTTP/GraphQL edge (limits, correlation ids, introspection, health)."""
from __future__ import annotations

import json
import uuid
from dataclasses import replace

import httpx
import pytest
from sqlalchemy import text

from app.core.errors import NOT_IMPLEMENTED
from app.db import tables as T
from app.main import create_app
from tests.conftest import code_of

pytestmark = pytest.mark.integration


async def test_generated_table_metadata_matches_the_migrated_database_exactly(db):
    async with db.engine.connect() as c:
        rows = (await c.execute(text("""
            SELECT c.table_name, c.column_name, c.data_type
            FROM information_schema.columns c JOIN information_schema.tables t USING (table_schema, table_name)
            WHERE c.table_schema = 'public' AND t.table_type = 'BASE TABLE' AND c.table_name <> 'alembic_version'"""))).all()
    live: dict[str, dict[str, str]] = {}
    for tname, col, typ in rows:
        live.setdefault(tname, {})[col] = typ
    assert set(live) == set(T.TABLES) and len(live) == 118
    for name, table in T.TABLES.items():
        assert set(table.c.keys()) == set(live[name]), name
    mismatches = {(n, k) for n, t in T.TABLES.items() for k, col in t.c.items()
                  if (col.type.__class__.__name__.upper() in ("UUID",)) != (live[n][k] == "uuid")}
    assert not mismatches


async def test_unimplemented_operation_answers_not_implemented_after_authorisation(api, world):
    tok = await api.token(world.users["super"])
    r = await api.call("{notificationDelivery(notificationId:\"00000000-0000-0000-0000-000000000001\"){id}}", token=tok)
    assert code_of(r) == NOT_IMPLEMENTED and r["errors"][0]["extensions"]["correlationId"]
    assert code_of(await api.call("{notificationDelivery(notificationId:\"00000000-0000-0000-0000-000000000001\"){id}}", token=await api.token(world.users["shop"]))) == "FORBIDDEN"


async def test_correlation_id_is_echoed_when_valid_and_generated_when_not(api, world):
    cid = str(uuid.uuid4())
    r = await api.call("{permissionCatalogue{role}}", token=await api.token(world.users["wh1"]), headers={"X-Correlation-Id": cid})
    assert r["_headers"]["x-correlation-id"] == cid
    r2 = await api.call("{permissionCatalogue{role}}", headers={"X-Correlation-Id": "not-a-uuid"})
    assert uuid.UUID(r2["_headers"]["x-correlation-id"]) and r2["errors"][0]["extensions"]["correlationId"] == r2["_headers"]["x-correlation-id"]
    assert r2["_headers"]["cache-control"] == "no-store"


async def test_audit_trail_carries_the_correlation_id_of_the_request(api, db, world):
    cid = str(uuid.uuid4())
    tok = await api.token(world.users["super"])
    await api.call("mutation($i:CreateUserInput!,$k:String!){createUser(input:$i,idempotencyKey:$k){id}}",
                   {"i": {"displayName": "Corr", "email": f"corr.{uuid.uuid4().hex[:6]}@example.test", "roleCode": "ADMIN"}, "k": "k-" + uuid.uuid4().hex},
                   token=tok, headers={"X-Correlation-Id": cid})
    async with db.transaction() as c:
        n = (await c.execute(text("SELECT count(*) FROM audit_logs WHERE correlation_id = :c"), {"c": uuid.UUID(cid)})).scalar_one()
        m = (await c.execute(text("SELECT count(*) FROM outbox_events WHERE correlation_id = :c"), {"c": uuid.UUID(cid)})).scalar_one()
    assert n == 1 and m == 1


async def test_query_depth_limit_malformed_bodies_and_oversize_requests(api, client, world):
    nest = "{ activeSessions " + "{ rotatedFrom " * 14 + "{ id }" + " }" * 14 + " }"
    r = await api.call(nest)
    assert code_of(r) == "QUERY_TOO_COMPLEX" and r.get("data") is None
    ok = "{ activeSessions " + "{ rotatedFrom " * 5 + "{ id }" + " }" * 5 + " }"
    assert code_of(await api.call(ok)) == "UNAUTHENTICATED"  # within the limit it reaches the gate
    assert (await client.post("/graphql", content=b"not json", headers={"Content-Type": "application/json"})).status_code == 400
    assert (await client.post("/graphql", json={"query": 5})).status_code == 400
    big = await client.post("/graphql", content=json.dumps({"query": "{ __typename }" + " " * 400_000}).encode(), headers={"Content-Type": "application/json"})
    assert big.status_code == 413


async def test_decimal_and_datetime_inputs_are_validated_at_the_edge(api, world):
    r = await api.call("{purchaseReport(dateFrom:\"2026-13-45\",dateTo:\"2026-12-31\"){generatedAt}}", token=await api.token(world.users["super"]))
    assert r.get("data") is None and r["errors"]


async def test_introspection_is_enabled_locally_and_disabled_in_production(settings, db, world):
    local = create_app(settings, db)
    local.state.settings, local.state.db = settings, db
    prod_settings = replace(settings, app_env="production")
    prod = create_app(prod_settings, db)
    prod.state.settings, prod.state.db = prod_settings, db
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=local), base_url="http://t") as c:
        assert (await c.post("/graphql", json={"query": "{__schema{queryType{name}}}"})).json()["data"]["__schema"]["queryType"]["name"] == "Query"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=prod), base_url="http://t") as c:
        r = (await c.post("/graphql", json={"query": "{__schema{queryType{name}}}"})).json()
        assert r["errors"][0]["extensions"]["code"] == "NOT_AVAILABLE_IN_ENVIRONMENT"


async def test_health_ready_and_error_leakage(client, app):
    assert (await client.get("/health")).json() == {"status": "ok"}
    ready = await client.get("/ready")
    assert ready.status_code == 200 and ready.json()["checks"]["database"]["ok"] is True
    bad = create_app(app.state.settings, None)
    bad.state.settings = app.state.settings
    class Broken:
        class engine:  # noqa: N801
            @staticmethod
            def connect():
                raise RuntimeError("secret connection string postgresql://user:pw@host/db")
    bad.state.db = Broken()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=bad), base_url="http://t") as c:
        r = await c.get("/ready")
    assert r.status_code == 503 and "secret" not in r.text and "postgresql" not in r.text


async def test_unexpected_exception_returns_internal_error_without_leaking(api, world, monkeypatch):
    from app.graphql import handlers  # noqa: F401
    from app.graphql.registry import HANDLERS

    async def boom(ctx):
        raise RuntimeError("SELECT * FROM secrets -- internal detail")
    monkeypatch.setitem(HANDLERS, "scopePolicy", boom)
    r = await api.call("{scopePolicy{branchIds}}", token=await api.token(world.users["wh1"]))
    assert code_of(r) == "INTERNAL_ERROR" and "secrets" not in json.dumps(r) and r["errors"][0]["extensions"]["retryable"] is True
