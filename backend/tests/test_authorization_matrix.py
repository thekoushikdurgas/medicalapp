"""NFR-SEC-02: every contract operation is exercised for every role and for anonymous callers, against the approved catalogue."""
from __future__ import annotations

import pytest
import pytest_asyncio
from graphql import GraphQLEnumType, GraphQLInputObjectType, GraphQLList, GraphQLNonNull, GraphQLObjectType, GraphQLScalarType, get_named_type, is_non_null_type

from app.graphql.manifest import OPERATIONS
from app.graphql.registry import HANDLERS
from app.graphql.runtime import build_schema
from tests.conftest import code_of

pytestmark = pytest.mark.integration
ROLES = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"]
USER_FOR_ROLE = {"SUPER_ADMIN": "super", "ADMIN": "admin_a", "WAREHOUSE": "wh1", "DELIVERY": "rider1", "SHOPKEEPER": "shop"}

_SCALAR_SAMPLES = {"ID": "00000000-0000-0000-0000-000000000001", "String": "x", "Int": 1, "Float": 1.0, "Boolean": True, "Decimal": "1.00",
                   "DateTime": "2026-12-23T00:00:00Z", "Date": "2026-12-23", "JSON": {}}


def sample(t, depth=0):
    if isinstance(t, GraphQLNonNull):
        return sample(t.of_type, depth)
    if isinstance(t, GraphQLList):
        return []
    if isinstance(t, GraphQLEnumType):
        return next(iter(t.values))
    if isinstance(t, GraphQLScalarType):
        return _SCALAR_SAMPLES[t.name]
    if isinstance(t, GraphQLInputObjectType):
        return {n: sample(f.type, depth + 1) for n, f in t.fields.items() if is_non_null_type(f.type)}
    raise AssertionError(t)


def build_request(name: str) -> tuple[str, dict]:
    schema = build_schema()
    kind = OPERATIONS[name]["kind"]
    root = schema.query_type if kind == "Query" else schema.mutation_type
    f = root.fields[name]
    decls, uses, variables = [], [], {}
    for an, a in f.args.items():
        if is_non_null_type(a.type) or an == "idempotencyKey":
            decls.append(f"${an}: {a.type}")
            uses.append(f"{an}: ${an}")
            variables[an] = "0123456789-key" if an == "idempotencyKey" else sample(a.type)
    named = get_named_type(f.type)
    sel = " { __typename }" if isinstance(named, GraphQLObjectType) else ""
    head = f"{kind.lower()} Op({', '.join(decls)})" if decls else kind.lower()
    call = f"{name}({', '.join(uses)})" if uses else name
    return f"{head} {{ {call}{sel} }}", variables


ALL_OPS = sorted(n for n, m in OPERATIONS.items() if m["kind"] != "Subscription")


@pytest_asyncio.fixture(scope="module")
async def role_tokens(api, world):
    return {role: await api.token(world.users[USER_FOR_ROLE[role]]) for role in ROLES}


@pytest.mark.parametrize("op", ALL_OPS)
async def test_operation_gate_matches_the_approved_catalogue(op, api, role_tokens):
    meta = OPERATIONS[op]
    query, variables = build_request(op)
    # anonymous callers
    anon = code_of(await api.call(query, variables))
    if meta["public"]:
        assert anon != "FORBIDDEN", f"{op} is public but anonymous was refused with {anon}"
        if op not in HANDLERS:
            assert anon == "NOT_IMPLEMENTED", f"{op}: public and unimplemented but got {anon}"
    else:
        assert anon == "UNAUTHENTICATED", f"{op}: anonymous got {anon}"
    # every role
    for role in ROLES:
        got = code_of(await api.call(query, variables, token=role_tokens[role]))
        allowed = meta["public"] or role in meta["roles"]
        if not allowed:
            assert got == "FORBIDDEN", f"{op}: role {role} is not granted but got {got}"
        elif op not in HANDLERS:
            assert got == "NOT_IMPLEMENTED", f"{op}: role {role} is granted and unimplemented but got {got}"
        elif op != "refreshAccessToken":  # public; a garbage token is legitimately UNAUTHENTICATED
            assert got not in ("UNAUTHENTICATED",), f"{op}: role {role} got {got}"


def test_matrix_covers_every_operation_and_most_are_still_unimplemented_by_design():
    assert len(ALL_OPS) == 163  # 164 contract operations minus the one subscription served by the realtime gateway
    assert set(HANDLERS) <= set(ALL_OPS)
