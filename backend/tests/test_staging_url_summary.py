import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/deploy/print_staging_urls.py"


def _run(env: dict[str, str]) -> str:
    merged = os.environ.copy()
    merged.update(env)
    for key in (
        "STAGING_API_HOST",
        "STAGING_FRONTEND_URL",
        "STAGING_AMPLIFY_APP_ID",
        "GITHUB_STEP_SUMMARY",
        "POSTGRES_PASSWORD",
        "SECRET_KEY",
    ):
        if key not in env:
            merged.pop(key, None)
    completed = subprocess.run(
        [sys.executable, str(SCRIPT)],
        check=True,
        capture_output=True,
        text=True,
        env=merged,
    )
    return completed.stdout


def test_print_staging_urls_uses_placeholders_and_hides_passwords():
    output = _run(
        {
            "STAGING_DEPLOY_CONFIGURED": "false",
            "POSTGRES_PASSWORD": "super-secret-db-password",
            "SECRET_KEY": "super-secret-app-key",
        }
    )
    assert "After a real deploy, the URLs will be" in output
    assert "https://staging.<amplify-app-id>.amplifyapp.com" in output
    assert "https://<api-host>/health" in output
    assert "https://<api-host>/graphql" in output
    assert "https://<api-host>/api/bills/..." in output
    assert "postgresql+asyncpg://pharmacy:<password>@postgres:5432/pharmacy_fantasy" in output
    assert "redis://redis:6379/0" in output
    assert "super-secret-db-password" not in output
    assert "super-secret-app-key" not in output
    assert "Backend deploy skipped" in output


def test_print_staging_urls_uses_configured_hosts(tmp_path):
    summary = tmp_path / "summary.md"
    output = _run(
        {
            "STAGING_API_HOST": "https://api-staging.example.com/health",
            "STAGING_FRONTEND_URL": "https://staging.d123.amplifyapp.com/login",
            "STAGING_DEPLOY_CONFIGURED": "true",
            "STAGING_DEPLOY_OUTCOME": "success",
            "GITHUB_STEP_SUMMARY": str(summary),
        }
    )
    assert "https://staging.d123.amplifyapp.com" in output
    assert "https://api-staging.example.com/graphql" in output
    assert "/login" not in output
    assert "Backend deploy finished successfully." in output
    assert summary.read_text(encoding="utf-8") == output
