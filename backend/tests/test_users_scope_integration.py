"""Staff administration, warehouse scope isolation, idempotency, audit and outbox behaviour (FR-IAM-05, 06, 07; FR-GOV-01; ADR-0106, ADR-0113)."""
from __future__ import annotations

import asyncio
import uuid

import pytest
from sqlalchemy import func, select

from app.db import tables as T
from tests.conftest import PASSWORD, code_of, make_user

pytestmark = pytest.mark.integration

CREATE = """mutation($i:CreateUserInput!,$k:String!){createUser(input:$i,idempotencyKey:$k){id displayName status email role{code} mustChangePassword version}}"""
USERS = "query($f:ListFilter,$n:Int,$a:String){users(filter:$f,first:$n,after:$a){nodes{id displayName role{code}} totalCount pageInfo{hasNextPage endCursor}}}"
WH = "{warehouses{nodes{id code zones{code}} totalCount}}"
UPDATE = "mutation($id:ID!,$i:UpdateUserInput!){updateUser(id:$id,input:$i){id displayName version}}"
DEACT = "mutation($id:ID!,$r:String!){deactivateUser(id:$id,reason:$r){id status}}"
ASSIGN = "mutation($u:ID!,$s:[ScopeAssignmentInput!]!){assignUserScope(userId:$u,scopes:$s){scopeType warehouseId branchId isActive}}"


async def _version(db, user_id) -> int:
    async with db.transaction() as c:
        return (await c.execute(select(T.users.c.version).where(T.users.c.id == user_id))).scalar_one()


def key() -> str:
    return "k-" + uuid.uuid4().hex


def wh_input(world, name, role="WAREHOUSE", w=None, **extra):
    return {"displayName": name, "email": f"{name}.{uuid.uuid4().hex[:6]}@example.test", "roleCode": role,
            "scopes": [{"scopeType": "WAREHOUSE", "warehouseId": str(w or world.w1)}], **extra}


# ------------------------------------------------------------------------------------------------------------ create
async def test_super_admin_creates_invited_user_with_audit_outbox_and_no_secrets(api, db, world):
    tok = await api.token(world.users["super"])
    inp = wh_input(world, "Created One", phone="98 765-43210")
    r = await api.call(CREATE, {"i": inp, "k": key()}, token=tok)
    u = r["data"]["createUser"]
    assert u["status"] == "INVITED" and u["role"]["code"] == "WAREHOUSE" and u["mustChangePassword"] is True and u["version"] == 1
    uid = uuid.UUID(u["id"])
    async with db.transaction() as c:
        audit = (await c.execute(select(T.audit_logs).where(T.audit_logs.c.entity_id == uid, T.audit_logs.c.action == "user.create"))).mappings().one()
        outbox = (await c.execute(select(T.outbox_events).where(T.outbox_events.c.aggregate_id == uid))).mappings().one()
        hash_ = (await c.execute(select(T.users.c.password_hash).where(T.users.c.id == uid))).scalar_one()
    assert audit["actor_user_id"] == world.users["super"]["id"] and audit["actor_role"] == "SUPER_ADMIN" and audit["outcome"] == "SUCCESS"
    assert audit["warehouse_id"] == world.w1 and audit["after_data"]["email"].startswith(inp["email"][0].lower() + "***@") and audit["after_data"]["phone"].endswith("3210")
    assert outbox["event_type"] == "UserCreated" and outbox["status"] == "PENDING" and outbox["payload"]["data"]["userId"] == str(uid)
    assert hash_ is None  # no credential until the invitation flow (OQ-03) sets one
    assert code_of(await api.login(inp["email"])) == "INVALID_CREDENTIALS"


