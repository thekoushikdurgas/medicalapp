#!/usr/bin/env python3
"""Print the staging URL table for GitHub Actions. Never print secrets."""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlsplit

PLACEHOLDER_API_HOST = "<api-host>"
PLACEHOLDER_FRONTEND = "https://<branch>.<amplify-app-id>.amplifyapp.com"
INTERNAL_DATABASE_URL = (
    "postgresql+asyncpg://pharmacy:<password>@postgres:5432/pharmacy_fantasy"
)
INTERNAL_REDIS_URL = "redis://redis:6379/0"


def _strip(value: str | None) -> str:
    return (value or "").strip()


def normalize_api_host(raw: str) -> str:
    value = _strip(raw)
    if not value:
        return PLACEHOLDER_API_HOST
    if "://" not in value:
        value = f"https://{value}"
    host = urlsplit(value).hostname
    return host or PLACEHOLDER_API_HOST


def normalize_frontend_url(raw_url: str, app_id: str, branch: str) -> str:
    value = _strip(raw_url).rstrip("/")
    if value:
        if "://" not in value:
            value = f"https://{value}"
        parsed = urlsplit(value)
        if parsed.scheme and parsed.netloc:
            return f"{parsed.scheme}://{parsed.netloc}"
    app = _strip(app_id)
    ref = _strip(branch) or "staging"
    if app:
        return f"https://{ref}.{app}.amplifyapp.com"
    return PLACEHOLDER_FRONTEND.replace("<branch>", ref)


def deploy_status_line(configured: str, deploy_outcome: str) -> str:
    if _strip(configured).lower() != "true":
        return "Backend deploy skipped: staging EC2 secrets are not configured."
    outcome = _strip(deploy_outcome).lower() or "unknown"
    if outcome == "success":
        return "Backend deploy finished successfully."
    if outcome == "skipped":
        return "Backend deploy step was skipped."
    return f"Backend deploy did not succeed (outcome: {outcome})."


def build_rows(api_host: str, frontend_url: str) -> list[tuple[str, str, str]]:
    return [
        ("Frontend", "Yes", frontend_url),
        ("API health", "Yes", f"https://{api_host}/health"),
        ("GraphQL", "Yes", f"https://{api_host}/graphql"),
        ("Bill upload", "Yes", f"https://{api_host}/api/bills/..."),
        ("PostgreSQL", "No", INTERNAL_DATABASE_URL),
        ("Redis", "No", INTERNAL_REDIS_URL),
    ]


def render_markdown(status: str, rows: list[tuple[str, str, str]]) -> str:
    lines = [
        "## After a real deploy, the URLs will be",
        "",
        status,
        "",
        "| Piece | Public URL? | Online value |",
        "| --- | --- | --- |",
    ]
    for piece, public, value in rows:
        lines.append(f"| {piece} | {public} | `{value}` |")
    lines.append("")
    lines.append("PostgreSQL and Redis stay on the EC2 Docker network and are not public URLs.")
    lines.append("Database passwords are never printed.")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    api_host = normalize_api_host(os.getenv("STAGING_API_HOST", ""))
    frontend_url = normalize_frontend_url(
        os.getenv("STAGING_FRONTEND_URL", ""),
        os.getenv("STAGING_AMPLIFY_APP_ID", ""),
        os.getenv("STAGING_BRANCH", "staging"),
    )
    status = deploy_status_line(
        os.getenv("STAGING_DEPLOY_CONFIGURED", ""),
        os.getenv("STAGING_DEPLOY_OUTCOME", ""),
    )
    markdown = render_markdown(status, build_rows(api_host, frontend_url))
    print(markdown, end="")
    summary_path = _strip(os.getenv("GITHUB_STEP_SUMMARY"))
    if summary_path:
        Path(summary_path).write_text(markdown, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
