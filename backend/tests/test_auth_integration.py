"""Authentication and session lifecycle against a real PostgreSQL (FR-IAM-01, 04, 08; ADR-0112)."""
from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select, update

from app.core import security
from app.db import tables as T
from tests.conftest import PASSWORD, code_of, make_user

pytestmark = pytest.mark.integration

REFRESH = "mutation($t:String!){refreshAccessToken(refreshToken:$t){accessToken refreshToken user{id}}}"
LOGIN_BAD = "mutation($i:String!,$p:String!){loginWithCredentials(identifier:$i,password:$p){accessToken}}"
SESSIONS = "{activeSessions{id status deviceLabel familyId}}"


async def test_login_success_returns_tokens_role_permissions_and_no_secrets(api, world):
    r = await api.login(world.users["wh1"]["email"])
    d = r["data"]["loginWithCredentials"]
    assert d["accessToken"] and d["refreshToken"] and d["user"]["role"]["code"] == "WAREHOUSE"
    assert d["permissions"] and all(isinstance(p, str) for p in d["permissions"]) and d["mustChangePassword"] is False
    blob = str(r["data"]).lower()
    assert "argon2" not in blob and "password_hash" not in blob and "passwordhash" not in blob and PASSWORD.lower() not in blob
    assert d["user"]["version"] >= 2  # the version returned is the post-login one, so a first edit does not conflict
    assert r["_headers"]["x-correlation-id"]


async def test_login_works_with_email_case_and_phone_identifier(api, db):
    u = await make_user(db, "WAREHOUSE", name="phoneuser")
    async with db.transaction() as c:
        await c.execute(update(T.users).where(T.users.c.id == u["id"]).values(phone="+919800000111"))
    assert (await api.login(u["email"].upper()))["data"]["loginWithCredentials"]["accessToken"]
    r = await api.call(LOGIN_BAD, {"i": "+91 98000-00111", "p": PASSWORD})
    assert r["data"]["loginWithCredentials"]["accessToken"]


async def test_wrong_password_and_unknown_user_are_indistinguishable(api, world):
    a = await api.call(LOGIN_BAD, {"i": world.users["wh1"]["email"], "p": "not-the-password-1"})
    b = await api.call(LOGIN_BAD, {"i": "nobody.here@example.test", "p": "not-the-password-1"})
    assert code_of(a) == code_of(b) == "INVALID_CREDENTIALS"
    assert a["errors"][0]["message"] == b["errors"][0]["message"] and a["errors"][0]["extensions"]["category"] == b["errors"][0]["extensions"]["category"]


async def test_failed_attempts_are_recorded_as_security_events_without_the_password(api, db, world):
    u = await make_user(db, "WAREHOUSE", name="evt")
    await api.call(LOGIN_BAD, {"i": u["email"], "p": "bad-password-value"})
    async with db.transaction() as c:
        rows = (await c.execute(select(T.security_events).where(T.security_events.c.user_id == u["id"]))).mappings().all()
    assert [r["event_type"] for r in rows] == ["LOGIN_FAILURE"] and "bad-password-value" not in str(dict(rows[0]))


async def test_lockout_after_five_failures_blocks_even_the_right_password_then_expires(api, db):
    u = await make_user(db, "DELIVERY", name="lockme")
    for _ in range(5):
        assert code_of(await api.call(LOGIN_BAD, {"i": u["email"], "p": "wrong-password-xx"})) == "INVALID_CREDENTIALS"
    locked = await api.login(u["email"])
    assert code_of(locked) == "ACCOUNT_LOCKED" and "lockedUntil" in locked["errors"][0]["extensions"]["details"]
    async with db.transaction() as c:
        row = (await c.execute(select(T.users.c.failed_login_count, T.users.c.locked_until).where(T.users.c.id == u["id"]))).mappings().one()
        events = (await c.execute(select(T.security_events.c.event_type).where(T.security_events.c.user_id == u["id"]))).scalars().all()
    assert row["failed_login_count"] == 5 and row["locked_until"] > datetime.now(timezone.utc) and "LOCKOUT" in events
    async with db.transaction() as c:  # simulate the 15 minutes passing
        await c.execute(update(T.users).where(T.users.c.id == u["id"]).values(locked_until=datetime.now(timezone.utc) - timedelta(seconds=1)))
    assert (await api.login(u["email"]))["data"]["loginWithCredentials"]["accessToken"]
    async with db.transaction() as c:
        assert (await c.execute(select(T.users.c.failed_login_count).where(T.users.c.id == u["id"]))).scalar_one() == 0


async def test_four_failures_then_success_does_not_lock(api, db):
    u = await make_user(db, "DELIVERY", name="almost")
    for _ in range(4):
        await api.call(LOGIN_BAD, {"i": u["email"], "p": "wrong-password-xx"})
    assert (await api.login(u["email"]))["data"]["loginWithCredentials"]["accessToken"]


