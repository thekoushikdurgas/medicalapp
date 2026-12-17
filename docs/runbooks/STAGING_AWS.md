# AWS Staging Runbook — EC2 + Amplify

> **Scope:** Staging/demo only. No real customer data, chemist records, or production secrets in this environment.
> **Status:** Live staging is on AWS in `ap-south-1`: API `https://13-202-125-195.sslip.io` and Amplify `https://staging.d35tldblw1992n.amplifyapp.com`. Secrets stay on the host and in operator files, not in git.
> **Production:** Production deployment remains gated; see [Production deployment](../PRODUCTION_DEPLOYMENT.md). Staging uses a different topology (Amplify UI + EC2 API) and is documented here only.

## Topology

```
Browser
  ├─ https://<amplify-app>.amplifyapp.com     Next.js (AWS Amplify Hosting, HTTPS)
  └─ https://<api-host>/graphql|/health|/api  Nginx TLS on EC2 → backend:8000 (Docker)
                                              ├─ postgres (internal, no public port)
                                              └─ redis (internal, no public port)
```

- **Amplify** serves the Next.js UI over HTTPS. There is **no** frontend container on EC2 (`docker-compose.staging.yml` has no `frontend` service).
- **EC2** runs Docker Compose: `postgres`, `redis`, `backend`, `worker`, `nginx`. Only host ports **80** and **443** are published.
- **Postgres and Redis** are reachable only on the Compose network. Do **not** expose `5432` or `6379` on the security group or publish them in Compose.
- The Amplify app must call **`https://<api-host>/graphql`**. Never configure `http://<public-ip>:8000/graphql` — browsers block mixed content and port **8000** is not published on the host.

**Repo artifacts (Tasks 2–5):**

| File | Role |
| --- | --- |
| `docker-compose.staging.yml` | EC2 stack |
| `infra/nginx/pharmacy-fantasy.staging.conf` | API-only TLS reverse proxy |
| `.env.staging.example` | Non-secret env template for the EC2 host |
| `backend/.env.online.example` | Backend online template (`PF_ENV=online` loads `backend/.env.online`) |
| `frontend/.env.online` | Amplify/online GraphQL URL (`https://13-202-125-195.sslip.io/graphql`); console env overrides at build |
| `amplify.yml` | Amplify monorepo build (`appRoot: frontend`) |
| `scripts/deploy/ec2_backend_deploy.sh` | SHA-based backend deploy on the host |
| `.github/workflows/deploy-staging-backend.yml` | Backend CD after CI on `staging` |

## Git and deploy workflow

- **`main`** stays the protected integration branch (PR + CI).
- First AWS staging cut deploys from a **`staging` branch** created from a **cleaned, reviewed commit** — not from an unreviewed local working tree full of untracked junk.
- Keep `docs/1/`, browser result dumps, and local `.env` files **out** of the deploy commit unless explicitly required.
- **Frontend CD:** AWS Amplify watches the chosen branch (typically `staging`) and builds only `frontend/` per `amplify.yml`.
- **Backend CD:** `.github/workflows/ci.yml` is the single CI gate. After a successful **CI** push on `staging`, `.github/workflows/deploy-staging-backend.yml` runs once, deploys only when backend/infra/deploy paths changed, then SSHs to EC2 and runs `scripts/deploy/ec2_backend_deploy.sh` with `DEPLOY_SHA=<git sha>`. Manual `workflow_dispatch` reuses the same CI workflow instead of copying those jobs.
- **On EC2**, deploys use **`git fetch`** and **`git checkout --detach <SHA>`** — never **`git pull`** and never **`git reset --hard`** as the deploy method.

## Operator prohibitions

- Do **not** run `backend/app/scripts/seed_demo_data.py` (or `python -m app.scripts.seed_demo_data`) on staging unless an operator **explicitly** requests demo seed data later.
- Do **not** commit `.env`, SSH private keys, or real secrets to git.
- Do **not** publish backend port **8000** on the host security group or in Compose overrides.
- Staging is for **demo/staging** use only — no real customer data.

