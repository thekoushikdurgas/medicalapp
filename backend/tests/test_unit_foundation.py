"""Unit tests that need no database: security primitives, contract integrity, scalars, idempotency fingerprinting, audit scrubbing, event schemas."""
from __future__ import annotations

import csv
import time
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import jwt
import pytest
from graphql import GraphQLError

from app.core import security
from app.core.error_codes import ERROR_CODES
from app.core.errors import DomainError
from app.graphql import scalars
from app.graphql.manifest import OPERATIONS
from app.graphql.registry import HANDLERS, camel, to_gql
from app.graphql.runtime import _depth, build_schema
from app.services import audit, idempotency

ROOT = Path(__file__).resolve().parents[2]
SECRET = "unit-test-secret-" + "x" * 32


# ----------------------------------------------------------------------------------------------------------- passwords
def test_argon2id_hash_verifies_and_is_salted():
    h1, h2 = security.hash_password("Correct-Horse-Battery-9"), security.hash_password("Correct-Horse-Battery-9")
    assert h1.startswith("$argon2id$") and h1 != h2
    assert security.verify_password(h1, "Correct-Horse-Battery-9")
    assert not security.verify_password(h1, "wrong")


def test_unknown_account_check_never_succeeds_and_still_does_work():
    t = time.perf_counter()
    assert security.verify_password(None, "anything") is False
    assert time.perf_counter() - t > 0.001  # a real hash verification ran, so timing does not reveal unknown accounts


@pytest.mark.parametrize("pw,expected", [("short1", "TOO_SHORT"), ("a" * 129, "TOO_LONG"), ("aaaaaaaaaaaaaaaa", "TOO_SIMPLE")])
def test_password_policy_rejects(pw, expected):
    with pytest.raises(DomainError) as e:
        security.check_password_policy(pw)
    assert e.value.code == "PASSWORD_POLICY_VIOLATION" and expected in {f["code"] for f in e.value.fields}


def test_password_policy_rejects_identifier_and_accepts_good():
    with pytest.raises(DomainError):
        security.check_password_policy("my-name-is-Priya-2024!", identifiers=("priya",))
    security.check_password_policy("Correct-Horse-Battery-9", identifiers=("priya",))


# -------------------------------------------------------------------------------------------------------------- tokens
def test_access_token_claims_only_user_role_session():
    sid, uid = str(uuid.uuid4()), str(uuid.uuid4())
    tok, exp = security.issue_access_token(SECRET, user_id=uid, role="ADMIN", session_id=sid, ttl_seconds=900)
    claims = security.decode_access_token(SECRET, tok)
    assert {"sub", "role", "sid", "iat", "exp", "jti"} == set(claims) and claims["sub"] == uid and claims["sid"] == sid
    assert 890 <= (exp - datetime.now(timezone.utc)).total_seconds() <= 900  # 15-minute access token (NFR-SEC-01)


def test_expired_tampered_wrong_alg_and_wrong_key_tokens_are_refused():
    past = datetime.now(timezone.utc) - timedelta(hours=1)
    expired, _ = security.issue_access_token(SECRET, user_id="u", role="ADMIN", session_id="s", ttl_seconds=60, now=past)
    good, _ = security.issue_access_token(SECRET, user_id="u", role="ADMIN", session_id="s", ttl_seconds=60)
    none_alg = jwt.encode({"sub": "u", "role": "SUPER_ADMIN", "sid": "s", "iat": 1, "exp": 9999999999}, key="", algorithm="none")
    forged = jwt.encode({"sub": "u", "role": "SUPER_ADMIN", "sid": "s", "iat": 1, "exp": 9999999999}, "another-secret-" + "y" * 32, algorithm="HS256")
    for bad in (expired, good[:-3] + "abc", none_alg, forged, "", "not-a-jwt"):
        with pytest.raises(DomainError) as e:
            security.decode_access_token(SECRET, bad)
        assert e.value.code == "UNAUTHENTICATED"


def test_refresh_tokens_are_random_and_only_hash_is_stored():
    a, ha = security.new_refresh_token()
    b, hb = security.new_refresh_token()
    assert a != b and len(a) >= 64 and security.sha256_hex(a) == ha != hb and len(ha) == 64 and a not in ha


# --------------------------------------------------------------------------------------------------- contract integrity
def test_error_codes_match_approved_catalogue_exactly():
    rows = list(csv.DictReader(open(ROOT / "docs/architecture/api/errors-v1.csv", encoding="utf-8")))
    assert set(ERROR_CODES) == {r["code"] for r in rows} and len(ERROR_CODES) == 53


def test_unknown_error_code_is_rejected_at_raise_time():
    with pytest.raises(ValueError):
        DomainError("MADE_UP_CODE")


def test_manifest_covers_every_contract_operation_and_nothing_else():
    schema = build_schema()
    contract = {f"{k}.{n}" for k, t in (("Query", schema.query_type), ("Mutation", schema.mutation_type)) for n in t.fields}
    manifest = {f"{m['kind']}.{n}" for n, m in OPERATIONS.items() if m["kind"] != "Subscription"}
    assert contract == manifest and len(OPERATIONS) == 164


def test_public_allow_list_is_exactly_the_twelve_approved_operations():
    public = {n for n, m in OPERATIONS.items() if m["public"]}
    assert public == {"loginWithCredentials", "verifyOtp", "refreshAccessToken", "requestPasswordReset", "completePasswordReset", "registerChemist", "publicCatalogue",
                      "clientConfig", "organizationProfile", "submitPartnerEnquiry", "trackDeliveryPublic", "legalDocuments"}


