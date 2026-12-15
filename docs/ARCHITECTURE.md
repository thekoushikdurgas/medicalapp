# Architecture baseline

## Runtime shape

```mermaid
flowchart LR
  C[Chemist Android App] --> G[FastAPI + Strawberry GraphQL]
  S[Staff Browser] --> W[Next.js Web]
  W --> G
  G --> B[Domain Services]
  B --> D[(PostgreSQL)]
  G --> R[(Redis)]
  B --> O[Private Object Storage - later]
```

## Architectural decisions
- Start with a modular monolith. Domain boundaries are explicit; deploy as one API until scale and team ownership justify service extraction.
- All business rules live in service/domain modules, not GraphQL resolvers or React components.
- PostgreSQL is the source of truth. Redis is a cache/queue/pub-sub component, never the authoritative inventory or ledger.
- Use `Decimal`/`NUMERIC` for money and tax. Never use binary floating point for financial calculations.
- Use UUID primary keys, UTC timestamps, immutable document snapshots, audit events and explicit status transitions.
- Inventory allocation and order placement must use DB transactions and row-level locks.

## Role model
`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`. RBAC is enforced in backend services/resolvers. Frontend navigation is not a security boundary.

## Key invariants
1. Unverified shopkeepers cannot place orders.
2. Only physically received and accepted stock is available for sale.
3. Expired, quarantined, damaged or recalled batches are not allocatable.
4. FEFO chooses the earliest valid expiry date; allocation is atomic.
5. Retail catalogue responses never expose purchase cost or exact internal stock.
6. A delivery cannot become `DELIVERED` without validated proof of delivery.
7. Financial documents and ledger entries are append-only/corrected through reversals, not silent edits.
8. A tenant/customer can only read their own orders, invoices and ledger.

## Explicitly deferred
GraphQL subscriptions, GPS fleet tracking, native Android client, barcode scanning, offline courier sync, Tally integration, government API integrations, multi-warehouse optimization and microservices.