async def test_create_user_idempotent_replay_returns_same_user_and_writes_nothing_again(api, db, world):
    tok, k = await api.token(world.users["super"]), key()
    inp = wh_input(world, "Replay User")
    first = await api.call(CREATE, {"i": inp, "k": k}, token=tok)
    second = await api.call(CREATE, {"i": inp, "k": k}, token=tok)
    assert first["data"] == second["data"] and second["extensions"] == {"idempotentReplay": True} and "extensions" not in first
    uid = uuid.UUID(first["data"]["createUser"]["id"])
    async with db.transaction() as c:
        assert (await c.execute(select(func.count()).select_from(T.users).where(T.users.c.id == uid))).scalar_one() == 1
        assert (await c.execute(select(func.count()).select_from(T.audit_logs).where(T.audit_logs.c.entity_id == uid))).scalar_one() == 1
        assert (await c.execute(select(func.count()).select_from(T.outbox_events).where(T.outbox_events.c.aggregate_id == uid))).scalar_one() == 1
        row = (await c.execute(select(T.idempotency_keys).where(T.idempotency_keys.c.idempotency_key == k))).mappings().one()
    assert row["status"] == "COMPLETED" and row["operation"] == "createUser" and row["actor_user_id"] == world.users["super"]["id"]
    assert (row["expires_at"] - row["created_at"]).total_seconds() >= 24 * 3600 - 5  # retention of at least 24 hours


async def test_same_key_with_different_input_is_refused_and_does_nothing(api, db, world):
    tok, k = await api.token(world.users["super"]), key()
    await api.call(CREATE, {"i": wh_input(world, "Key A"), "k": k}, token=tok)
    other = wh_input(world, "Key B")
    assert code_of(await api.call(CREATE, {"i": other, "k": k}, token=tok)) == "IDEMPOTENCY_KEY_REUSED"
    async with db.transaction() as c:
        assert (await c.execute(select(func.count()).select_from(T.users).where(T.users.c.email == other["email"].lower()))).scalar_one() == 0


async def test_keys_are_scoped_per_actor(api, db, world):
    k = key()
    inp = lambda n: wh_input(world, n)  # noqa: E731
    a = await api.call(CREATE, {"i": inp("Actor A"), "k": k}, token=await api.token(world.users["super"]))
    b = await api.call(CREATE, {"i": inp("Actor B"), "k": k}, token=await api.token(world.users["admin_a"]))
    assert a["data"]["createUser"]["id"] != b["data"]["createUser"]["id"]


async def test_concurrent_requests_with_the_same_key_create_exactly_one_user(api, db, world):
    tok, k = await api.token(world.users["super"]), key()
    inp = wh_input(world, "Parallel User")
    results = await asyncio.gather(*[api.call(CREATE, {"i": inp, "k": k}, token=tok) for _ in range(8)])
    ids = {r["data"]["createUser"]["id"] for r in results if not r.get("errors")}
    assert len(ids) == 1
    assert {code_of(r) for r in results if r.get("errors")} <= {"IDEMPOTENCY_IN_PROGRESS"}
    async with db.transaction() as c:
        assert (await c.execute(select(func.count()).select_from(T.users).where(T.users.c.email == inp["email"].lower()))).scalar_one() == 1


async def test_failed_business_transaction_marks_key_failed_and_allows_retry(api, db, world):
    tok, k = await api.token(world.users["super"]), key()
    bad = wh_input(world, "Retry Me", w=uuid.uuid4())  # unknown warehouse
    assert code_of(await api.call(CREATE, {"i": bad, "k": k}, token=tok)) == "VALIDATION_FAILED"
    async with db.transaction() as c:
        row = (await c.execute(select(T.idempotency_keys.c.status, T.idempotency_keys.c.response).where(T.idempotency_keys.c.idempotency_key == k))).mappings().one()
    assert row["status"] == "FAILED" and row["response"] == {"error": "VALIDATION_FAILED"}
    assert code_of(await api.call(CREATE, {"i": bad, "k": k}, token=tok)) == "VALIDATION_FAILED"  # re-claimed and executed again, same outcome
    async with db.transaction() as c:  # nothing leaked from the failed attempts
        assert (await c.execute(select(func.count()).select_from(T.users).where(T.users.c.email == bad["email"].lower()))).scalar_one() == 0


