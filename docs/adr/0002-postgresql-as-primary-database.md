# ADR 0002: PostgreSQL Is the System of Record

- **Status:** Accepted baseline
- **Date:** 2026-12-15

## Context

Orders, inventory, batch allocation, invoices and ledgers require relational integrity and transactional updates.

## Decision

Use PostgreSQL as the authoritative persistence layer. Redis may support caching, background queues and pub/sub but must not be the sole source of truth for inventory, order or financial state.

## Consequences

- Enforce relational constraints and transactional writes in PostgreSQL.
- Use Alembic for schema evolution.
- Use appropriate indexes and query plans for operational workloads.
- Back up and restore PostgreSQL with tested procedures.
- Keep cache invalidation and job retry semantics explicit.
