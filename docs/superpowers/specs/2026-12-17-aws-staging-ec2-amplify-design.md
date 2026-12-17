# Staging deploy: EC2 micro + Amplify

Date: 2026-12-17  
Status: approved 2026-12-17  
Environment: staging/demo only

## Intent

Put Pharmacy Fantasy on a low-cost AWS staging split:

- Backend, PostgreSQL, Redis, and Docker on one EC2 micro instance
- Next.js frontend on AWS Amplify Hosting
- Git workflow that can deploy those two surfaces independently after CI

This is a staging/demo environment. It is not a live chemist production cutover.

## Goals

- Staff and chemist web UI reachable on an Amplify HTTPS URL
- GraphQL, health, and bill-upload API reachable on an HTTPS API URL
- Postgres and Redis run in Docker on the EC2 host and stay off the public internet
- Frontend builds from `frontend/` in the monorepo
- `main` is protected; CI must pass before deploy
- Amplify deploys frontend on `main`; backend deploy is a separate GitHub Action to EC2
- Staging secrets are unique and never committed

## Non-goals

- Production traffic, custom pharmacy domains, or real customer data
- RDS, ElastiCache, ECS, or multi-AZ
- Putting Next.js back on the EC2 box
- Android app distribution
- Changing RBAC, stock, invoice, or delivery business rules
- Demo seed passwords in staging unless an operator explicitly runs seed later

## Anti-goals

- `git pull` / `git reset --hard` on the EC2 host as the deploy method
- Public Postgres `5432` or Redis `6379`
- HTTP API called from the HTTPS Amplify site
- Committing `.env`, private keys, or real credentials
- Deploying the current dirty laptop working tree without a reviewed commit

## Constraints from the current repo

- Modular monolith: FastAPI + Strawberry GraphQL, Next.js 14, Postgres, Redis
- Compose today also builds a frontend container; staging EC2 must not run it
- Browser client uses `NEXT_PUBLIC_GRAPHQL_ENDPOINT` and strips `/graphql` for `/api/bills`
- CORS uses exact `ALLOWED_ORIGINS` and `allow_credentials=True`
- Access token is stored in `sessionStorage` and sent as `Authorization: Bearer`
- Production settings reject placeholder secrets
- GraphiQL is disabled only when `ENVIRONMENT=production`
- Bill files currently land on local disk under `uploads/`
- Nginx config currently proxies `/` to the frontend container
- CI exists at `.github/workflows/ci.yml`; there is no CD workflow
- Reference deploy docs still describe all-in-one EC2 and `git reset --hard`; those instructions are not the staging method
- Micro instance RAM is about 1 GiB; swap is required
- `origin/main` is a single older commit; most current app code is still uncommitted locally

## Approaches considered

1. **Staging split (chosen):** EC2 micro for Docker DB/Redis/API/Nginx, Amplify for Next.js. Fits the requested topology and keeps Node off the 1 GiB host.
2. **All-in-one EC2:** Simpler same-origin hosting, but micro is likely to OOM and does not use Amplify.
3. **EC2 API + Amplify + RDS:** Safer database disk/backups, extra cost, not requested for this first staging cut.

## Topology

```
Browser
  ├─ https://<amplify-app>.amplifyapp.com     Next.js (Amplify)
  └─ https://<api-host>/graphql|/health|/api  Nginx TLS → backend:8000
                                              ├─ postgres (internal)
                                              └─ redis (internal)
```

`<api-host>` may be an Elastic IP DNS name such as `api-staging.<domain>` or a temporary hostname that still has a valid TLS certificate. Raw `http://<public-ip>:8000` is not acceptable for the Amplify frontend.

## Parts already decided

- Staging/demo first, no real customer data
- Approach A: EC2 micro + Amplify
- Frontend and backend deploy independently
- GitHub remains the source of truth (`thekoushikdurgas/medicalapp`)

## Implementation pieces

### 1. Git workflow

