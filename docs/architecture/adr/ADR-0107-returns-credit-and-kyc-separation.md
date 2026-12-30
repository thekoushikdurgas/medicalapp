# ADR-0107: Returns aggregates and separation of KYC and credit

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-011, DEC-012 (approved 2026-12-23)

## Context

`createReturnRequest` in API-00 covers invoice or challan; DB lists two return tables; the workflow document separates them. Credit appears only as a direct limit update.

## Decision

1. Two aggregates: challan return (pre-invoice, no financial document) and sales return (post-invoice, GST credit note and ledger credit).
2. Credit is an application -> review -> approved term with its own states, independent of KYC; limit changes are effective-dated records, never edits.

## Consequences

- `createReturnRequest` is split or typed explicitly in Phase 2.
- `updateRetailerCreditLimit` is wrapped by a reviewed term, with dual control above a threshold (OQ-06).

## Alternatives considered

- Single return table with a type flag: rejected, different invariants and finance impact.
