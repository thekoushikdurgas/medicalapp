from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_staging_compose_hides_data_ports_and_frontend():
    text = (ROOT / "docker-compose.staging.yml").read_text(encoding="utf-8")
    assert "frontend:" not in text
    assert "5432:5432" not in text
    assert "15432:5432" not in text
    assert "6379:6379" not in text
    assert "8000:8000" not in text
    assert "3000:3000" not in text
    assert "80:80" in text
    assert "443:443" in text
    assert "uvicorn" in text
    assert "--workers" not in text


def test_staging_nginx_proxies_api_paths_only():
    text = (ROOT / "infra/nginx/pharmacy-fantasy.staging.conf").read_text(encoding="utf-8")
    assert "location /graphql" in text
    assert "location /health" in text
    assert "location /api/" in text
    assert "resolver 127.0.0.11" in text
    assert "frontend_upstream" not in text
    assert "proxy_pass http://frontend" not in text


def test_amplify_builds_frontend_with_https_graphql_placeholder():
    text = (ROOT / "amplify.yml").read_text(encoding="utf-8")
    assert "appRoot: frontend" in text
    assert "npm run build" in text
    assert ".env.online" in text
    example = (ROOT / ".env.staging.example").read_text(encoding="utf-8")
    assert "NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://" in example
    assert "ALLOWED_ORIGINS=https://" in example
    assert "ENVIRONMENT=production" in example
    frontend_online = (ROOT / "frontend/.env.online").read_text(encoding="utf-8")
    assert "NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://13-202-125-195.sslip.io/graphql" in frontend_online
    assert "https://staging.d35tldblw1992n.amplifyapp.com" in example


def test_staging_deploy_workflow_uses_sha_not_reset_hard():
    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    text = (ROOT / ".github/workflows/deploy-staging-backend.yml").read_text(encoding="utf-8")
    assert "workflow_call:" in ci
    assert "pytest -q" in ci
    assert "npm run build" in ci
    assert "workflow_run:" in text
    assert 'workflows: ["CI"]' in text
    assert "uses: ./.github/workflows/ci.yml" in text
    assert "pytest -q" not in text
    assert "ruff check app tests" not in text
    assert "npm run typecheck" not in text
    assert text.count("actions/checkout@v5") == 1
    assert "scripts/deploy/ec2_backend_deploy.sh" in text
    assert "git reset --hard" not in text
    assert "Show staging URLs" in text
    assert "scripts/deploy/print_staging_urls.py" in text
    assert "scripts/deploy/smoke_staging_urls.py" in text
    assert "workflow_dispatch" in text
    assert "vars.STAGING_API_HOST" in text
    assert "POSTGRES_PASSWORD" not in text
    assert "skipping deploy" not in text
    smoke = (ROOT / "scripts/deploy/smoke_staging_urls.py").read_text(encoding="utf-8")
    assert "POSTGRES_PASSWORD" not in smoke
    assert "/health" in smoke
    assert "/graphql" in smoke
    script = (ROOT / "scripts/deploy/ec2_backend_deploy.sh").read_text(encoding="utf-8")
    assert "alembic upgrade head" in script
    assert "/health" in script
    assert "git reset --hard" not in script
    assert "--force-recreate nginx" in script