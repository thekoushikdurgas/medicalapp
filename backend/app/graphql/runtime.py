"""GraphQL runtime: builds the executable schema from the approved contract and runs every operation through one gate.

Gate order for each root field (deny by default):
  1. authenticate the bearer token (database lookup, so revocation is immediate)
  2. authorise the role against the operation catalogue
  3. NOT_IMPLEMENTED if the contract operation has no handler
  4. idempotency claim for REQUIRED mutations
  5. one business transaction: handler, audit, outbox, idempotency completion
"""
from __future__ import annotations

import logging
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any

from graphql import ExecutionResult, GraphQLError, GraphQLSchema, ValidationRule, build_ast_schema, parse, validate
from graphql import execute as gql_execute
from graphql.language import FieldNode, FragmentDefinitionNode, FragmentSpreadNode, InlineFragmentNode, OperationDefinitionNode

from app.core.context import RequestContext
from app.core.errors import NOT_IMPLEMENTED, DomainError
from app.core.security import decode_access_token
from app.graphql import handlers  # noqa: F401  (importing registers every handler)
from app.graphql.manifest import OPERATIONS
from app.graphql.registry import FIELD_RESOLVERS, HANDLERS
from app.graphql.scalars import install_scalars
from app.services import idempotency
from app.services.audit import write_audit
from app.services.policy import authorize_operation, load_principal

log = logging.getLogger("pf.graphql")
MAX_QUERY_BYTES = 100_000


# --------------------------------------------------------------------------------------------------------- validation rules
def _depth(node, fragments: dict, seen: frozenset = frozenset()) -> int:
    sel = getattr(node, "selection_set", None)
    if not sel:
        return 0
    best = 0
    for s in sel.selections:
        if isinstance(s, FieldNode):
            if s.name.value.startswith("__"):
                continue
            best = max(best, 1 + _depth(s, fragments, seen))
        elif isinstance(s, InlineFragmentNode):
            best = max(best, _depth(s, fragments, seen))
        elif isinstance(s, FragmentSpreadNode):
            name = s.name.value
            if name in seen or name not in fragments:
                continue
            best = max(best, _depth(fragments[name], fragments, seen | {name}))
    return best


def make_depth_rule(limit: int):
    class MaxDepth(ValidationRule):
        def enter_document(self, node, *_):
            fragments = {d.name.value: d for d in node.definitions if isinstance(d, FragmentDefinitionNode)}
            for d in node.definitions:
                if isinstance(d, OperationDefinitionNode) and _depth(d, fragments) > limit:
                    self.report_error(GraphQLError("The query exceeds the maximum depth.", extensions={"code": "QUERY_TOO_COMPLEX"}))
    return MaxDepth


class NoIntrospection(ValidationRule):
    def enter_field(self, node, *_):
        if node.name.value in ("__schema", "__type"):
            self.report_error(GraphQLError("Introspection is disabled in this environment.", extensions={"code": "NOT_AVAILABLE_IN_ENVIRONMENT"}))


# ------------------------------------------------------------------------------------------------------------ schema build
@lru_cache(maxsize=1)
def build_schema() -> GraphQLSchema:
    sdl = (Path(__file__).parent / "schema.graphql").read_text(encoding="utf-8")
    schema = build_ast_schema(parse(sdl))
    install_scalars(schema)
    for root, kind in ((schema.query_type, "Query"), (schema.mutation_type, "Mutation")):
        for fname, f in root.fields.items():
            if fname not in OPERATIONS or OPERATIONS[fname]["kind"] != kind:
                raise RuntimeError(f"contract field {kind}.{fname} is missing from the operation manifest")
            f.resolve = _root_resolver(fname)
    # Subscriptions are served by the realtime gateway in the notification slice; the schema field exists but has no resolver here.
    for tname, t in schema.type_map.items():
        if tname.startswith("__") or tname in ("Query", "Mutation", "Subscription") or not hasattr(t, "fields"):
            continue
        for fname, f in t.fields.items():
            f.resolve = _field_resolver(tname, fname)
    return schema


def _field_resolver(type_name: str, field_name: str):
    custom = FIELD_RESOLVERS.get(f"{type_name}.{field_name}")

    async def resolve(source, info, **args):
        if custom is not None:
            return await custom(source, info.context, **args)
        if isinstance(source, dict):
            return source.get(field_name)
        return getattr(source, field_name, None)
    return resolve


def _root_resolver(op_name: str):
    async def resolve(_root, info, **args):
        return await run_operation(info.context, op_name, args)
    return resolve


# -------------------------------------------------------------------------------------------------------------- the gate
async def _authenticate(ctx: RequestContext, *, required: bool) -> None:
    if ctx.principal is not None or not ctx.bearer_token:
        return
    try:
        claims = decode_access_token(ctx.settings.jwt_secret, ctx.bearer_token)
        async with ctx.db.transaction() as conn:
            ctx.principal = await load_principal(conn, user_id=uuid.UUID(claims["sub"]), session_id=uuid.UUID(claims["sid"]))
    except (DomainError, ValueError, KeyError):
        if required:
            raise
        ctx.principal = None


