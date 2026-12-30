# ADR-0113: Notifications, outbox and background jobs

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** New in Phase 1

## Context

Notifications, exports, reservation expiry, quarantine and reconciliation checks need asynchronous work; Redis is not authoritative.

## Decision

1. Events are written to a transactional outbox in PostgreSQL and processed by a worker; Redis is used for cache, rate limits and queue transport only, with the outbox as the durable source.
2. Jobs: notification delivery, export generation, reservation timeout release, expiry quarantine, stock/ledger reconciliation checks, backup verification.
3. Channels: in-app and Expo push in V1; SMS/email stay disabled until providers are chosen (OQ-03).

## Consequences

- Every job is idempotent and logged; failures are visible to SUPER_ADMIN (FR-GOV-06).
- A worker process joins the compose stack in Phase 3.

## Alternatives considered

- Celery/other broker as source of truth: rejected, duplicates the outbox guarantees.