async def test_malformed_idempotency_key_is_rejected_before_any_work(api, world):
    tok = await api.token(world.users["super"])
    assert code_of(await api.call(CREATE, {"i": wh_input(world, "No Key"), "k": "short"}, token=tok)) == "VALIDATION_FAILED"
    r = await api.call("mutation($i:CreateUserInput!){createUser(input:$i){id}}", {"i": wh_input(world, "No Key")}, token=tok)
    assert "errors" in r  # idempotencyKey: String! is mandatory in the contract


async def test_duplicate_email_and_phone_are_reported_as_duplicate_with_field(api, world):
    tok = await api.token(world.users["super"])
    inp = wh_input(world, "Dup One", phone="9000000001")
    assert api and (await api.call(CREATE, {"i": inp, "k": key()}, token=tok))["data"]
    again = await api.call(CREATE, {"i": {**wh_input(world, "Dup Two"), "email": inp["email"].upper()}, "k": key()}, token=tok)
    assert code_of(again) == "DUPLICATE" and again["errors"][0]["extensions"]["fields"][0]["path"] == "email"
    ph = await api.call(CREATE, {"i": {**wh_input(world, "Dup Three"), "phone": "90000 00001"}, "k": key()}, token=tok)
    assert code_of(ph) == "DUPLICATE" and ph["errors"][0]["extensions"]["fields"][0]["path"] == "phone"


@pytest.mark.parametrize("mutate,expected", [
    (lambda i: {**i, "roleCode": "SHOPKEEPER"}, "VALIDATION_FAILED"),
    (lambda i: {**i, "email": None, "phone": None}, "VALIDATION_FAILED"),
    (lambda i: {**i, "scopes": []}, "VALIDATION_FAILED"),
    (lambda i: {**i, "displayName": "   "}, "VALIDATION_FAILED"),
    (lambda i: {**i, "scopes": i["scopes"] * 2}, "VALIDATION_FAILED"),
    (lambda i: {**i, "scopes": [{"scopeType": "WAREHOUSE", "warehouseId": i["scopes"][0]["warehouseId"], "branchId": str(uuid.uuid4())}]}, "VALIDATION_FAILED"),
])
async def test_create_user_validation(api, world, mutate, expected):
    tok = await api.token(world.users["super"])
    assert code_of(await api.call(CREATE, {"i": mutate(wh_input(world, "Val")), "k": key()}, token=tok)) == expected


async def test_admin_can_only_create_warehouse_and_delivery_inside_own_scope(api, db, world):
    tok = await api.token(world.users["admin_a"])  # branch A: w1 and w2
    ok = await api.call(CREATE, {"i": wh_input(world, "By Admin", role="DELIVERY", w=world.w2), "k": key()}, token=tok)
    assert ok["data"]["createUser"]["role"]["code"] == "DELIVERY"
    assert code_of(await api.call(CREATE, {"i": wh_input(world, "Peer", role="ADMIN"), "k": key()}, token=tok)) == "SEPARATION_OF_DUTIES"
    assert code_of(await api.call(CREATE, {"i": wh_input(world, "Boss", role="SUPER_ADMIN"), "k": key()}, token=tok)) == "SEPARATION_OF_DUTIES"
    out = await api.call(CREATE, {"i": wh_input(world, "Outside", w=world.w3), "k": key()}, token=tok)
    assert code_of(out) == "SCOPE_VIOLATION"
    by = {"scopes": [{"scopeType": "BRANCH", "branchId": str(world.branch_b)}]}
    assert code_of(await api.call(CREATE, {"i": {**wh_input(world, "OutsideBranch"), **by}, "k": key()}, token=tok)) == "SCOPE_VIOLATION"
    async with db.transaction() as c:  # the rejected write left a DENIED audit row and no user
        denied = (await c.execute(select(func.count()).select_from(T.audit_logs).where(T.audit_logs.c.action == "denied.createUser", T.audit_logs.c.outcome == "DENIED",
                                                                                         T.audit_logs.c.actor_user_id == world.users["admin_a"]["id"]))).scalar_one()
        assert (await c.execute(select(func.count()).select_from(T.users).where(T.users.c.display_name == "Outside"))).scalar_one() == 0
    assert denied >= 2


