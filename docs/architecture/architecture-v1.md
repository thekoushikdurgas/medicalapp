# Architecture overview v1 (Phase 1)

Status: `APPROVED` (owner approval 2026-12-23). Complements `initial-architecture.md` (kept unchanged). Decisions are in `adr/`. No component below is claimed to exist unless the "Today" column says so.

## 1. Context

```mermaid
flowchart LR
  subgraph Clients
    W[Next.js web<br/>public, auth, SA, OA, WH]
    M[Expo app<br/>SHOPKEEPER, DELIVERY]
  end
  subgraph Backend[FastAPI modular monolith]
    G[GraphQL /graphql<br/>Strawberry]
    R[REST edge<br/>health, files, webhooks, exports]
    P[Policy layer<br/>permission + scope + ownership]
    S[Domain services]
    O[Outbox worker + jobs]
  end
  DB[(PostgreSQL 16<br/>system of record)]
  C[(Redis 7<br/>cache, rate limit, queue transport)]
  F[(Private object storage<br/>KYC, POD, PDFs)]
  W --> G
  M --> G
  W --> R
  M --> R
  G --> P --> S --> DB
  R --> P
  S --> F
  S --> C
  O --> DB
  O --> C
```

| Element | Today in repo | Evidence |
|---|---|---|
| Next.js 15 web | landing page and `/health` only | `apps/web/app/*` |
| Expo 52 / React Native 0.76 app | placeholder screen | `apps/mobile/app/*` |
| FastAPI service | health endpoint, async session factory, Alembic config | `backend/app/*` |
| PostgreSQL 16 and Redis 7 | docker-compose services | `docker-compose.yml` |
| GraphQL (Strawberry), policy layer, domain services, outbox, object storage | not present | – |
| Shared contracts | role and status types only | `packages/contracts/src/index.ts` |

## 2. Modules (backend packages, one team, one deployable)

| Module | Owns | Requirements |
|---|---|---|
| identity | users, sessions, permissions, scope assignments, audit actor | FR-IAM-01..10 |
| onboarding | shops, KYC cases, documents, licences, rider verification | FR-ONB-01..07 |
| credit | applications, terms, exposure, holds | FR-CRD-01..04 |
| catalogue | products, categories, manufacturers, schemes, price rules | FR-ORD-01,02,10, FR-PUB-02 |
| procurement | suppliers, purchase orders, receipts, imports | FR-PRC-01..06 |
| inventory | warehouses, batches, stock, movements, reservations, transfers, audits | FR-INV-01..11 |
| orders | carts, quotes, orders, exceptions | FR-ORD-03..09 |
| delivery | trips, stops, milestones, POD, collections, handover | FR-DLV-01..11 |
| returns | challan returns, sales returns, dispositions, credit notes | FR-RET-01..05 |
| finance | invoices, challans, payments, allocations, ledger, reconciliation, tax settings | FR-FIN-01..10 |
| comms | notifications, outbox, tickets, announcements, client config | FR-COM-01..05 |
| governance | audit log, dashboards, reports/exports, settings, organisation, health | FR-GOV-01..07 |

Rules: modules call each other through service interfaces, never through each other's tables; GraphQL resolvers call services only; one transaction per use case (ADR-0110); events leave through the outbox.

## 3. Request path (every operation)

1. Authenticate (token, session row not revoked).
2. Resolve role, scopes and shop ownership from the database/cache.
3. Policy check: operation permission AND scope AND ownership; deny by default; write an audit event on deny for protected operations.
4. Validate input (schema + business validators); check idempotency key where required.
5. Execute the use case in one transaction (locks in fixed order, domain rules, movements/ledger rows, audit event, outbox message).
6. Return a typed result with stable error codes; log with correlation id (no PII).

## 4. Data and consistency

- PostgreSQL is the only system of record; Redis never holds authoritative stock, credit or ledger state.
- Immutable tables: stock movements, ledger entries, audit events, issued invoices, credit notes and challans (ADR-0110).
- Idempotency table: key, actor, operation, request hash, response, expiry (ADR-0106).
- Money `NUMERIC`, timestamps `timestamptz` (ADR-0106).
- Scope columns (`warehouse_id`, `branch_id`, `shop_id`) on every scoped table with composite indexes starting with the scope column.

## 5. Client architecture

- Web: Next.js App Router; route groups per audience and role; server components for read-heavy pages, client components for interactive workflows; a shared design-token CSS layer (ADR-0108); generated GraphQL types.
- Mobile: Expo Router; role shells (SHOPKEEPER, DELIVERY); offline queue with idempotent replay for delivery; secure token storage; no import from web code.
- Both: no price, credit, stock or permission computation on the client.

## 6. Environments

Local: Docker Compose (PostgreSQL, Redis, later object storage and worker). Phase 7 acceptance runs there. Staging/production hosting is not specified and needs its own ADR before use.

## 7. Known constraints and gaps

- Strawberry, a GraphQL client, an object-storage client and a job worker are not yet dependencies.
- `packages/contracts` `KycStatus` differs from the proposed KYC states (ADR-0109).
- `docker-compose.yml` holds a development database password literal; move to `.env` before sharing.
- District scope is not modelled (ADR-0103).
