# ADR-0104: API style: GraphQL for business operations, REST for the edge

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-006 (approved 2026-12-23)

## Context

909 source files reference `/graphql`; API-00 lists 54 operations; four boards list 86 REST paths; the README calls GraphQL/Strawberry the next gate; the repository so far has only REST health.

## Decision

1. Business operations are exposed through one GraphQL schema (Strawberry on FastAPI) that calls domain services; resolvers contain no business logic.
2. REST is used only for `/health`, readiness, file upload/download with signed URLs, webhooks and export downloads, with an OpenAPI document.
3. Phase 2 produces the schema; TypeScript types are generated from it for web and mobile (NFR-MNT-02).
4. Subscriptions (`deliveryStatusUpdated`) are optional in V1; polling plus push notifications is the default.

## Consequences

- Strawberry and a GraphQL client are new dependencies (not in `backend/requirements.txt` today).
- Query depth/complexity limits, persisted queries or allow-lists and per-operation authorisation are required (threat model T-API-02).

## Alternatives considered

- REST-only: simpler, but diverges from 909 screens' data hooks and the README gate.
- Both for the same operations: rejected, duplicates contracts.