# ---------------------------------------------------------------------------------------------------- scope isolation
async def test_warehouse_user_sees_only_own_warehouse_and_cannot_list_users(api, world):
    tok = await api.token(world.users["wh1"])
    r = await api.call(WH, token=tok)
    codes = {n["code"] for n in r["data"]["warehouses"]["nodes"]}
    assert codes == {"WH-1"} and r["data"]["warehouses"]["totalCount"] == 1
    assert r["data"]["warehouses"]["nodes"][0]["zones"] == [{"code": "AMB"}]
    assert code_of(await api.call(USERS, {"n": 5}, token=tok)) == "FORBIDDEN"


async def test_admin_scope_branch_vs_warehouse_visibility(api, world):
    a = {n["code"] for n in (await api.call(WH, token=await api.token(world.users["admin_a"])))["data"]["warehouses"]["nodes"]}
    b = {n["code"] for n in (await api.call(WH, token=await api.token(world.users["admin_b"])))["data"]["warehouses"]["nodes"]}
    s = {n["code"] for n in (await api.call(WH, token=await api.token(world.users["super"])))["data"]["warehouses"]["nodes"]}
    assert a == {"WH-1", "WH-2"} and b == {"WH-3"} and {"WH-1", "WH-2", "WH-3"} <= s


async def test_admin_user_list_is_limited_to_overlapping_scope(api, db, world):
    wh3_user = await make_user(db, "WAREHOUSE", name="onlyw3", scopes=[("WAREHOUSE", world.w3)])
    both = await make_user(db, "WAREHOUSE", name="w1andw3", scopes=[("WAREHOUSE", world.w1), ("WAREHOUSE", world.w3)])
    a = {n["id"] for n in (await api.call(USERS, {"n": 100}, token=await api.token(world.users["admin_a"])))["data"]["users"]["nodes"]}
    b = {n["id"] for n in (await api.call(USERS, {"n": 100}, token=await api.token(world.users["admin_b"])))["data"]["users"]["nodes"]}
    assert str(world.users["wh1"]["id"]) in a and str(both["id"]) in a and str(wh3_user["id"]) not in a and str(world.users["wh3"]["id"]) not in a
    assert str(wh3_user["id"]) in b and str(both["id"]) in b and str(world.users["wh1"]["id"]) not in b
    assert str(world.users["shop"]["id"]) not in a | b  # shop users are never in the staff list


async def test_user_filter_by_out_of_scope_warehouse_is_not_found(api, world):
    tok = await api.token(world.users["admin_b"])
    assert code_of(await api.call(USERS, {"f": {"warehouseId": str(world.w1)}}, token=tok)) == "NOT_FOUND"


async def test_user_list_filters_search_pagination_and_page_limit(api, db, world):
    tok = await api.token(world.users["super"])
    for n in range(5):
        await make_user(db, "DELIVERY", name=f"pager{n}", scopes=[("WAREHOUSE", world.w2)])
    seen, after = [], None
    for _ in range(10):
        page = (await api.call(USERS, {"f": {"search": "pager"}, "n": 2, "a": after}, token=tok))["data"]["users"]
        seen += [n["displayName"] for n in page["nodes"]]
        after = page["pageInfo"]["endCursor"]
        if not page["pageInfo"]["hasNextPage"]:
            break
    assert seen == sorted(seen) == [f"pager{n}" for n in range(5)] and page["totalCount"] == 5
    assert code_of(await api.call(USERS, {"n": 101}, token=tok)) == "PAGE_SIZE_EXCEEDED"
    assert code_of(await api.call(USERS, {"n": 0}, token=tok)) == "VALIDATION_FAILED"
    assert code_of(await api.call(USERS, {"n": 5, "a": "garbage!"}, token=tok)) == "VALIDATION_FAILED"
    st = (await api.call(USERS, {"f": {"statuses": ["INVITED"], "search": "pager"}}, token=tok))["data"]["users"]["totalCount"]
    assert st == 0