- Create `staging` from a cleaned commit of the intended app, not from untracked junk
- Keep `docs/1/`, browser result dumps, and local env files out of the deploy commit unless explicitly needed
- Protect `main`: PR required, CI required
- Flow: feature branch → PR → CI → merge to `staging` for first AWS cut; later promote `staging` → `main`
- Amplify watches `staging` (or `main` after promotion) and builds only `frontend/`
- Backend CD runs only when `backend/`, `docker-compose*.yml`, `infra/`, or deploy scripts change
- EC2 receives a git SHA or image tag; it does not develop on the server

Builder call: first staging deploys from a `staging` branch so `main` can stay the protected integration branch.

### 2. EC2 Compose overlay

Add a staging Compose file, for example `docker-compose.staging.yml`, that:

- Runs `postgres`, `redis`, `backend`, `worker`, `nginx`
- Does not run `frontend`
- Publishes only `80` and `443` on the host
- Keeps Postgres/Redis on the internal Docker network
- Persists `pgdata`, `redisdata`, and `uploads`
- Uses restart policies and healthchecks
- Runs backend as a single Uvicorn worker to save RAM

Add host swap (2 GiB) during provisioning.

### 3. Nginx and TLS

Staging Nginx proxies:

- `/graphql`, `/health`, `/api/` → backend
- no frontend upstream

TLS via Certbot on the API hostname. Security group: 22 from operator IP if possible, 80/443 from the world. SSH keys only.

### 4. Backend environment

On the instance, not in git:

- `ENVIRONMENT=production` so GraphiQL stays off and secret checks apply
- strong `SECRET_KEY` and Postgres password
- `ALLOWED_ORIGINS=https://<amplify-app>.amplifyapp.com` plus later custom Amplify domain
- `DATABASE_URL` and `REDIS_URL` using Docker service names
- `UPLOAD_DIR` on the persisted volume

CORS must allow Amplify because GraphQL and `/api/bills` are cross-origin.

### 5. Amplify

- App root: `frontend`
- Node 20
- Build: `npm ci` or `npm install` then `npm run build`
- Env: `NEXT_PUBLIC_GRAPHQL_ENDPOINT=https://<api-host>/graphql`
- Next.js 14 SSR hosting, not a static export, unless a later spike proves every route is static

### 6. GitHub Actions CD

Keep existing CI. Add a backend deploy workflow that:

- Runs after CI success on `staging`
- SSHs or uses SSM to the instance
- Checks out the SHA, rebuilds backend/worker, runs `alembic upgrade head`, restarts Compose
- Does not print secrets

Frontend CD is Amplify’s GitHub integration, not a second custom frontend deploy unless Amplify cannot build the monorepo.

### 7. Data and bootstrap

- First deploy: `alembic upgrade head`
- Create Super Admin with the existing interactive script and an operator-chosen password
- Do not run `seed_demo_data` on staging unless requested
- Nightly `pg_dump` to a private S3 bucket; local dumps on the same micro disk are not enough

### 8. Verification

- `https://<api-host>/health` returns database and redis `ok`
- Amplify UI loads and can log in against the staging API
- Browser network tab shows GraphQL calls to the HTTPS API host, no mixed content, no CORS errors
- Bill upload preflight succeeds from the Amplify origin
- Reboot EC2: containers and volumes come back
- CI still passes on the deploy commit

## Left to the builder

- Exact Compose overlay filename and Nginx site filename
- Whether CD uses SSH or SSM, as long as the host does not `git reset --hard`
- Temporary API hostname, as long as TLS is valid
- Amplify rewrite/header defaults that do not change auth or GraphQL behavior

## Operator inputs still required before live AWS actions

These do not change the design, but deploy cannot finish without them:

- AWS account access and region
- EC2 key pair or SSM
- API DNS name or willingness to use a temporary TLS hostname
- GitHub permission to add Amplify and Actions secrets

## Acceptance

Staging is done when Amplify serves the UI, EC2 serves the HTTPS API, login works across origins, CI gates deploys, and no secrets are in git.