@pytest.mark.parametrize("status", ["INVITED", "SUSPENDED", "DEACTIVATED"])
async def test_inactive_accounts_cannot_sign_in_but_only_with_correct_password_is_state_revealed(api, db, status):
    u = await make_user(db, "WAREHOUSE", name=f"st{status.lower()}", status=status)
    assert code_of(await api.login(u["email"])) == "ACCOUNT_SUSPENDED"
    assert code_of(await api.call(LOGIN_BAD, {"i": u["email"], "p": "wrong-password-xx"})) == "INVALID_CREDENTIALS"


async def test_refresh_rotates_token_and_old_token_triggers_family_revocation(api, db):
    u = await make_user(db, "WAREHOUSE", name="rot")
    first = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    second = (await api.call(REFRESH, {"t": first["refreshToken"]}))["data"]["refreshAccessToken"]
    assert second["refreshToken"] != first["refreshToken"] and second["accessToken"] != first["accessToken"]
    third = (await api.call(REFRESH, {"t": second["refreshToken"]}))["data"]["refreshAccessToken"]
    # replaying the first (already rotated) token is reuse: refused, and the whole family is revoked
    reuse = await api.call(REFRESH, {"t": first["refreshToken"]})
    assert code_of(reuse) == "TOKEN_REUSED"
    assert code_of(await api.call(REFRESH, {"t": third["refreshToken"]})) == "SESSION_REVOKED"
    assert code_of(await api.call(SESSIONS, token=third["accessToken"])) == "SESSION_REVOKED"  # the access token dies with its session
    async with db.transaction() as c:
        statuses = (await c.execute(select(T.user_sessions.c.status).where(T.user_sessions.c.user_id == u["id"]))).scalars().all()
        ev = (await c.execute(select(T.security_events.c.event_type).where(T.security_events.c.user_id == u["id"]))).scalars().all()
        out = (await c.execute(select(T.outbox_events.c.payload).where(T.outbox_events.c.event_type == "TokenReuseDetected"))).scalars().all()
    assert set(statuses) == {"REVOKED"} and "TOKEN_REUSE" in ev
    assert any(o["data"]["userId"] == str(u["id"]) for o in out)


async def test_refresh_with_garbage_or_expired_session_is_refused(api, db):
    assert code_of(await api.call(REFRESH, {"t": "x" * 64})) == "UNAUTHENTICATED"
    u = await make_user(db, "WAREHOUSE", name="expsess")
    first = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    async with db.transaction() as c:  # CHECK expires_at > issued_at, so move both
        await c.execute(update(T.user_sessions).where(T.user_sessions.c.user_id == u["id"]).values(
            issued_at=datetime.now(timezone.utc) - timedelta(days=40), expires_at=datetime.now(timezone.utc) - timedelta(days=10)))
    assert code_of(await api.call(REFRESH, {"t": first["refreshToken"]})) == "SESSION_REVOKED"


async def test_concurrent_refresh_of_same_token_yields_one_winner(api, db):
    u = await make_user(db, "WAREHOUSE", name="race")
    first = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    results = await asyncio.gather(*[api.call(REFRESH, {"t": first["refreshToken"]}) for _ in range(5)])
    winners = [r for r in results if not r.get("errors")]
    assert len(winners) == 1  # the row lock serialises rotation; the rest see a rotated token
    assert {code_of(r) for r in results if r.get("errors")} <= {"TOKEN_REUSED", "SESSION_REVOKED"}


async def test_revoking_a_session_kills_its_access_token_immediately(api, db):
    u = await make_user(db, "WAREHOUSE", name="revoke")
    a = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    b = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    sessions = (await api.call(SESSIONS, token=a["accessToken"]))["data"]["activeSessions"]
    assert len(sessions) == 2
    mine = await _session_id(db, a["accessToken"])
    other = next(s for s in sessions if s["id"] != mine)
    assert (await api.call("mutation($s:ID!){revokeSession(sessionId:$s)}", {"s": other["id"]}, token=a["accessToken"]))["data"]["revokeSession"] is True
    assert code_of(await api.call(SESSIONS, token=b["accessToken"])) == "SESSION_REVOKED"
    assert len((await api.call(SESSIONS, token=a["accessToken"]))["data"]["activeSessions"]) == 1
    async with db.transaction() as c:
        assert (await c.execute(select(func.count()).select_from(T.audit_logs).where(T.audit_logs.c.action == "session.revoke", T.audit_logs.c.actor_user_id == u["id"]))).scalar_one() == 1


async def _session_id(db, token: str) -> str:
    import jwt
    return jwt.decode(token, options={"verify_signature": False})["sid"]


async def test_cannot_revoke_or_see_another_users_session(api, db, world):
    victim = await make_user(db, "WAREHOUSE", name="victim")
    attacker_tok = await api.token(world.users["wh1"])
    v = (await api.login(victim["email"]))["data"]["loginWithCredentials"]
    vsid = await _session_id(db, v["accessToken"])
    assert code_of(await api.call("mutation($s:ID!){revokeSession(sessionId:$s)}", {"s": vsid}, token=attacker_tok)) == "NOT_FOUND"
    assert vsid not in {s["id"] for s in (await api.call(SESSIONS, token=attacker_tok))["data"]["activeSessions"]}
    assert (await api.call(SESSIONS, token=v["accessToken"]))["data"]["activeSessions"]  # victim still signed in