# ----------------------------------------------------------------------------------------------------- update / deactivate
async def test_update_user_uses_optimistic_concurrency(api, db, world):
    tok = await api.token(world.users["super"])
    u = await make_user(db, "WAREHOUSE", name="versioned", scopes=[("WAREHOUSE", world.w1)])
    v0 = await _version(db, u["id"])
    r1 = await api.call(UPDATE, {"id": str(u["id"]), "i": {"expectedVersion": v0, "displayName": "Versioned Two"}}, token=tok)
    assert r1["data"]["updateUser"]["version"] == v0 + 1 and r1["data"]["updateUser"]["displayName"] == "Versioned Two"
    assert code_of(await api.call(UPDATE, {"id": str(u["id"]), "i": {"expectedVersion": v0, "displayName": "Stale"}}, token=tok)) == "VERSION_CONFLICT"
    async with db.transaction() as c:
        assert (await c.execute(select(T.users.c.display_name).where(T.users.c.id == u["id"]))).scalar_one() == "Versioned Two"
        a = (await c.execute(select(T.audit_logs).where(T.audit_logs.c.action == "user.update", T.audit_logs.c.entity_id == u["id"]))).mappings().one()
    assert a["before_data"]["displayName"] == "versioned" and a["after_data"]["displayName"] == "Versioned Two"


async def test_admin_cannot_update_or_deactivate_users_outside_scope_or_peers_and_nobody_acts_on_self(api, db, world):
    adm = await api.token(world.users["admin_a"])
    sup = await api.token(world.users["super"])
    outside = world.users["wh3"]  # warehouse 3 only
    assert code_of(await api.call(UPDATE, {"id": str(outside["id"]), "i": {"expectedVersion": 1, "displayName": "Hacked"}}, token=adm)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DEACT, {"id": str(outside["id"]), "r": "because"}, token=adm)) == "SCOPE_VIOLATION"
    assert code_of(await api.call(DEACT, {"id": str(world.users["admin_b"]["id"]), "r": "peer"}, token=adm)) == "FORBIDDEN"
    assert code_of(await api.call(DEACT, {"id": str(world.users["super"]["id"]), "r": "coup"}, token=adm)) == "FORBIDDEN"
    assert code_of(await api.call(DEACT, {"id": str(world.users["super"]["id"]), "r": "self"}, token=sup)) == "SELF_ACTION_FORBIDDEN"
    assert code_of(await api.call(UPDATE, {"id": str(world.users["admin_a"]["id"]), "i": {"expectedVersion": 1, "roleCode": "SUPER_ADMIN"}}, token=adm)) == "SELF_ACTION_FORBIDDEN"
    assert code_of(await api.call(DEACT, {"id": str(uuid.uuid4()), "r": "ghost"}, token=sup)) == "NOT_FOUND"
    async with db.transaction() as c:
        assert (await c.execute(select(T.users.c.display_name).where(T.users.c.id == outside["id"]))).scalar_one() == "wh3"


async def test_only_super_admin_changes_roles_and_role_change_revokes_sessions(api, db, world):
    u = await make_user(db, "WAREHOUSE", name="promote", scopes=[("WAREHOUSE", world.w1)])
    utok = await api.token(u)
    adm = await api.token(world.users["admin_a"])
    assert code_of(await api.call(UPDATE, {"id": str(u["id"]), "i": {"expectedVersion": await _version(db, u["id"]), "roleCode": "ADMIN"}}, token=adm)) == "FORBIDDEN"
    v = await _version(db, u["id"])
    assert (await api.call(UPDATE, {"id": str(u["id"]), "i": {"expectedVersion": v, "roleCode": "DELIVERY"}}, token=await api.token(world.users["super"])))["data"]
    assert code_of(await api.call("{activeSessions{id}}", token=utok)) == "SESSION_REVOKED"
    async with db.transaction() as c:
        assert "ROLE_CHANGE" in (await c.execute(select(T.security_events.c.event_type).where(T.security_events.c.user_id == u["id"]))).scalars().all()


