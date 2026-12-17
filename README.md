# Pharmacy Fantasy

**Pharmacy Fantasy** is a B2B pharmaceutical wholesale ordering and distribution platform for connecting approved retail chemists, suppliers/stockists, warehouse operations and delivery staff.

> **Repository status:** This repository is a starter codebase and documentation baseline. A scaffolded folder, route or document does not imply that the associated workflow is implemented or production-ready. See [Implementation Status](docs/IMPLEMENTATION_STATUS.md).

## Product scope

- 24×7 digital catalogue discovery and order placement for approved chemists.
- Hybrid supply model: central warehouse plus multiple stockists/suppliers.
- Supplier offers and price lists are separate from verified physical inventory.
- Batch-level stock, expiry tracking, quarantine and FEFO allocation.
- Warehouse picking, packing, challans, delivery assignment and proof of delivery.
- GST invoices, credit notes, advance payments, payments and customer ledgers.
- Five internal roles with server-enforced permissions.
- Chemist Android client and staff/admin web portal; supplier portal is part of the target product.

## Monorepo map

| Path | Responsibility |
|---|---|
| `backend/` | FastAPI, Strawberry GraphQL, SQLAlchemy async, Alembic and domain services |
| `frontend/` | Next.js + TypeScript staff/admin web application |
| `apps/chemist-android/` | Kotlin + Jetpack Compose chemist app scaffold |
| `infra/` | Container, proxy, monitoring and infrastructure configuration |
| `scripts/` | Development, database, quality and release helpers |
| `docs/` | Product, architecture, API, security, operations and user documentation |

## Roles

`SUPER_ADMIN`, `ADMIN` (Operations Admin), `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`.

Suppliers/stockists are external business actors and are not one of these five internal roles. Supplier portal authentication and tenant boundaries must be designed separately.

## Architecture baseline

- Modular monolith for V1; keep domain boundaries explicit.
- PostgreSQL is the source of truth for orders, stock, batches, invoices and ledgers.
- Redis is supporting infrastructure for cache, jobs and messaging; it is not the source of truth.
- FastAPI + Strawberry GraphQL backend.
- Next.js + TypeScript + Apollo Client staff portal.
- Kotlin + Jetpack Compose chemist client.
- Money and tax calculations use decimal/numeric types, never binary floating point.
- Inventory reservations and financial posting are transactional.
- Business rules belong in domain/service layers, not UI components or GraphQL resolvers.

## Quick start

1. Install Docker Engine and Docker Compose.
2. Copy `.env.example` to `.env`, `backend/.env.local.example` to `backend/.env.local`, and `frontend/.env.local.example` to `frontend/.env.local`. Online templates are `backend/.env.online.example` and `frontend/.env.online`.
3. Replace every development placeholder and generate unique secrets.
4. Start the local stack. On Windows, double-click `start.bat` and choose an option (default is hybrid: Postgres/Redis in Docker, API and frontend in CMD windows). Or run:
   ```bash
   docker compose up --build -d
   ```
5. Apply database migrations (`start.bat` options 1, 2, 7, 8, 9, 10, 11, 12 and 13 do this automatically):
   ```bash
   docker compose exec backend alembic upgrade head
   ```
6. Create the first Super Admin using the repository's interactive setup command:
   ```bash
   docker compose exec backend python -m app.scripts.create_superadmin
   ```
7. Open:
   - Web: `http://localhost:3000`
   - API health: `http://localhost:8000/health`
   - GraphQL: `http://localhost:8000/graphql`

Host ports used by Compose: Postgres `15432`, Redis `6379`, API `8000`, web `3000`.

Check [Local Development](docs/runbooks/LOCAL_DEVELOPMENT.md) for prerequisites and troubleshooting. Confirm actual command availability against the current `backend/pyproject.toml` and `frontend/package.json` before running commands after dependency changes.

## Critical business invariants

1. A chemist must be approved before placing an order.
2. A supplier offer or uploaded price list is not physical stock.
3. Stock becomes sellable only after physical receipt, verification and acceptance.
4. Expired, recalled, damaged, quarantined or otherwise blocked batches cannot be allocated.
5. FEFO allocation must be atomic and protected against concurrent orders.
6. Chemists see sellable availability indicators, not exact internal warehouse quantity, purchase cost or margin.
7. Credit checks must be enforced server-side at order submission and financial posting.
8. Invoice and ledger records are corrected through auditable reversal/credit-note flows, not silent edits.
9. Delivery completion requires validated proof of delivery.
10. Customers and suppliers may only access records within their authorized scope.

## Documentation entry points

- [Documentation index](docs/INDEX.md)
- [Product requirements](docs/PRODUCT_REQUIREMENTS.md)
- [Business workflows](docs/BUSINESS_WORKFLOWS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database guide](docs/DATABASE_GUIDE.md)
- [API conventions](docs/api/GRAPHQL_CONVENTIONS.md)
- [Security policy](SECURITY.md)
- [Threat model](docs/security/THREAT_MODEL.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Implementation status](docs/IMPLEMENTATION_STATUS.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)

## Quality gates

Backend:
```bash
cd backend
pytest
```

Frontend:
```bash
cd frontend
npm run lint
npm run typecheck
npm run build
```

Android: open `apps/chemist-android/` in Android Studio, sync Gradle and run unit/instrumentation tests on supported SDKs.

Do not mark a feature complete until its implementation, automated tests, authorization checks, migration and relevant user documentation are verified.

## Project documentation policy

Keep documentation close to the code it describes. Update the relevant docs and `CHANGELOG.md` in the same pull request as a material behavior, schema, permission or operational change. Use an ADR for decisions that affect architecture or business invariants.

## Local demo users

Seed accounts for local development are created by `python -m app.scripts.seed_demo_data` (see [Local Development](docs/runbooks/LOCAL_DEVELOPMENT.md)). Do not commit real credentials.