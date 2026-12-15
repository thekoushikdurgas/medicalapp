# Agent Instructions — Pharmacy Fantasy

## Mission

Implement Pharmacy Fantasy as a reliable B2B pharmaceutical wholesale and distribution system. Preserve documented business rules and make changes in small, verifiable increments.

## Before changing code

1. Read `README.md`, `docs/INDEX.md`, `docs/PRODUCT_REQUIREMENTS.md` and the domain-specific documentation.
2. Inspect the actual implementation; do not assume a scaffolded file contains working logic.
3. Check `docs/IMPLEMENTATION_STATUS.md` and `docs/DECISIONS_AND_OPEN_QUESTIONS.md`.
4. Identify affected roles, data ownership, state transitions, migrations, tests and operational implications.
5. If a requirement conflicts with a documented invariant, stop and record the conflict rather than silently choosing a behavior.

## Non-negotiable invariants

- Only approved chemists may place orders.
- Supplier offers are not inventory.
- Only physically received and accepted stock is sellable.
- Expired, damaged, recalled and quarantined stock is not allocatable.
- FEFO reservations must be transactional and concurrency-safe.
- Exact stock, cost and margin are staff-only; chemists receive availability information only.
- Enforce RBAC and object-level access on the server.
- Financial values use Decimal/NUMERIC and explicit rounding rules.
- Posted invoices and ledger entries are immutable; corrections use reversal/credit-note workflows.
- Delivery cannot be completed without validated POD.
- Audit sensitive actions and preserve actor, timestamp, reason and before/after context where appropriate.
- Never commit secrets, real customer records or supplier documents.

## Engineering rules

- Keep the V1 modular monolith; do not create microservices without an accepted ADR.
- Put business rules in domain/service modules.
- Keep GraphQL resolvers thin and UI components presentation-focused.
- Use database transactions for stock reservations, order transitions and ledger posting.
- Use idempotency for retryable commands that can create financial or inventory side effects.
- Add Alembic migrations for schema changes; never mutate production schema manually.
- Add tests for success, failure, permission denial, race conditions and boundary values.
- Avoid hard-coded tax rates, drug classifications, statutory thresholds and supplier prices.
- Keep public API responses allow-listed; do not serialize ORM models wholesale.
- Do not log passwords, tokens, full payment credentials, prescription details or sensitive documents.

## Required workflow

1. State the behavior being implemented and the acceptance criteria.
2. Trace the data flow from client to API to service to database.
3. Implement the smallest complete vertical slice.
4. Add/adjust migration, tests, permissions and audit events.
5. Run relevant tests, lint, typecheck and build.
6. Update docs, implementation status and changelog.
7. Report exactly what passed, what was not run and remaining limitations.

## Definition of done

A task is done only when behavior is implemented, server authorization is enforced, persistence is correct, failure paths are handled, tests pass, observability is adequate and documentation matches the code. A placeholder, mock, static page or unconnected UI is not a completed feature.
