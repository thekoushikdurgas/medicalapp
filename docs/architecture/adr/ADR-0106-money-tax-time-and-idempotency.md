# ADR-0106: Money, tax, time and idempotency conventions

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-005, DEC-009, DEC-010 (approved 2026-12-23)

## Context

Six source operations use Float money; only one of 28 mutations (recordPayment) has an idempotency key; Bangladesh/BDT residue appears in some files.

## Decision

1. Money and tax amounts: PostgreSQL `NUMERIC(p,s)` and Python `Decimal`; GraphQL custom `Decimal` scalar serialised as string. Currency code stored with each monetary document (INR only in V1). One documented rounding rule.
2. GST: stored per line with HSN, rate, CGST/SGST or IGST by place of supply; rate tables are effective-dated.
3. Timestamps: `timestamptz`, UTC at rest, Asia/Kolkata for display; business dates as `date`.
4. Idempotency: required `idempotency_key` for order placement, payments, POD, transfers, receipts, credit notes, UTR reconciliation, exports and imports; stored with a request hash and the response for at least 24 hours; conflict on different payload.
5. India-only market data: INR, GST, UPI/NEFT/UTR; Bangladesh tokens are removed from any seed or copy.

## Consequences

- Every mutation in the Phase 2 catalogue states its idempotency behaviour.
- Client libraries must never parse money as float.

## Alternatives considered

- Integer paise everywhere: rejected for GST line arithmetic readability; Decimal with a fixed scale is equivalent if tested.
