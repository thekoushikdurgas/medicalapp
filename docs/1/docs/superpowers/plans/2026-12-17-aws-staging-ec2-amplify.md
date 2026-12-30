# AWS Staging EC2 + Amplify Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a staging/demo split: Next.js on Amplify, Dockerized Postgres/Redis/API/Nginx on one EC2 micro, with a git workflow that deploys those surfaces independently after CI.

**Architecture:** Amplify builds `frontend/` and calls `https://<api-host>/graphql`. EC2 runs `docker-compose.staging.yml` with no frontend container. Nginx terminates TLS and proxies `/graphql`, `/health`, and `/api/` to the backend. GitHub Actions keep current CI and add a backend deploy that checks out a SHA on the host instead of `git reset --hard`.

**Tech Stack:** Docker Compose, Nginx, Certbot, FastAPI, Next.js 14, AWS Amplify Hosting, GitHub Actions, PostgreSQL 16, Redis 7.

**Spec:** `docs/superpowers/specs/2026-12-17-aws-staging-ec2-amplify-design.md`

## Global Constraints

- Staging/demo only; no real customer data.
- Approach A: EC2 micro for DB/Redis/API/Nginx, Amplify for Next.js.
- Do not run the frontend container on the micro instance.
- Postgres and Redis stay off the public internet; host publishes only `80` and `443`.
- Amplify is HTTPS, so the API URL must be HTTPS. Raw `http://<public-ip>:8000` is not acceptable.
- `ALLOWED_ORIGINS` must include the exact Amplify origin.
- `ENVIRONMENT=production` on staging so GraphiQL stays off and secret checks apply.
- Staging secrets are unique and never committed.
- Do not use `git pull` / `git reset --hard` on EC2 as the deploy method.
- Do not deploy the dirty laptop working tree without a reviewed commit.
- Keep `docs/1/`, browser result dumps, and local env files out of the deploy commit unless explicitly needed.
- Do not run `seed_demo_data` on staging unless an operator later requests it.
- First staging deploys from a `staging` branch; `main` stays the protected integration branch.
- Backend CD runs only when `backend/`, `docker-compose*.yml`, `infra/`, or deploy scripts change.
- Single Uvicorn worker on the micro instance.
- Bill uploads persist on a Docker volume under `uploads/`.

## Review Focus

- Amplify page calling `http://<ip>:8000/graphql`: browser must fail mixed content; docs and Amplify env must require `https://<api-host>/graphql`.
- Browser `OPTIONS`/`POST` from the Amplify origin to `/graphql` and `/api/bills/upload`: CORS must allow that exact origin with credentials and `Authorization`.
- `docker compose -f docker-compose.staging.yml config`: must not publish `5432`, `6379`, `8000`, or `3000`, and must not define a `frontend` service.
- Staging Nginx `/`: must not proxy to a frontend upstream; unknown UI paths belong on Amplify.
- Deploy workflow on a failed health check: must leave the previous backend container running or fail the job without printing secrets.

---

## File map

| Path | Responsibility |
|---|---|
| `backend/tests/test_staging_deploy_contract.py` | Contract tests for staging Compose, Nginx, Amplify, workflow |
| `docker-compose.staging.yml` | EC2 staging services: postgres, redis, backend, worker, nginx |
| `infra/nginx/pharmacy-fantasy.staging.conf` | TLS reverse proxy for API paths only |
| `amplify.yml` | Monorepo Amplify build for `frontend/` |
| `.env.staging.example` | Non-secret staging env template |
| `scripts/deploy/ec2_backend_deploy.sh` | SHA checkout, rebuild, migrate, health gate |
| `.github/workflows/deploy-staging-backend.yml` | Backend CD after CI on `staging` |
| `docs/runbooks/STAGING_AWS.md` | Operator runbook |
| `docs/INDEX.md`, `CHANGELOG.md`, `docs/IMPLEMENTATION_STATUS.md` | Status and navigation |

Local `docker-compose.yml` stays the developer stack and is not replaced.

---

### Task 1: Staging contract tests

**Files:**
- Create: `backend/tests/test_staging_deploy_contract.py`

**Interfaces:**
- Consumes: repo-root files listed in later tasks
- Produces: pytest names `test_staging_compose_hides_data_ports_and_frontend`, `test_staging_nginx_proxies_api_paths_only`, `test_amplify_builds_frontend_with_https_graphql_placeholder`, `test_staging_deploy_workflow_uses_sha_not_reset_hard`

