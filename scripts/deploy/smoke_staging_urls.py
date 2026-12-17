#!/usr/bin/env python3
"""Smoke-test public staging URLs. Never print secrets."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit


def _strip(value: str | None) -> str:
    return (value or "").strip()


def api_origin(raw: str) -> str:
    value = _strip(raw)
    if not value:
        raise SystemExit("STAGING_API_HOST is required for the public smoke test")
    if "://" not in value:
        value = f"https://{value}"
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise SystemExit("STAGING_API_HOST must be an HTTPS hostname")
    return f"https://{parsed.netloc}"


def frontend_origin(raw: str) -> str:
    value = _strip(raw).rstrip("/")
    if not value:
        raise SystemExit("STAGING_FRONTEND_URL is required for the public smoke test")
    if "://" not in value:
        value = f"https://{value}"
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise SystemExit("STAGING_FRONTEND_URL must be an HTTPS origin")
    return f"https://{parsed.netloc}"


def fetch(url: str, data: bytes | None = None, headers: dict[str, str] | None = None) -> tuple[int, str]:
    request = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", errors="replace")
            return response.status, body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, body


def main() -> int:
    api = api_origin(os.getenv("STAGING_API_HOST", ""))
    frontend = frontend_origin(os.getenv("STAGING_FRONTEND_URL", ""))

    health_status, health_body = fetch(f"{api}/health")
    if health_status != 200:
        print(f"Health check failed: HTTP {health_status}", file=sys.stderr)
        return 1
    health = json.loads(health_body)
    checks = health.get("checks") or {}
    if health.get("status") != "ok" or checks.get("database") != "ok" or checks.get("redis") != "ok":
        print("Health check failed: database or redis is not ok", file=sys.stderr)
        return 1

    gql_status, gql_body = fetch(
        f"{api}/graphql",
        data=b'{"query":"{ __typename }"}',
        headers={"Content-Type": "application/json"},
    )
    if gql_status != 200 or '"Query"' not in gql_body:
        print(f"GraphQL smoke failed: HTTP {gql_status}", file=sys.stderr)
        return 1

    login_status, _login_body = fetch(f"{frontend}/login")
    if login_status != 200:
        print(f"Amplify login smoke failed: HTTP {login_status}", file=sys.stderr)
        return 1

    print("Public staging smoke checks passed: API health, GraphQL, and Amplify login.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
