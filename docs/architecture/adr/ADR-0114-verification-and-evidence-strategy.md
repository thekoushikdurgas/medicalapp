# ADR-0114: Verification and evidence strategy

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** New in Phase 1 (follows governance rules)

## Context

No tests exist beyond a health check; the governance rules forbid claiming completion without evidence.

## Decision

1. Traceability is a generated artefact: requirement -> operation -> table -> test -> evidence. `requirements-traceability.csv` is extended each phase and checked in CI.
2. Test layers: unit (domain rules, Decimal, FEFO), integration (transactions, constraints, idempotency, concurrency) on a real PostgreSQL, API/authorisation matrix tests, web (Playwright, axe, visual), mobile (device/emulator, offline), E2E and load with 1,000 synthetic actors in an isolated database (Phase 6).
3. Status vocabulary: `DOCUMENTED_ONLY`, `PROPOSED`, `IMPLEMENTED_NOT_VERIFIED`, `VERIFIED` (only with stored command output).

## Consequences

- Each phase gate report lists commands and real outputs.
- A requirement is not `VERIFIED` until its acceptance criteria have passing tests.

## Alternatives considered

- Manual testing only: rejected.