- [ ] **Step 1: Write the failing contract tests**

```python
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
    assert "frontend_upstream" not in text
    assert "proxy_pass http://frontend" not in text


def test_amplify_builds_frontend_with_https_graphql_placeholder():
    text = (ROOT / "amplify.yml").read_text(encoding="utf-8")
    assert "appRoot: frontend" in text
    assert "npm run build" in text
    example = (ROOT / ".env.staging.example").read_text(encoding="utf-8")
    assert "NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://" in example
    assert "ALLOWED_ORIGINS=https://" in example
    assert "ENVIRONMENT=production" in example


def test_staging_deploy_workflow_uses_sha_not_reset_hard():
    text = (ROOT / ".github/workflows/deploy-staging-backend.yml").read_text(encoding="utf-8")
    assert "scripts/deploy/ec2_backend_deploy.sh" in text
    assert "git reset --hard" not in text
    script = (ROOT / "scripts/deploy/ec2_backend_deploy.sh").read_text(encoding="utf-8")
    assert "alembic upgrade head" in script
    assert "/health" in script
    assert "git reset --hard" not in script
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py -q`  
Expected: FAIL because the staging files do not exist yet.

- [ ] **Step 3: Commit**

```bash
git add backend/tests/test_staging_deploy_contract.py
git commit -m "test: add staging deploy contract checks"
```

Only commit if the operator asked for commits.

---

### Task 2: Staging Compose overlay

**Files:**
- Create: `docker-compose.staging.yml`
- Modify: `backend/Dockerfile` only if a non-root user is required for the contract; otherwise leave the current image and keep one Uvicorn worker
- Test: `backend/tests/test_staging_deploy_contract.py`

**Interfaces:**
- Consumes: existing `backend/Dockerfile`, `.env` on the host
- Produces: services `postgres`, `redis`, `backend`, `worker`, `nginx`; volumes `pgdata`, `redisdata`, `uploads`, `certbot_www`, `letsencrypt`

- [ ] **Step 1: Create `docker-compose.staging.yml`**

Required behavior:
- `postgres` image `postgres:16-alpine`, no host ports, healthcheck `pg_isready -U pharmacy -d pharmacy_fantasy`
- `redis` image `redis:7-alpine`, no host ports
- `backend` build `./backend`, `env_file: .env`, internal `DATABASE_URL` `@postgres:5432`, `REDIS_URL` `redis://redis:6379/0`, command `uvicorn app.main:app --host 0.0.0.0 --port 8000`, volume `uploads:/app/uploads`, no host `8000`
- `worker` same image/env, command `python -m app.workers.notification_worker`, restart unless-stopped
- `nginx` image `nginx:1.27-alpine`, ports `80:80` and `443:443`, mounts staging conf, certs, depends on healthy backend
- named volumes for pg, redis, uploads, certbot webroot, letsencrypt

- [ ] **Step 2: Re-run the compose contract test**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py::test_staging_compose_hides_data_ports_and_frontend -q`  
Expected: PASS

- [ ] **Step 3: Validate Compose renders**

Run: `docker compose -f docker-compose.staging.yml config`  
Expected: exit 0. If Docker is unavailable, record that this command was not run.

- [ ] **Step 4: Commit** if requested.

---

### Task 3: Staging Nginx API proxy

**Files:**
- Create: `infra/nginx/pharmacy-fantasy.staging.conf`
- Test: `backend/tests/test_staging_deploy_contract.py`

**Interfaces:**
- Consumes: backend service name `backend` on port `8000`
- Produces: HTTPS proxy for `/graphql`, `/health`, `/api/`

- [ ] **Step 1: Write `infra/nginx/pharmacy-fantasy.staging.conf`**

Required behavior:
- port 80 serves ACME challenge from `/var/www/certbot` and redirects other traffic to HTTPS
- port 443 uses `/etc/letsencrypt/live/pharmacyfantasy-api/fullchain.pem` and `privkey.pem`
- `client_max_body_size 10M`
- proxy `/graphql`, `/health`, `/api/` to `http://backend:8000`
- `/` returns `404` with body `Pharmacy Fantasy API` so the UI is not served from EC2
- keep the existing security headers from `infra/nginx/pharmacy-fantasy.conf`

