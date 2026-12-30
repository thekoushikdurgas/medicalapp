# ADR-0116: GraphQL contract conventions

- **Status:** PROPOSED (awaiting Phase 2 gate approval)
- **Records:** New in Phase 2; builds on ADR-0104, ADR-0106, ADR-0113

## Context

API-00 listed 54 operations with several `Float` money fields and inconsistent list and detail shapes. The Phase 1 requirements and the screens need 164 operations.

## Decision

1. The contract is a generated SDL (`packages/contracts/schema.graphql`) built from the schema spec (record types), `api_types.py` (inputs, payloads, scalars) and `api_ops.py` (operations). `graphql-core` must build it without errors before it is accepted.
2. Scalars: `Decimal` (string on the wire, never a float), `DateTime` (ISO 8601 with offset), `Date`, `JSON` (only for documented free-form payloads such as `settings` and checklists).
3. Naming: operations and fields are camelCase; enum types are PascalCase of the table enum name; enum values are the stored values.
4. Lists return Relay-style connections (`nodes`, `pageInfo { endCursor hasNextPage }`, `totalCount`) with arguments `filter: ListFilter`, `first` (default 25, maximum 100, `PAGE_SIZE_EXCEEDED` above) and `after`. Ordering is fixed per operation (catalogue `default_order`); there is no client-supplied sort in V1.
5. Detail reads reuse the list operation with `filter: { ids: [..] }` and select child collections on the record type (for example `Order.items`). This avoids a second, divergent detail operation per entity. Authorisation is the same, and an id outside scope returns an empty list, never another user's data.
6. State changes are explicit verbs (`cancelOrder`, `confirmHandover`), not a generic `updateStatus`. Each operation declares allowed roles, scope, errors, tables written, events emitted and an idempotency class (see `idempotency-contract.md`).
7. Mutations whose retry must not repeat the effect take a required `idempotencyKey: String!` argument. Optimistic updates take `expectedVersion`.
8. Errors use `extensions.code` from `errors-v1.csv`; clients branch on the code only. Unknown, hidden and out-of-scope records are indistinguishable (`NOT_FOUND`).
9. REST is limited to health, readiness, signed file transfer, document and export downloads (`openapi.yaml`). Subscriptions are optional in V1 (one: `deliveryStatusUpdated`); polling plus push is the default.
10. Breaking changes need a new field or operation and a deprecation period; the generated SDL is diffed in CI from Phase 3 (proposed) and a removal fails the build unless the owner approves it.

## Consequences

- Web and mobile build generated types from one file. Because the SDL is generated, a type cannot disagree with its table.
- `filter.ids` detail reads can be slightly heavier than a purpose-built detail query; per-operation query cost limits (`QUERY_TOO_COMPLEX`) keep this safe.
- Subscriptions add infrastructure; V1 does not depend on them.
- Roles in the catalogue are a derivation from the Phase 1 matrix plus recorded overrides; the backend policy layer, not the catalogue, enforces access.

## Alternatives considered

- REST for business operations: rejected by ADR-0104.
- Generic `updateOrderStatus` (source screens use it): rejected, it hides which rules apply to which transition.
- Offset pagination: rejected, unstable under concurrent writes.
- Client-controlled sort and filter expressions: deferred, they widen the injection and performance surface.
