# Local Development Runbook

## Prerequisites

- Git
- Docker Engine and Docker Compose plugin
- Python version compatible with `backend/pyproject.toml` (project baseline: Python 3.12+)
- Node.js version compatible with `frontend/package.json` (project baseline: Node 20+)
- Android Studio and required Android SDK/JDK for the Android app

## Setup

```bash
git clone <repository-url>
cd pharmacy-fantasy
cp .env.example .env
cp backend/.env.local.example backend/.env.local
cp frontend/.env.local.example frontend/.env.local
```

Edit `.env` and `backend/.env.local`; use local-only credentials and never reuse production secrets. Host API processes load `backend/.env.local` (Postgres `127.0.0.1:15432`, Redis `127.0.0.1:6379`). Docker Compose still uses the repo-root `.env` and service hostnames.

## Windows launcher

From the repository root, run `start.bat`. It creates `.env` from `.env.example` when needed, checks Docker, and offers hybrid, local, and full Compose modes. For local CMD processes it rewrites Docker hostnames to published host ports and points the frontend GraphQL URL at `http://localhost:8000/graphql`.

Useful defaults:
- Postgres is published on host port `15432`
- Redis is published on host port `6379`
- Local API/frontend processes must use `DATABASE_URL` pointing at `127.0.0.1:15432` and `REDIS_URL=redis://127.0.0.1:6379/0`
- Health check: `http://127.0.0.1:8000/health`
- GraphQL: `http://127.0.0.1:8000/graphql`
- Default option `1` is hybrid: Postgres/Redis in Docker, API and frontend in CMD windows

## Docker workflow

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f backend
docker compose exec backend alembic upgrade head
```

Create the initial Super Admin using the interactive setup command documented in the root README. Do not seed a known production password.

## Backend workflow

```bash
cd backend
python -m venv .venv
# Activate the virtual environment.
pip install -e '.[dev]'
# Uses backend/.env.local when PF_ENV is unset.
alembic upgrade head
uvicorn app.main:app --reload
pytest
```

## Frontend workflow

```bash
cd frontend
npm install
# next dev reads frontend/.env.local
npm run dev
```

## Android workflow

Open `apps/chemist-android/` in Android Studio, sync Gradle, select the app run configuration and use an emulator/device.

## Troubleshooting

- Check `.env` values and service health before debugging application code.
- Confirm PostgreSQL and Redis are healthy.
- Inspect `docker compose logs <service>`.
- Re-run migrations after pulling schema changes.
- If dependencies cannot be downloaded, record that tests/builds were not run; do not report them as passed.