async def test_deactivate_revokes_sessions_blocks_login_and_emits_event_once(api, db, world):
    u = await make_user(db, "DELIVERY", name="leaver", scopes=[("WAREHOUSE", world.w1)])
    utok = await api.token(u)
    adm = await api.token(world.users["admin_a"])
    assert code_of(await api.call(DEACT, {"id": str(u["id"]), "r": "  "}, token=adm)) == "VALIDATION_FAILED"
    assert (await api.call(DEACT, {"id": str(u["id"]), "r": "left the company"}, token=adm))["data"]["deactivateUser"]["status"] == "DEACTIVATED"
    assert (await api.call(DEACT, {"id": str(u["id"]), "r": "left the company"}, token=adm))["data"]["deactivateUser"]["status"] == "DEACTIVATED"  # natural idempotency
    assert code_of(await api.call("{activeSessions{id}}", token=utok)) == "SESSION_REVOKED"
    assert code_of(await api.login(u["email"])) == "ACCOUNT_SUSPENDED"
    async with db.transaction() as c:
        n = (await c.execute(select(func.count()).select_from(T.outbox_events).where(T.outbox_events.c.aggregate_id == u["id"], T.outbox_events.c.event_type == "UserDeactivated"))).scalar_one()
        a = (await c.execute(select(T.audit_logs.c.reason).where(T.audit_logs.c.action == "user.deactivate", T.audit_logs.c.entity_id == u["id"]))).scalars().all()
    assert n == 1 and a == ["left the company"]


# -------------------------------------------------------------------------------------------------------- assign scope
async def test_assign_scope_replaces_only_manageable_part_and_is_effective_immediately(api, db, world):
    u = await make_user(db, "WAREHOUSE", name="mover", scopes=[("WAREHOUSE", world.w1), ("WAREHOUSE", world.w3)])
    utok = await api.token(u)
    assert {n["code"] for n in (await api.call(WH, token=utok))["data"]["warehouses"]["nodes"]} == {"WH-1", "WH-3"}
    adm = await api.token(world.users["admin_a"])  # may manage w1/w2 only
    r = await api.call(ASSIGN, {"u": str(u["id"]), "s": [{"scopeType": "WAREHOUSE", "warehouseId": str(world.w2)}]}, token=adm)
    assert {(s["warehouseId"]) for s in r["data"]["assignUserScope"]} == {str(world.w2), str(world.w3)}  # w1 swapped for w2, w3 untouched
    assert {n["code"] for n in (await api.call(WH, token=utok))["data"]["warehouses"]["nodes"]} == {"WH-2", "WH-3"}  # same token, new scope
    assert code_of(await api.call(ASSIGN, {"u": str(u["id"]), "s": [{"scopeType": "WAREHOUSE", "warehouseId": str(world.w3)}]}, token=adm)) == "SCOPE_VIOLATION"
    async with db.transaction() as c:
        ev = (await c.execute(select(T.outbox_events.c.payload).where(T.outbox_events.c.aggregate_id == u["id"], T.outbox_events.c.event_type == "UserScopeChanged"))).scalars().all()
        sec = (await c.execute(select(T.security_events.c.event_type).where(T.security_events.c.user_id == u["id"]))).scalars().all()
    assert len(ev) == 1 and "SCOPE_CHANGE" in sec


async def test_assign_scope_rules(api, db, world):
    sup = await api.token(world.users["super"])
    u = await make_user(db, "WAREHOUSE", name="keepone", scopes=[("WAREHOUSE", world.w1)])
    assert code_of(await api.call(ASSIGN, {"u": str(u["id"]), "s": []}, token=sup)) == "VALIDATION_FAILED"  # warehouse user must keep a scope
    assert code_of(await api.call(ASSIGN, {"u": str(world.users["super"]["id"]), "s": []}, token=sup)) == "SELF_ACTION_FORBIDDEN"
    assert code_of(await api.call(ASSIGN, {"u": str(world.users["shop"]["id"]), "s": []}, token=sup)) == "VALIDATION_FAILED"
    inactive = await api.call(ASSIGN, {"u": str(u["id"]), "s": [{"scopeType": "WAREHOUSE", "warehouseId": str(uuid.uuid4())}]}, token=sup)
    assert code_of(inactive) == "VALIDATION_FAILED"