## 1. Provision EC2

1. Launch **Ubuntu** on a **micro** (or similar) instance in the chosen AWS region.
2. Attach an **Elastic IP** (recommended) and point **`api-host`** DNS (e.g. `api-staging.example.com`) at that IP before TLS issuance.
3. **Security group:**
   - **22/tcp** — SSH from the operator IP if possible (not `0.0.0.0/0` unless unavoidable).
   - **80/tcp** and **443/tcp** — from the internet (ACME and HTTPS API).
   - Do **not** open Postgres, Redis, or application port 8000.
4. SSH with keys only (no password auth).
5. Install **Docker Engine** and the **Docker Compose** plugin (distribution packages or official Docker docs).
6. Add **2 GiB swap** (micro instances have ~1 GiB RAM; swap reduces OOM risk during builds):

   ```bash
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```

7. Clone the repository to **`/opt/pharmacyfantasy`** and check out the intended **`staging`** commit or branch tip:

   ```bash
   sudo mkdir -p /opt/pharmacyfantasy
   sudo chown "$USER":"$USER" /opt/pharmacyfantasy
   git clone <repository-url> /opt/pharmacyfantasy
   cd /opt/pharmacyfantasy
   git fetch origin staging
   git checkout staging   # or: git checkout --detach <reviewed-sha>
   ```

## 2. Configure environment on the host

From `/opt/pharmacyfantasy`:

```bash
cp .env.staging.example .env
cp backend/.env.online.example backend/.env.online
chmod 600 .env backend/.env.online
```

Edit `.env` and `backend/.env.online` and replace every placeholder. Compose still interpolates `POSTGRES_PASSWORD` from the repo-root `.env`. Set `PF_ENV=online` if a host process should load `backend/.env.online` instead of the local profile.

- `SECRET_KEY` — generate with `openssl rand -hex 32` (must pass production secret validation because `ENVIRONMENT=production`).
- `POSTGRES_PASSWORD` and matching password in `DATABASE_URL`.
- `ALLOWED_ORIGINS` — set to the **exact** Amplify HTTPS origin (e.g. `https://<branch>.<app-id>.amplifyapp.com`). Update again after Amplify provides the real URL (see §5).
- Other keys per `.env.staging.example`; `DATABASE_URL` / `REDIS_URL` use Docker service names `postgres` and `redis`.

**Never commit `.env`.**

## 3. TLS bootstrap (chicken-and-egg)

Staging Nginx (`infra/nginx/pharmacy-fantasy.staging.conf`) terminates TLS on **443** using:

- `/etc/letsencrypt/live/pharmacyfantasy-api/fullchain.pem`
- `/etc/letsencrypt/live/pharmacyfantasy-api/privkey.pem`

Those paths come from the Compose **`letsencrypt`** volume mounted read-only into the `nginx` container. **Nginx will not start** until those certificate files exist inside that volume.

**Do not** “fix” this by publishing **8000** on the host. Pre-TLS checks use **port 80** only (`location /health` proxies to the backend before other HTTP paths redirect to HTTPS).

### Recommended first-time sequence

1. Start data and API services **without** Nginx:

   ```bash
   cd /opt/pharmacyfantasy
   docker compose -f docker-compose.staging.yml up -d postgres redis
   docker compose -f docker-compose.staging.yml run --rm backend alembic upgrade head
   docker compose -f docker-compose.staging.yml up -d backend worker
   ```

2. Issue a Let’s Encrypt certificate into the **`letsencrypt`** volume (API DNS must already point at this host). Example using **standalone** Certbot while nothing else binds port 80:

   ```bash
   docker compose -f docker-compose.staging.yml stop nginx 2>/dev/null || true
   docker run --rm -p 80:80 \
     -v pharmacyfantasy_letsencrypt:/etc/letsencrypt \
     -v pharmacyfantasy_certbot_www:/var/www/certbot \
     certbot/certbot certonly --standalone \
     -d <api-host> \
     --email <ops-email> --agree-tos --non-interactive
   ```

   Adjust volume names if your Compose project name differs (`docker volume ls` → `*_letsencrypt`, `*_certbot_www`). The certificate **live** directory name must be **`pharmacyfantasy-api`** to match the Nginx config (use Certbot’s `--cert-name pharmacyfantasy-api` if your hostname would otherwise produce a different directory name).

   Alternatively, place operator-provided PEM files into the volume with the same paths before starting Nginx.

