"""Custom scalar behaviour for the contract scalars Decimal, DateTime, Date and JSON (ADR-0106: money is Decimal, times are aware)."""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation

from graphql import GraphQLError, GraphQLSchema, value_from_ast_untyped


def serialize_decimal(v):
    if isinstance(v, bool):
        raise GraphQLError("Decimal cannot represent a boolean")
    try:
        return format(Decimal(str(v)) if not isinstance(v, Decimal) else v, "f")
    except (InvalidOperation, ValueError) as exc:
        raise GraphQLError(f"Decimal cannot represent {v!r}") from exc


def parse_decimal(v):
    # JSON numbers arrive as float and are refused: money must be sent as a decimal string.
    if isinstance(v, bool) or isinstance(v, float) or not isinstance(v, (str, int)):
        raise GraphQLError("Decimal must be a string such as \"12.50\"")
    try:
        d = Decimal(v)
    except InvalidOperation as exc:
        raise GraphQLError(f"{v!r} is not a valid Decimal") from exc
    if not d.is_finite():
        raise GraphQLError("Decimal must be finite")
    return d


def serialize_datetime(v):
    if isinstance(v, datetime):
        if v.tzinfo is None:
            raise GraphQLError("DateTime must be timezone-aware")
        return v.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return v if isinstance(v, str) else str(v)


def parse_datetime(v):
    if not isinstance(v, str):
        raise GraphQLError("DateTime must be an ISO 8601 string")
    try:
        d = datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError as exc:
        raise GraphQLError(f"{v!r} is not a valid DateTime") from exc
    if d.tzinfo is None:
        raise GraphQLError("DateTime must include a timezone offset")
    return d


def serialize_date(v):
    return v.isoformat() if isinstance(v, date) else str(v)


def parse_date(v):
    if not isinstance(v, str):
        raise GraphQLError("Date must be an ISO 8601 string")
    try:
        return date.fromisoformat(v)
    except ValueError as exc:
        raise GraphQLError(f"{v!r} is not a valid Date") from exc


def _set(scalar, serialize, parse_value, parse_literal=None) -> None:
    # graphql-core 3.3 reads coerce_*; serialize/parse_value are kept for 3.2-style callers.
    scalar.serialize = scalar.coerce_output_value = serialize
    scalar.parse_value = scalar.coerce_input_value = parse_value
    scalar.parse_literal = parse_literal or (lambda node, variables=None: parse_value(value_from_ast_untyped(node, variables)))


def install_scalars(schema: GraphQLSchema) -> None:
    tm = schema.type_map
    _set(tm["Decimal"], serialize_decimal, parse_decimal)
    _set(tm["DateTime"], serialize_datetime, parse_datetime)
    _set(tm["Date"], serialize_date, parse_date)
    _set(tm["JSON"], lambda v: v, lambda v: v)
    tm["ID"].serialize = tm["ID"].coerce_output_value = lambda v: str(v)