- [ ] **Step 2: Run the Nginx contract test**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py::test_staging_nginx_proxies_api_paths_only -q`  
Expected: PASS

- [ ] **Step 3: Commit** if requested.

---

### Task 4: Amplify monorepo build and staging env template

**Files:**
- Create: `amplify.yml`
- Create: `.env.staging.example`
- Modify: `.gitignore` to keep `.env.staging.example` tracked (`!.env.staging.example`) while ignoring `.env.staging`
- Test: `backend/tests/test_staging_deploy_contract.py`

**Interfaces:**
- Consumes: `frontend/package.json` scripts `build` and `start`
- Produces: Amplify `appRoot: frontend`; template keys `ENVIRONMENT`, `SECRET_KEY`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `REDIS_URL`, `ALLOWED_ORIGINS`, `NEXT_PUBLIC_GRAPHQL_ENDPOINT`

- [ ] **Step 1: Create `amplify.yml`**

```yaml
version: 1
applications:
  - appRoot: frontend
    frontend:
      phases:
        preBuild:
          commands:
            - npm ci
        build:
          commands:
            - npm run build
      artifacts:
        baseDirectory: .next
        files:
          - "**/*"
      cache:
        paths:
          - node_modules/**/*
          - .next/cache/**/*
```

If Amplify Next.js SSR requires a different artifact layout, keep `appRoot: frontend` and `npm run build`, and follow Amplify’s Next.js 14 hosting defaults rather than converting the app to a static export.

- [ ] **Step 2: Create `.env.staging.example`**

Use placeholders only:

```ini
APP_NAME=Pharmacy Fantasy
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=replace-with-openssl-rand-hex-32
POSTGRES_PASSWORD=replace-with-unique-db-password
DATABASE_URL=postgresql+asyncpg://pharmacy:replace-with-unique-db-password@postgres:5432/pharmacy_fantasy
REDIS_URL=redis://redis:6379/0
ALLOWED_ORIGINS=https://replace-with-amplify-app.amplifyapp.com
NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://replace-with-api-host/graphql
UPLOAD_DIR=/app/uploads
```

The production secret validator will reject these placeholders at runtime; that is intended. Operators replace them on the host.

- [ ] **Step 3: Run the Amplify/env contract test**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py::test_amplify_builds_frontend_with_https_graphql_placeholder -q`  
Expected: PASS

- [ ] **Step 4: Run frontend production build**

Run: `cd frontend && npm run build`  
Expected: PASS. This proves Amplify’s build command works locally.

- [ ] **Step 5: Commit** if requested.

---

### Task 5: Backend deploy script and GitHub Action

**Files:**
- Create: `scripts/deploy/ec2_backend_deploy.sh`
- Create: `.github/workflows/deploy-staging-backend.yml`
- Test: `backend/tests/test_staging_deploy_contract.py`

**Interfaces:**
- Consumes: `DEPLOY_SHA`, host repo directory `/opt/pharmacyfantasy`, Compose file `docker-compose.staging.yml`
- Produces: migrated backend on the SHA; `/health` gate; non-zero exit on failure

- [ ] **Step 1: Write `scripts/deploy/ec2_backend_deploy.sh`**

Script behavior:
- `set -euo pipefail`
- require `DEPLOY_SHA`
- `cd /opt/pharmacyfantasy`
- `git fetch origin "$DEPLOY_SHA"` then `git checkout --detach "$DEPLOY_SHA"`
- `docker compose -f docker-compose.staging.yml build backend worker`
- `docker compose -f docker-compose.staging.yml up -d postgres redis`
- `docker compose -f docker-compose.staging.yml run --rm backend alembic upgrade head`
- `docker compose -f docker-compose.staging.yml up -d backend worker nginx`
- retry `curl -fsS https://127.0.0.1/health` or `http://127.0.0.1/health` according to whether certs exist; fail if health never returns 200
- never echo `.env` or AWS keys
- do not run `git reset --hard`

- [ ] **Step 2: Write `.github/workflows/deploy-staging-backend.yml`**