async def run_operation(ctx: RequestContext, op_name: str, args: dict[str, Any]) -> Any:
    meta = OPERATIONS[op_name]
    ctx.operation = op_name
    await _authenticate(ctx, required=not meta["public"])
    try:
        authorize_operation(ctx.principal, op_name)
    except DomainError as exc:
        if exc.code == "FORBIDDEN":
            await _audit_denied(ctx, op_name, exc, args)
        raise
    handler = HANDLERS.get(op_name)
    if handler is None:
        raise DomainError(NOT_IMPLEMENTED, f"{op_name} is in the contract but has no implementation yet.")

    claim = None
    if meta["idempotency"] == "REQUIRED":
        key = idempotency.validate_key(args.get("idempotencyKey"))
        claim = await idempotency.claim(ctx.db, actor_user_id=ctx.principal.user_id, operation=op_name, key=key,
                                        fingerprint=idempotency.request_fingerprint(args))
        if claim.row_id is None:
            ctx.idempotent_replay = True
            return claim.replay_response

    try:
        async with ctx.db.transaction() as conn:
            ctx.conn = conn
            result = await handler(ctx, **args)
            if claim is not None:
                await idempotency.complete(conn, claim.row_id, result)
        for callback in ctx.after_commit:  # side effects only after a successful commit; a failure here never undoes the business change
            try:
                await callback()
            except Exception:
                log.exception("after-commit action failed for %s", op_name)
        return result
    except DomainError as exc:
        if claim is not None:
            await idempotency.fail(ctx.db, claim.row_id, exc.code)
        if exc.code in ("FORBIDDEN", "SCOPE_VIOLATION"):
            await _audit_denied(ctx, op_name, exc, args)
        raise
    except Exception:
        if claim is not None:
            await idempotency.fail(ctx.db, claim.row_id, "INTERNAL_ERROR")
        raise
    finally:
        ctx.conn = None
        ctx.after_commit = []


async def _audit_denied(ctx: RequestContext, op_name: str, exc: DomainError, args: dict[str, Any]) -> None:
    """Denied writes are audited in their own transaction because the business transaction rolled back (FR-IAM-07)."""
    if ctx.principal is None or OPERATIONS[op_name]["kind"] != "Mutation":
        return
    try:
        async with ctx.db.transaction() as conn:
            await write_audit(conn, ctx, action=f"denied.{op_name}", entity_type="operation", entity_id=None, outcome="DENIED",
                              reason=exc.code, after={"arguments": {k: v for k, v in args.items() if k != "idempotencyKey"}})
    except Exception:  # auditing a denial must never turn into a different failure for the caller
        log.exception("could not write denied audit for %s", op_name)


# ---------------------------------------------------------------------------------------------------------- entry points
def format_error(error: GraphQLError, correlation_id: str) -> dict[str, Any]:
    original = error.original_error
    if isinstance(original, DomainError):
        ext = original.extensions(correlation_id)
        message = str(original)
    elif original is None or isinstance(original, GraphQLError):  # includes scalar / variable coercion failures
        ext = {"code": (error.extensions or {}).get("code", "VALIDATION_FAILED"), "category": "VALIDATION", "retryable": False, "correlationId": correlation_id}
        message = error.message
    else:
        log.error("unhandled error in %s", error.path, exc_info=original)
        ext = {"code": "INTERNAL_ERROR", "category": "PLATFORM", "retryable": True, "correlationId": correlation_id}
        message = "Something went wrong."
    out: dict[str, Any] = {"message": message, "extensions": ext}
    if error.path:
        out["path"] = list(error.path)
    return out


async def execute_request(ctx: RequestContext, *, query: str, variables: dict | None = None, operation_name: str | None = None) -> dict[str, Any]:
    schema = build_schema()
    if len(query.encode("utf-8")) > MAX_QUERY_BYTES:
        return {"data": None, "errors": [{"message": "The query is too large.", "extensions": {"code": "QUERY_TOO_COMPLEX", "correlationId": ctx.correlation_id}}]}
    try:
        document = parse(query)
    except GraphQLError as exc:
        return {"data": None, "errors": [format_error(exc, ctx.correlation_id)]}
    rules = [make_depth_rule(ctx.settings.graphql_max_depth)]
    if ctx.settings.app_env == "production":
        rules.append(NoIntrospection)
    from graphql.validation import specified_rules
    errors = validate(schema, document, [*specified_rules, *rules])
    if errors:
        return {"data": None, "errors": [format_error(e, ctx.correlation_id) for e in errors]}
    result = gql_execute(schema, document, context_value=ctx, variable_values=variables, operation_name=operation_name)
    if hasattr(result, "__await__"):
        result = await result
    assert isinstance(result, ExecutionResult)
    payload: dict[str, Any] = {"data": result.data}
    if result.errors:
        payload["errors"] = [format_error(e, ctx.correlation_id) for e in result.errors]
    if ctx.idempotent_replay:
        payload["extensions"] = {"idempotentReplay": True}
    return payload
