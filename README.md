# Pharmacy Fantasy

Local-first monorepo starter for the Pharmacy Fantasy B2B pharmaceutical distribution platform.

## Stack
- Web: Next.js App Router + TypeScript
- API: FastAPI + SQLAlchemy 2 async + Alembic
- Database: PostgreSQL
- Cache/queue foundation: Redis
- Mobile: Expo React Native + TypeScript
- Workspace: pnpm + Turborepo
- API contract: REST starter health endpoint; GraphQL/Strawberry is an explicit next implementation gate.

## Prerequisites
Node.js 22+, pnpm 9+, Python 3.12+, Docker Desktop, Git.

## Start locally
1. `corepack enable`
2. `pnpm install`
3. `cp .env.example .env`
4. `docker compose up -d postgres redis`
5. `pnpm dev:api`
6. In another terminal: `pnpm dev:web`
7. In another terminal: `pnpm dev:mobile`

Web: http://localhost:3000  
API: http://localhost:8000/docs  
API health: http://localhost:8000/health  
PostgreSQL: localhost:5432  
Redis: localhost:6379

## Commands
- `pnpm dev:web`
- `pnpm dev:api`
- `pnpm dev:mobile`
- `pnpm lint`
- `pnpm typecheck`
- `pnpm test`
- `pnpm build`

The starter is intentionally small and runnable. It is not a completed V1, does not contain production credentials, and does not claim that the full screen/API catalogue has been implemented.

## Source-of-truth rule
Before implementing business pages, ingest the supplied ZIP and create:
- `docs/source-audit/html-file-register.csv`
- `docs/source-audit/catalogue-981-register.csv`
- `docs/requirements/canonical-route-manifest.csv`
- `docs/architecture/screen-data-api-db-matrix.csv`
- `docs/architecture/decision-log.md`

Never infer that a prototype control is a working backend operation. Mark every item `VERIFIED`, `IMPLEMENTED_NOT_VERIFIED`, `DOCUMENTED_ONLY`, `MISSING`, `PROPOSED`, or `FUTURE`.

## Core roles
`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`.
Public, guest, shared-account, support and system access are audience/access categories, not automatic unrestricted roles.

## V1 business controls
- Chemist KYC verification gates trade pricing and ordering.
- Credit approval is separate from KYC approval.
- Warehouse scope is enforced server-side.
- Batch inventory uses FEFO allocation.
- Order reservation and payment mutations are concurrency-safe and idempotent.
- Delivery completion requires valid proof of delivery.
- Pre-invoice challan returns and post-invoice sales returns are distinct.
- GST/credit-note and ledger adjustments are auditable.
- Supplier onboarding is managed internally in V1, not a public supplier login role.
