"""Resolver registry: one handler per contract operation, plus lazily resolved nested fields.

An operation that is in the approved contract but has no handler answers NOT_IMPLEMENTED after authorisation. The set of handlers is the
single source for the implementation-status report (scripts/phase3/p3_90_status.py), so status can never be claimed without code.
"""
from __future__ import annotations

import re
from typing import Any, Awaitable, Callable

from app.core.context import RequestContext

Handler = Callable[..., Awaitable[Any]]
HANDLERS: dict[str, Handler] = {}
FIELD_RESOLVERS: dict[str, Callable[..., Awaitable[Any]]] = {}


def operation(name: str) -> Callable[[Handler], Handler]:
    def deco(fn: Handler) -> Handler:
        if name in HANDLERS:
            raise RuntimeError(f"duplicate handler for {name}")
        HANDLERS[name] = fn
        return fn
    return deco


def field(type_name: str, field_name: str) -> Callable:
    def deco(fn):
        FIELD_RESOLVERS[f"{type_name}.{field_name}"] = fn
        return fn
    return deco


_camel = re.compile(r"(?<!^)(?=[A-Z])")


def snake(name: str) -> str:
    return _camel.sub("_", name).lower()


def camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(p.title() for p in rest)


def to_gql(row: Any, *, drop: tuple[str, ...] = (), **extra: Any) -> dict[str, Any]:
    """Row mapping (snake_case) -> GraphQL record (camelCase). Secret columns are dropped explicitly by the caller."""
    d = {camel(k): v for k, v in dict(row).items() if k not in drop}
    d.update({camel(k): v for k, v in extra.items()})
    return d


def context_of(info) -> RequestContext:
    return info.context
