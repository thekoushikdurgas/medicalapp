# Production Deployment Runbook — Pharmacy Fantasy

> **Scope:** Production deployment procedure for the modular monolith (`backend/`, `frontend/`, PostgreSQL, Redis, Nginx).
> **Prerequisites:** All `P0` items in `docs/DECISION_REGISTER.md` and `docs/COMPLIANCE_CHECKLIST.md` signed off.
>
> **Staging (separate topology):** AWS staging uses **Amplify** for the Next.js UI and **EC2 + Docker** for Postgres, Redis, API, and Nginx — not this all-in-one production procedure. See [AWS staging runbook](runbooks/STAGING_AWS.md). Production cutover remains **gated** on compliance, secrets, and sign-off; staging does not replace production readiness.

---

## 1. Pre-Deployment Checklist

1. **Secrets & Environment (`.env`):**
   - Set `ENVIRONMENT=production` and `DEBUG=false`.
   - Generate a cryptographically random `SECRET_KEY` (>= 32 chars, no placeholder markers; enforced by `backend/app/core/config.py` `Settings.validate_production_secrets()`).
   - Set a strong PostgreSQL password (not in `_WEAK_DB_PASSWORDS` or `_PLACEHOLDER_SECRET_MARKERS`).
   - Set `ALLOWED_ORIGINS` to exact HTTPS origins (e.g. `https://pharmacyfantasy.com`).
   - Set `NEXT_PUBLIC_GRAPHQL_ENDPOINT` to `https://pharmacyfantasy.com/graphql`.
2. **Pre-Migration Backup:**
   - Run `scripts/db/backup_postgres.sh` and verify the encrypted backup artifact is stored off-site before applying migrations.

---

## 2. Deployment Steps

1. **Build & Start Services:**
   ```bash
   docker compose build
   docker compose up -d postgres redis
   ```
2. **Apply Database Migrations:**
   ```bash
   docker compose run --rm backend alembic upgrade head
   ```
3. **Bootstrap Initial Super Admin (First Deploy Only):**
   ```bash
   docker compose run --rm backend python -m app.scripts.create_superadmin
   ```
4. **Start Application, Worker & Proxy:**
   ```bash
   docker compose up -d backend worker frontend
   ```
   - Ensure Nginx (`infra/nginx/pharmacy-fantasy.conf`) terminates TLS and proxies `/graphql`, `/health`, and `/`.

---

## 3. Post-Deployment Verification

- `curl -f https://pharmacyfantasy.com/health` returns `200 OK` with `"database": "ok"` and `"redis": "ok"`.
- Confirm GraphiQL IDE is disabled (`graphql_ide=None` when `ENVIRONMENT=production` in `backend/app/graphql/schema.py`).
- Confirm `SecurityHeadersMiddleware` headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Cache-Control: no-store`) are present.
