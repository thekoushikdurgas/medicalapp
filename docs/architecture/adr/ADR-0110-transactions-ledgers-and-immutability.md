# ADR-0110: Transaction boundaries, ledgers and immutability

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** New in Phase 1 (follows governance rules)

## Context

Governance requires transactional, auditable, idempotent stock, ledger and payment mutations. Redis must not be the system of record (`initial-architecture.md`).

## Decision

1. One database transaction per use case: validate, lock, mutate, write ledger/stock movements, write audit event and outbox message, commit.
2. Append-only tables: `stock_movements`, `ledger_entries`, `audit_events`, issued `invoices`/`credit_notes`/`challans`. The application DB role has INSERT and SELECT only on them; corrections are new rows.
3. Row-level locking in a fixed order for allocation (expiry, receipt date, batch id) and per-shop credit rows; no distributed locks in Redis for correctness.
4. Numbering (invoice, credit note, challan) comes from per-series per-financial-year sequences allocated inside the issuing transaction.
5. Derived balances (stock on hand, outstanding) are computed from rows and reconciled by scheduled checks.

## Consequences

- Reporting uses read queries or materialised views over immutable rows.
- Reversals are explicit documents; UI wording must say so.

## Alternatives considered

- Event sourcing everywhere: rejected, complexity not required by any FR.