# ---------------------------------------------------------------------------------------------------- catalogue / profile
async def test_permission_catalogue_reflects_the_callers_role_and_scope(api, world):
    for key_, role in (("wh1", "WAREHOUSE"), ("super", "SUPER_ADMIN"), ("shop", "SHOPKEEPER")):
        r = await api.call("{permissionCatalogue{userId role shopId permissions{permission{code access} scopeRule} scopes{scopeType warehouseId}}}", token=await api.token(world.users[key_]))
        d = r["data"]["permissionCatalogue"]
        assert d["role"] == role and d["userId"] == str(world.users[key_]["id"]) and d["permissions"]
        if role == "WAREHOUSE":
            assert {s["warehouseId"] for s in d["scopes"]} == {str(world.w1)} and {p["scopeRule"] for p in d["permissions"]} <= {"ASSIGNED_SCOPE", "SELF", "ASSIGNED_ONLY", "ALL", "OWN_SHOP", "PUBLIC_SUBSET"}
        if role == "SHOPKEEPER":
            assert d["shopId"] is not None and d["scopes"] == []


async def test_shopkeeper_has_no_staff_permissions_in_catalogue_and_no_warehouse_scope(api, world):
    wh = await api.call("{scopePolicy{warehouses{code} branchIds}}", token=await api.token(world.users["shop"]))
    assert code_of(wh) == "FORBIDDEN"
    sp = (await api.call("{scopePolicy{warehouses{code} branchIds}}", token=await api.token(world.users["wh1"])))["data"]["scopePolicy"]
    assert [w["code"] for w in sp["warehouses"]] == ["WH-1"] and sp["branchIds"] == []


async def test_update_my_profile_versioned_duplicate_and_self_only(api, db, world):
    u = await make_user(db, "WAREHOUSE", name="profile")
    login = await api.login(u["email"])
    tok = login["data"]["loginWithCredentials"]["accessToken"]
    v1 = login["data"]["loginWithCredentials"]["user"]["version"]
    UP = "mutation($i:UpdateMyProfileInput!){updateMyProfile(input:$i){id displayName locale version}}"
    r = await api.call(UP, {"i": {"expectedVersion": v1, "displayName": "New Name", "locale": "bn"}}, token=tok)
    assert r["data"]["updateMyProfile"]["version"] == v1 + 1 and r["data"]["updateMyProfile"]["id"] == str(u["id"]) and r["data"]["updateMyProfile"]["locale"] == "bn"
    assert code_of(await api.call(UP, {"i": {"expectedVersion": v1, "displayName": "Stale"}}, token=tok)) == "VERSION_CONFLICT"
    assert code_of(await api.call(UP, {"i": {"expectedVersion": v1 + 1, "email": world.users["wh1"]["email"]}}, token=tok)) == "DUPLICATE"
    assert code_of(await api.call(UP, {"i": {"expectedVersion": v1 + 1, "email": None, "phone": None}}, token=tok)) == "VALIDATION_FAILED"


async def test_audit_rows_never_contain_password_material(api, db, world):
    tok = await api.token(world.users["super"])
    await api.call(CREATE, {"i": wh_input(world, "Secrets Check"), "k": key()}, token=tok)
    async with db.transaction() as c:
        rows = (await c.execute(select(T.audit_logs.c.before_data, T.audit_logs.c.after_data))).all()
        ev = (await c.execute(select(T.security_events.c.detail))).scalars().all()
    blob = str(rows) + str(ev)
    assert "argon2" not in blob and PASSWORD not in blob
