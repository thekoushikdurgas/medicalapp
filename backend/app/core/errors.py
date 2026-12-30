"""Domain errors. Every error carries a code from the approved error model (errors-v1.csv); nothing else reaches clients."""
from __future__ import annotations

from typing import Any

from app.core.error_codes import ERROR_CODES

# Transitional, internal-only code for operations that are in the contract but have no resolver yet.
# It is not part of errors-v1.csv and the Phase 3 gate requires zero operations that can raise it.
NOT_IMPLEMENTED = "NOT_IMPLEMENTED"


class DomainError(Exception):
    def __init__(self, code: str, message: str | None = None, *, fields: list[dict] | None = None, details: dict[str, Any] | None = None):
        if code != NOT_IMPLEMENTED and code not in ERROR_CODES:
            raise ValueError(f"unknown error code {code}")
        meta = ERROR_CODES.get(code, {"category": "PLATFORM", "http": 501, "retryable": False, "message": "This operation is not implemented yet."})
        super().__init__(message or meta["message"])
        self.code = code
        self.category = meta["category"]
        self.http = meta["http"]
        self.retryable = meta["retryable"]
        self.fields = fields
        self.details = details

    def extensions(self, correlation_id: str | None) -> dict[str, Any]:
        ext: dict[str, Any] = {"code": self.code, "category": self.category, "retryable": self.retryable}
        if correlation_id:
            ext["correlationId"] = correlation_id
        if self.fields:
            ext["fields"] = self.fields
        if self.details:
            ext["details"] = self.details
        return ext


def field_error(path: str, code: str, message: str) -> dict[str, str]:
    return {"path": path, "code": code, "message": message}