def test_every_non_public_operation_names_at_least_one_valid_role_and_no_public_pseudo_role():
    valid = {"SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"}
    for name, m in OPERATIONS.items():
        if not m["public"]:
            assert m["roles"] and set(m["roles"]) <= valid, name


def test_handlers_only_exist_for_contract_operations_and_required_ops_accept_a_key():
    import inspect
    assert set(HANDLERS) <= set(OPERATIONS)
    for name, fn in HANDLERS.items():
        has_key = "idempotencyKey" in inspect.signature(fn).parameters
        assert has_key == (OPERATIONS[name]["idempotency"] == "REQUIRED"), name


def test_generated_schema_copy_is_byte_identical_to_the_approved_contract():
    assert (ROOT / "backend/app/graphql/schema.graphql").read_bytes() == (ROOT / "packages/contracts/schema.graphql").read_bytes()


# ------------------------------------------------------------------------------------------------------------- scalars
def test_decimal_rejects_floats_and_formats_without_exponent():
    assert scalars.parse_decimal("12.50") == Decimal("12.50") and scalars.parse_decimal(3) == Decimal(3)
    for bad in (12.5, True, "abc", "NaN", "Infinity", None):
        with pytest.raises(GraphQLError):
            scalars.parse_decimal(bad)
    assert scalars.serialize_decimal(Decimal("1E+2")) == "100" and scalars.serialize_decimal(Decimal("0.10")) == "0.10"


def test_datetime_requires_timezone_and_serialises_utc():
    assert scalars.parse_datetime("2026-12-23T10:00:00+05:30").utcoffset() == timedelta(hours=5, minutes=30)
    with pytest.raises(GraphQLError):
        scalars.parse_datetime("2026-12-23T10:00:00")
    with pytest.raises(GraphQLError):
        scalars.serialize_datetime(datetime(2026, 12, 23, 10, 0))
    assert scalars.serialize_datetime(datetime(2026, 12, 23, 10, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))) == "2026-12-23T04:30:00Z"


def test_camel_and_record_mapping_drops_secrets():
    assert camel("must_change_password") == "mustChangePassword"
    rec = to_gql({"id": 1, "password_hash": "x", "display_name": "A"}, drop=("password_hash",))
    assert rec == {"id": 1, "displayName": "A"}


# ----------------------------------------------------------------------------------------------------------- idempotency
def test_fingerprint_ignores_key_and_key_order_but_not_values():
    a = idempotency.request_fingerprint({"input": {"a": 1, "b": Decimal("2.50")}, "idempotencyKey": "k1-aaaaaaaa"})
    b = idempotency.request_fingerprint({"idempotencyKey": "other-key-0000", "input": {"b": Decimal("2.50"), "a": 1}})
    c = idempotency.request_fingerprint({"input": {"a": 1, "b": Decimal("2.51")}})
    assert a == b != c


@pytest.mark.parametrize("key,code", [(None, "IDEMPOTENCY_KEY_REQUIRED"), ("", "IDEMPOTENCY_KEY_REQUIRED"), ("short", "VALIDATION_FAILED"),
                                      ("has space in it!", "VALIDATION_FAILED"), ("x" * 129, "VALIDATION_FAILED")])
def test_bad_idempotency_keys(key, code):
    with pytest.raises(DomainError) as e:
        idempotency.validate_key(key)
    assert e.value.code == code
    assert idempotency.validate_key(str(uuid.uuid4()))


# ---------------------------------------------------------------------------------------------------------- audit + events
def test_audit_scrub_removes_secrets_and_masks_personal_data():
    out = audit.scrub({"password_hash": "$argon2id$...", "newPassword": "pw", "email": "priya.sharma@example.com", "phone": "9876543210",
                       "nested": [{"refreshToken": "t", "id": uuid.UUID(int=1)}]})
    assert out["password_hash"] == "[removed]" and out["newPassword"] == "[removed]"
    assert out["email"] == "p***@example.com" and out["phone"] == "******3210"
    assert out["nested"][0] == {"refreshToken": "[removed]", "id": "00000000-0000-0000-0000-000000000001"}


def _envelope(event="UserCreated", data=None, **over):
    base = {"eventId": str(uuid.uuid4()), "eventType": event, "eventVersion": 1, "occurredAt": datetime.now(timezone.utc).isoformat(), "correlationId": str(uuid.uuid4()),
            "aggregateType": "user", "aggregateId": str(uuid.uuid4()), "actor": {"type": "USER", "userId": str(uuid.uuid4()), "role": "ADMIN"},
            "data": data or {"userId": str(uuid.uuid4()), "roleCode": "WAREHOUSE", "createdBy": str(uuid.uuid4())}}
    base.update(over)
    return base


def test_event_validation_accepts_contract_envelope_and_rejects_deviations():
    audit.validate_event(_envelope())
    from jsonschema import ValidationError
    with pytest.raises(ValidationError):
        audit.validate_event(_envelope(data={"userId": "not-a-uuid"}))
    with pytest.raises(ValidationError):
        audit.validate_event(_envelope(aggregateType="order"))
    with pytest.raises(ValueError):
        audit.validate_event(_envelope(event="InventedEvent"))


# ---------------------------------------------------------------------------------------------------------- depth rule
def test_query_depth_measurement_counts_nesting_but_not_introspection_fields():
    from graphql import parse
    doc = parse("query { a { b { c { d } } } }")
    assert _depth(doc.definitions[0], {}) == 4
    assert _depth(parse("{ __typename a { b } }").definitions[0], {}) == 2
