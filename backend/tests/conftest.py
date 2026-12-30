"""Test fixtures. Integration tests run against a real PostgreSQL 16 migrated with the real Alembic revisions (scripts/phase3/run_tests.ps1)."""
from __future__ import annotations

import os
import secrets
import uuid
from dataclasses import dataclass, field

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import insert, select

from app.core import security
from app.core.config import Settings
from app.db import tables as T
from app.db.engine import Database
from app.main import create_app

PASSWORD = "Correct-Horse-Battery-9"


def pytest_collection_modifyitems(config, items):
    if os.environ.get("TEST_DATABASE_URL"):
        return
    skip = pytest.mark.skip(reason="TEST_DATABASE_URL is not set; run scripts/phase3/run_tests.ps1")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def settings(tmp_path_factory) -> Settings:
    return Settings(app_env="test", database_url=os.environ.get("TEST_DATABASE_URL", "postgresql+asyncpg://invalid/none"),
                    jwt_secret=os.environ.get("JWT_SECRET") or secrets.token_urlsafe(48), access_token_ttl_seconds=900, refresh_token_ttl_seconds=3600,
                    storage_dir=str(tmp_path_factory.mktemp("storage")), public_base_url="http://test", otp_delivery="capture")


@pytest_asyncio.fixture(scope="session")
async def db(settings):
    database = Database(settings.database_url, pool_size=10)
    yield database
    await database.dispose()


@pytest_asyncio.fixture(scope="session")
async def app(settings, db):
    application = create_app(settings, db)
    application.state.settings = settings
    application.state.db = db
    return application


@pytest_asyncio.fixture(scope="session")
async def client(app):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        yield c


@dataclass
class World:
    org_id: uuid.UUID
    branch_a: uuid.UUID  # contains warehouses w1 and w2
    branch_b: uuid.UUID  # contains warehouse w3
    w1: uuid.UUID
    w2: uuid.UUID
    w3: uuid.UUID
    gst_id: uuid.UUID
    users: dict[str, dict] = field(default_factory=dict)  # name -> {id, email}


async def make_user(db: Database, role: str, *, name: str, status: str = "ACTIVE", scopes: list[tuple[str, uuid.UUID]] | None = None, password: str = PASSWORD) -> dict:
    email = f"{name}.{uuid.uuid4().hex[:6]}@example.test"
    async with db.transaction() as c:
        role_id = (await c.execute(select(T.roles.c.id).where(T.roles.c.code == role))).scalar_one()
        uid = (await c.execute(insert(T.users).values(role_id=role_id, email=email, display_name=name, status=status, password_hash=security.hash_password(password))
                               .returning(T.users.c.id))).scalar_one()
        for kind, ref in scopes or []:
            await c.execute(insert(T.user_scope_assignments).values(user_id=uid, scope_type=kind, branch_id=ref if kind == "BRANCH" else None,
                                                                     warehouse_id=ref if kind == "WAREHOUSE" else None, is_active=True))
    return {"id": uid, "email": email, "role": role}


@pytest_asyncio.fixture(scope="session")
async def world(db) -> World:
    async with db.transaction() as c:
        org = (await c.execute(insert(T.organizations).values(legal_name="Test Pharma Distribution Pvt Ltd").returning(T.organizations.c.id))).scalar_one()
        ba = (await c.execute(insert(T.branches).values(organization_id=org, code="BR-A", name="Branch A").returning(T.branches.c.id))).scalar_one()
        bb = (await c.execute(insert(T.branches).values(organization_id=org, code="BR-B", name="Branch B").returning(T.branches.c.id))).scalar_one()
        gst = (await c.execute(insert(T.gst_registrations).values(gstin="19ABCDE1234F1Z5", state_code="19", legal_name="Test Pharma").returning(T.gst_registrations.c.id))).scalar_one()
        ws = []
        for code, branch in (("WH-1", ba), ("WH-2", ba), ("WH-3", bb)):
            ws.append((await c.execute(insert(T.warehouses).values(branch_id=branch, gst_registration_id=gst, code=code, name=f"Warehouse {code}", state_code="19")
                                       .returning(T.warehouses.c.id))).scalar_one())
        for w in ws:
            await c.execute(insert(T.warehouse_zones).values(warehouse_id=w, code="AMB", name="Ambient", zone_type="AMBIENT"))
    w = World(org, ba, bb, ws[0], ws[1], ws[2], gst)
    w.users["super"] = await make_user(db, "SUPER_ADMIN", name="super")
    w.users["admin_a"] = await make_user(db, "ADMIN", name="admin_a", scopes=[("BRANCH", ba)])  # reaches w1 and w2
    w.users["admin_b"] = await make_user(db, "ADMIN", name="admin_b", scopes=[("WAREHOUSE", w.w3)])
    w.users["wh1"] = await make_user(db, "WAREHOUSE", name="wh1", scopes=[("WAREHOUSE", w.w1)])
    w.users["wh3"] = await make_user(db, "WAREHOUSE", name="wh3", scopes=[("WAREHOUSE", w.w3)])
    w.users["rider1"] = await make_user(db, "DELIVERY", name="rider1", scopes=[("WAREHOUSE", w.w1)])
    w.users["shop"] = await make_user(db, "SHOPKEEPER", name="shop")
    async with db.transaction() as c:
        shop = (await c.execute(insert(T.shops).values(code="SHOP-1", legal_name="Test Chemist", owner_user_id=w.users["shop"]["id"]).returning(T.shops.c.id))).scalar_one()
        await c.execute(insert(T.shop_members).values(shop_id=shop, user_id=w.users["shop"]["id"], member_role="OWNER", status="ACTIVE"))
    return w


class Api:
    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def call(self, query: str, variables: dict | None = None, token: str | None = None, headers: dict | None = None) -> dict:
        h = {"Content-Type": "application/json", **(headers or {})}
        if token:
            h["Authorization"] = f"Bearer {token}"
        r = await self.client.post("/graphql", json={"query": query, "variables": variables or {}}, headers=h)
        body = r.json()
        body["_headers"] = dict(r.headers)
        return body

    async def login(self, email: str, password: str = PASSWORD) -> dict:
        r = await self.call("mutation($i:String!,$p:String!){loginWithCredentials(identifier:$i,password:$p,deviceLabel:\"pytest\"){accessToken refreshToken accessTokenExpiresAt permissions mustChangePassword user{id displayName version role{code}}}}",
                            {"i": email, "p": password})
        return r

    async def token(self, user: dict) -> str:
        r = await self.login(user["email"])
        return r["data"]["loginWithCredentials"]["accessToken"]


@pytest.fixture(scope="session")
def api(client) -> Api:
    return Api(client)


@pytest.fixture(scope="session")
def otp_box(app):
    """The in-memory OTP delivery the app was built with (capture driver, tests only)."""
    return app.state.otp_delivery


def code_of(result: dict) -> str | None:
    errs = result.get("errors")
    return errs[0]["extensions"]["code"] if errs else None