async def test_session_listing_never_exposes_token_hashes(api, world):
    tok = await api.token(world.users["wh1"])
    r = await api.call("{activeSessions{id refreshTokenHash}}", token=tok)
    assert "errors" in r and "refreshTokenHash" in r["errors"][0]["message"]  # field does not exist in the contract


async def test_change_password_requires_current_enforces_policy_and_revokes_other_sessions(api, db):
    u = await make_user(db, "WAREHOUSE", name="chpw")
    a = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    b = (await api.login(u["email"]))["data"]["loginWithCredentials"]
    CH = "mutation($c:String!,$n:String!){changeMyPassword(currentPassword:$c,newPassword:$n)}"
    assert code_of(await api.call(CH, {"c": "wrong-current-pw-1", "n": "A-brand-new-Passphrase-7"}, token=a["accessToken"])) == "INVALID_CREDENTIALS"
    assert code_of(await api.call(CH, {"c": PASSWORD, "n": "short"}, token=a["accessToken"])) == "PASSWORD_POLICY_VIOLATION"
    assert code_of(await api.call(CH, {"c": PASSWORD, "n": PASSWORD}, token=a["accessToken"])) == "PASSWORD_POLICY_VIOLATION"
    assert (await api.call(CH, {"c": PASSWORD, "n": "A-brand-new-Passphrase-7"}, token=a["accessToken"]))["data"]["changeMyPassword"] is True
    assert code_of(await api.call(SESSIONS, token=b["accessToken"])) == "SESSION_REVOKED"  # other session revoked
    assert (await api.call(SESSIONS, token=a["accessToken"]))["data"]["activeSessions"]  # current one survives
    assert code_of(await api.login(u["email"])) == "INVALID_CREDENTIALS"
    assert (await api.login(u["email"], "A-brand-new-Passphrase-7"))["data"]["loginWithCredentials"]["accessToken"]
    async with db.transaction() as c:
        audits = (await c.execute(select(T.audit_logs).where(T.audit_logs.c.action == "user.change_password", T.audit_logs.c.entity_id == u["id"]))).mappings().all()
    assert len(audits) == 1 and "A-brand-new" not in str(dict(audits[0])) and "argon2" not in str(dict(audits[0]))


async def test_wrong_current_password_counts_towards_lockout(api, db):
    u = await make_user(db, "WAREHOUSE", name="chlock")
    tok = await api.token(u)
    CH = "mutation($c:String!,$n:String!){changeMyPassword(currentPassword:$c,newPassword:$n)}"
    for _ in range(5):
        await api.call(CH, {"c": "wrong-current-pw-1", "n": "A-brand-new-Passphrase-7"}, token=tok)
    assert code_of(await api.login(u["email"])) == "ACCOUNT_LOCKED"


async def test_expired_access_token_and_missing_token_are_unauthenticated(api, db, settings):
    u = await make_user(db, "WAREHOUSE", name="exptok")
    sid = (await api.login(u["email"]))["data"]["loginWithCredentials"]["accessToken"]
    past = datetime.now(timezone.utc) - timedelta(hours=1)
    expired, _ = security.issue_access_token(settings.jwt_secret, user_id=str(u["id"]), role="WAREHOUSE", session_id=await _session_id(db, sid), ttl_seconds=60, now=past)
    assert code_of(await api.call(SESSIONS, token=expired)) == "UNAUTHENTICATED"
    assert code_of(await api.call(SESSIONS)) == "UNAUTHENTICATED"
    assert code_of(await api.call(SESSIONS, token=str(uuid.uuid4()))) == "UNAUTHENTICATED"


async def test_token_for_a_deactivated_user_stops_working_immediately(api, db):
    u = await make_user(db, "WAREHOUSE", name="deact")
    tok = await api.token(u)
    async with db.transaction() as c:
        await c.execute(update(T.users).where(T.users.c.id == u["id"]).values(status="SUSPENDED"))
    assert code_of(await api.call(SESSIONS, token=tok)) == "ACCOUNT_SUSPENDED"


async def test_claims_cannot_elevate_role(api, db, settings, world):
    """A validly signed token that claims SUPER_ADMIN for a WAREHOUSE user's session is still treated as that user's real role."""
    u = world.users["wh1"]
    real = await api.token(u)
    sid = await _session_id(db, real)
    forged, _ = security.issue_access_token(settings.jwt_secret, user_id=str(u["id"]), role="SUPER_ADMIN", session_id=sid, ttl_seconds=60)
    r = await api.call("{users{nodes{id}}}", token=forged)
    assert code_of(r) == "FORBIDDEN"
