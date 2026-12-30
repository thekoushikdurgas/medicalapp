"""Small input-validation collector: gather every field problem, then raise one VALIDATION_FAILED with all of them (error model: fields[])."""
from __future__ import annotations

import re
from datetime import datetime
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from typing import Any

from app.core.errors import DomainError, field_error

MAX_MONEY = Decimal("9999999999.99")


class Problems:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, path: str, code: str, message: str) -> None:
        self.items.append(field_error(path, code, message))

    def raise_if_any(self) -> None:
        if self.items:
            raise DomainError("VALIDATION_FAILED", fields=self.items)

    def text(self, value: Any, path: str, *, required: bool = False, maxlen: int = 200, minlen: int = 1) -> str | None:
        v = None if value is None else str(value).strip()
        if not v:
            if required:
                self.add(path, "REQUIRED", "This field is required.")
            return None
        if len(v) < minlen or len(v) > maxlen:
            self.add(path, "LENGTH", f"Use {minlen} to {maxlen} characters.")
            return None
        return v

    def pattern(self, value: Any, path: str, rx: re.Pattern[str], what: str, *, required: bool = False, upper: bool = False) -> str | None:
        v = self.text(value, path, required=required, maxlen=200)
        if v is None:
            return None
        v = v.upper() if upper else v
        if not rx.match(v):
            self.add(path, "FORMAT", f"Not a valid {what}.")
            return None
        return v

    def integer(self, value: Any, path: str, lo: int, hi: int, *, required: bool = False, default: int | None = None) -> int | None:
        if value is None:
            if required and default is None:
                self.add(path, "REQUIRED", "This field is required.")
            return default
        if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
            self.add(path, "RANGE", f"Use a whole number from {lo} to {hi}.")
            return None
        return value

    def money(self, value: Any, path: str, *, required: bool = True, scale: int = 2, allow_zero: bool = False, maximum: Decimal = MAX_MONEY) -> Decimal | None:
        if value is None:
            if required:
                self.add(path, "REQUIRED", "This field is required.")
            return None
        try:
            d = Decimal(str(value))
        except InvalidOperation:
            self.add(path, "NUMBER", "Not a valid amount.")
            return None
        q = Decimal(1).scaleb(-scale)
        if not d.is_finite() or d != d.quantize(q, rounding=ROUND_HALF_EVEN):
            self.add(path, "SCALE", f"Use at most {scale} decimal places.")
            return None
        if d < 0 or (d == 0 and not allow_zero) or d > maximum:
            self.add(path, "RANGE", "The value is outside the allowed range.")
            return None
        return d.quantize(q)

    def aware(self, value: Any, path: str, *, required: bool = True) -> datetime | None:
        if value is None:
            if required:
                self.add(path, "REQUIRED", "This field is required.")
            return None
        if not isinstance(value, datetime) or value.tzinfo is None:
            self.add(path, "TIMEZONE", "Give a date and time with a timezone.")
            return None
        return value


def like_pattern(term: str) -> str:
    """Escape LIKE wildcards in user search text (use with escape='\\')."""
    return "%" + term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_").lower() + "%"


def search_term(filter_: dict | None, *, maxlen: int = 100) -> str | None:
    t = (filter_ or {}).get("search")
    if t is None or not str(t).strip():
        return None
    t = str(t).strip()
    if len(t) > maxlen:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("filter.search", "LENGTH", f"Use at most {maxlen} characters.")])
    return t