3. Start the full stack (or Nginx after certs exist):

   ```bash
   docker compose -f docker-compose.staging.yml up -d --build
   ```

4. Verify **HTTP** health before relying on HTTPS (optional smoke during bootstrap):

   ```bash
   curl -sS "http://<api-host>/health"
   ```

   Expect JSON with `"database":"ok"` and `"redis":"ok"` when dependencies are healthy (`backend/app/main.py` returns **200** only when both are `ok`, otherwise **503**).

5. Renewals: schedule **`certbot renew`** (webroot or standalone) before expiry; reload Nginx after renew. Port **80** must continue to serve `/.well-known/acme-challenge/` via `certbot_www` for webroot renewal while Nginx is running.

## 4. Ongoing backend operations on EC2

**First time on this host:** Finish [§3 TLS bootstrap](#3-tls-bootstrap-chicken-and-egg) first — env file, postgres/redis, `alembic upgrade head`, certificates in the **`letsencrypt`** volume (`pharmacyfantasy-api` PEMs). **Do not** run the full-stack command below before certs exist; Nginx will fail on missing `fullchain.pem` / `privkey.pem`. Use §3 step 3 for the initial `up -d --build` after TLS is ready.

After certificates are in place, rebuild and start all services (or repeat after infra/config changes):

```bash
docker compose -f docker-compose.staging.yml up -d --build
```

Later backend deploys on the host (also used by GitHub Actions via `DEPLOY_SHA`):

```bash
DEPLOY_SHA=<git-sha> bash scripts/deploy/ec2_backend_deploy.sh
```

The script builds `backend` and `worker`, runs migrations, recreates Nginx so it picks up the new backend container IP, and gates on **`/health`** returning HTTP **200** (HTTP or HTTPS on loopback depending on whether the cert marker file exists in the Nginx container).

## 5. Connect AWS Amplify

1. In **Amplify Hosting**, connect the GitHub repository.
2. Select the **`staging`** branch (or the branch chosen for the first cut).
3. Monorepo **`appRoot`:** `frontend` (see root `amplify.yml`). Do **not** convert the app to static export unless a later spike proves every route is static; Next.js 14 SSR should use Amplify’s default SSR artifact layout (`baseDirectory: .next`).
4. Set **Node.js 20** in the Amplify build settings if not inferred from the project.
5. **Environment variable** (Amplify console → Environment variables):

   - `NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://<api-host>/graphql`

   `frontend/.env.online` is the committed online GraphQL URL (`https://13-202-125-195.sslip.io/graphql`). Amplify copies it to `.env.production` before `npm run build`. The Amplify console value overrides that file when set.

6. Trigger a build and note the **Amplify HTTPS URL**.

7. On EC2, set **`ALLOWED_ORIGINS`** in `.env` to that **exact** origin (scheme + host, no trailing path). Recreate the backend so CORS picks up the change:

   ```bash
   docker compose -f docker-compose.staging.yml up -d --force-recreate backend
   ```

## 6. GitHub Actions secrets (backend CD)

In the GitHub repository, add **Actions secrets** (values are operator-specific; never commit them):

| Secret | Purpose |
| --- | --- |
| `STAGING_EC2_HOST` | EC2 public IP or DNS |
| `STAGING_EC2_USER` | SSH user (e.g. `ubuntu`) |
| `STAGING_EC2_SSH_KEY` | Private key for deploy SSH |

Also add these **Actions variables** (public URLs, not secrets):

| Variable | Purpose |
| --- | --- |
| `STAGING_API_HOST` | API hostname, e.g. `api-staging.example.com` |
| `STAGING_FRONTEND_URL` | Amplify HTTPS origin, e.g. `https://staging.<app-id>.amplifyapp.com` |
| `STAGING_AMPLIFY_APP_ID` | Optional Amplify app id used when `STAGING_FRONTEND_URL` is empty |

Add these secrets only **after** [§3 TLS bootstrap](#3-tls-bootstrap-chicken-and-egg) has placed the `pharmacyfantasy-api` PEMs in the `letsencrypt` volume. The deploy script starts Nginx; missing certs make that step fail. After secrets exist, pushing to **`staging`** with the workflow path filters, or running **workflow_dispatch**, runs CI and deploys via `appleboy/ssh-action` + `ec2_backend_deploy.sh`. Missing `STAGING_EC2_*` secrets fail the deploy job. After a successful SSH deploy, the workflow smoke-tests public `/health`, `/graphql`, and Amplify `/login`. The final **Show staging URLs** step writes the frontend, API, GraphQL, bill-upload, Postgres, and Redis table to the Actions log and job summary. Database passwords are never printed.

## 7. Create Super Admin (interactive)

Run once per fresh database. Requires migrations applied (§3 step 1) and a running stack (`backend` up on the Compose network). Requires a TTY for prompts:

```bash
docker compose -f docker-compose.staging.yml run --rm -it backend python -m app.scripts.create_superadmin
```

The script refuses to create a second Super Admin if one already exists (`backend/app/scripts/create_superadmin.py`).

## 8. Smoke tests

Run after TLS, Amplify build, and `ALLOWED_ORIGINS` update.

| Check | Expected |
| --- | --- |
| `curl -sS https://<api-host>/health` | HTTP **200**; JSON like `"status":"ok"` with **`checks.database":"ok"`** and **`checks.redis":"ok"`** (both under a `checks` object — not top-level `database` / `redis` keys) |
| GraphQL | `POST https://<api-host>/graphql` with body `{"query":"{ __typename }"}` → `{"data":{"__typename":"Query"}}` (no auth required for introspection-style smoke) |
| Amplify UI | `https://<amplify-url>/login` loads (**200**) |
| Browser network | GraphQL requests go to **`https://<api-host>/graphql`**, not `http://<ip>:8000/graphql` (no mixed content) |
| CORS | From the Amplify origin, `OPTIONS`/`POST` to `/graphql` (and bill upload to `/api/bills/upload` if exercised) succeed with credentials/`Authorization` as configured |
| Login | Sign in from Amplify against staging API with no CORS errors |

## 9. Database backup (staging)

Micro-instance local disk is **not** sufficient as the only backup target. Schedule a **nightly** logical backup (e.g. `pg_dump --format=custom`) from the `postgres` container, encrypt if policy requires, and upload to a **private S3 bucket** with restricted IAM. Follow principles in [Database backup and restore](DATABASE_BACKUP_RESTORE.md). Record job success, timestamp, and checksum.

Example pattern (adapt container name and credentials handling):

```bash
docker compose -f docker-compose.staging.yml exec -T postgres \
  pg_dump -U pharmacy --format=custom --no-owner pharmacy_fantasy \
  > "/tmp/pharmacy_fantasy-$(date -u +%Y%m%d).dump"
# Encrypt and aws s3 cp to a private bucket (operator-defined bucket and IAM).
```

## 10. What is not done in git alone

Operator AWS cut (provision, DNS, live secrets, Amplify app, first login verification) is **Task 7** in the implementation plan and requires credentials not stored in the repository. Completing this runbook in git does not prove a live environment until those steps succeed.

## Related docs

- Design: [AWS staging EC2 + Amplify](../superpowers/specs/2026-12-17-aws-staging-ec2-amplify-design.md)
- Implementation plan: [2026-12-17-aws-staging-ec2-amplify](../superpowers/plans/2026-12-17-aws-staging-ec2-amplify.md)
- Local dev (different stack): [Local development](LOCAL_DEVELOPMENT.md)
