# ADR-0109: Repository baseline and monorepo layout

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-021, DEC-022 (approved 2026-12-23)

## Context

`git status` shows many pre-existing deletions (earlier backend, Android app, CI, docs). The current scaffold is health-only: FastAPI, SQLAlchemy async, Alembic, asyncpg, Redis client, Next.js 15, Expo 52, `packages/contracts`.

## Decision

1. The current scaffold (pnpm + Turborepo: `apps/web`, `apps/mobile`, `packages/contracts`, `backend/`) is the baseline. `docs/1/` and `pharmacy-fantasy/` are reference material only and are not imported.
2. Planned additions (Phase 2+): `packages/design-tokens`, generated GraphQL types, `backend/app/{identity,onboarding,credit,catalogue,procurement,inventory,orders,delivery,returns,finance,comms,governance}` as modular-monolith packages with their own repositories and services.
3. Secrets: `.env.*` and `*.pem` are ignored; `frontend/.env.online` is tracked in git history and must be untracked and rotated by the owner; `docker-compose.yml` contains a development database password literal that must move to `.env` before any shared deployment.

## Consequences

- The existing `KycStatus` type in `packages/contracts` does not match the proposed KYC states (DRAFT, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, ON_HOLD); Phase 2 aligns it.
- Pre-existing deletions are not restored by this work.

## Alternatives considered

- Restore the deleted backend: rejected, it is not part of the approved baseline and has no evidence of correctness.
