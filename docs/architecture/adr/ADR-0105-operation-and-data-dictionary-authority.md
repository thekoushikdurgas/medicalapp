# ADR-0105: Authority of operation catalogue and data dictionary

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-007, DEC-008 (approved 2026-12-23)

## Context

API-00 has 54 operations; screens declare 95 names (74 not in API-00). The source says 62 tables but lists 30, 70 or 110 names with about 13 synonym pairs.

## Decision

1. Neither source list is authoritative. Phase 2 builds one operation catalogue (owner role, scope rule, input/output, errors, idempotency, audit, transaction boundary) and one data dictionary, each row traced to a functional requirement.
2. An operation or table without a requirement is not created. A requirement without an operation is a gap that blocks Phase 2 exit.
3. Names follow one convention chosen in Phase 2; synonym tables are collapsed explicitly.

## Consequences

- `functional-requirements.csv` already lists 61 `NEW:` operations that Phase 2 must define or reject.
- The matrix `api00-roles-vs-matrix.csv` is an input.

## Alternatives considered

- Adopt API-00 as is: rejected (Float money, missing idempotency, 33 operations unused by any screen).