Required behavior:
- trigger on push to `staging` for paths `backend/**`, `docker-compose.staging.yml`, `infra/**`, `scripts/deploy/**`, and this workflow file
- job needs successful equivalent of current CI, or reuses those checks
- uses secrets `STAGING_EC2_HOST`, `STAGING_EC2_USER`, `STAGING_EC2_SSH_KEY`
- copies or SSHs and runs `DEPLOY_SHA=${{ github.sha }} bash scripts/deploy/ec2_backend_deploy.sh`
- does not contain `git reset --hard`

- [ ] **Step 3: Run the workflow contract test and the full contract file**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py -q`  
Expected: PASS

- [ ] **Step 4: Commit** if requested.

---

### Task 6: Staging runbook and repo docs

**Files:**
- Create: `docs/runbooks/STAGING_AWS.md`
- Modify: `docs/INDEX.md`
- Modify: `CHANGELOG.md`
- Modify: `docs/IMPLEMENTATION_STATUS.md`
- Modify: `docs/PRODUCTION_DEPLOYMENT.md` with a pointer that staging Amplify+EC2 is documented separately and production remains gated

**Interfaces:**
- Consumes: Tasks 2–5 filenames and env keys
- Produces: operator steps for provision, first deploy, Amplify connect, smoke test, backup

- [ ] **Step 1: Write `docs/runbooks/STAGING_AWS.md`**

Include:
- topology reminder
- EC2 Ubuntu + Docker + 2 GiB swap
- security group 22/80/443
- copy `.env.staging.example` to `.env` and replace secrets
- first `docker compose -f docker-compose.staging.yml up -d --build`
- Certbot for the API hostname
- Amplify: connect repo, set `NEXT_PUBLIC_GRAPHQL_ENDPOINT`, Node 20
- update `ALLOWED_ORIGINS` to the real Amplify URL and recreate backend
- create Super Admin with `docker compose -f docker-compose.staging.yml run --rm backend python -m app.scripts.create_superadmin`
- smoke: health, GraphQL `__typename`, Amplify login page, CORS
- nightly dump note to private S3
- explicit ban on demo seed unless requested
- explicit ban on `git reset --hard`

- [ ] **Step 2: Link the runbook from `docs/INDEX.md` under operations**

- [ ] **Step 3: Update changelog and implementation status**

Status line: staging AWS artifacts implemented; live AWS cut unverified until operator credentials and DNS exist.

- [ ] **Step 4: Re-run contract tests**

Run: `cd backend && python -B -m pytest -p no:cacheprovider tests/test_staging_deploy_contract.py -q`  
Expected: PASS

- [ ] **Step 5: Commit** if requested.

---

### Task 7: Operator AWS cut (blocked on credentials)

**Files:**
- None in git besides secret values stored in GitHub/Amplify/EC2

**Interfaces:**
- Consumes: Tasks 2–6 artifacts on the `staging` branch
- Produces: live staging URLs

This task cannot finish from the laptop alone.

- [ ] **Step 1: Confirm operator inputs**

Need: AWS account/region, EC2 key or SSM, API DNS name, GitHub permission for Amplify and Actions secrets.

- [ ] **Step 2: Provision EC2 micro, install Docker, create swap, clone repo to `/opt/pharmacyfantasy`**

- [ ] **Step 3: Create `.env` from the template with unique secrets and placeholder Amplify origin, start staging Compose, issue TLS cert**

- [ ] **Step 4: Create Amplify app from `staging`, set GraphQL HTTPS URL, wait for build**

- [ ] **Step 5: Set `ALLOWED_ORIGINS` to the Amplify URL, recreate backend, create Super Admin**

- [ ] **Step 6: Smoke test**

Expected:
- `https://<api-host>/health` → 200 and database/redis `ok`
- Amplify `/login` → 200
- login from Amplify succeeds with no CORS or mixed-content errors

- [ ] **Step 7: Add GitHub deploy secrets and confirm the backend workflow can SSH**

If credentials are missing, stop after Task 6 and report Task 7 as blocked.

---

## Self-review notes

- Spec git workflow: Tasks 5–7
- Spec Compose overlay: Task 2
- Spec Nginx/TLS: Tasks 3 and 7
- Spec backend env/CORS: Tasks 4 and 7
- Spec Amplify: Tasks 4 and 7
- Spec Actions CD: Task 5
- Spec data/bootstrap/backup: Tasks 6–7
- Spec verification: Tasks 1, 6, 7
- Review Focus items each map to a contract test or Task 7 smoke check
