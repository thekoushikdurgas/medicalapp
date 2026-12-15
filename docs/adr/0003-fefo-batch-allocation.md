# ADR 0003: FEFO for Batch Allocation

- **Status:** Accepted baseline
- **Date:** 2026-12-15

## Context

Pharmaceutical products have batch-specific expiry and traceability requirements. Allocating later-expiring stock while earlier valid stock remains can increase expiry risk.

## Decision

Use First Expiry, First Out (FEFO) for automatic allocation. Only accepted, unexpired, sellable, non-recalled and non-quarantined batches are eligible. Allocation and reservation occur transactionally with concurrency protection.

## Consequences

- Batch expiry and quality state are mandatory allocation inputs.
- Reservation records must identify the batch and order line.
- Cancellation/short-pick must release unused reservations.
- Overrides require explicit permission, reason and audit.
- Physical picking must verify the batch selected by the allocation engine.
