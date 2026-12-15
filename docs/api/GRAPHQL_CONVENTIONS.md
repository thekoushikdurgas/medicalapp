# GraphQL API Conventions

## Endpoint and transport

The backend exposes a Strawberry GraphQL endpoint through FastAPI (the starter baseline uses `/graphql`). Confirm the deployed route and introspection policy from the running application configuration.

## Schema design

- Use domain-oriented query and mutation modules.
- Keep resolvers thin; call application/domain services.
- Use explicit input and output types; do not expose SQLAlchemy models directly.
- Return stable IDs, typed statuses and structured validation errors.
- Paginate list queries using a consistent cursor or limit/offset convention; document the chosen approach per connection.
- Use DataLoaders or batched repository queries to prevent N+1 access.
- Avoid returning internal purchase cost, margin, private stock notes or other customers' records to chemists.

## Authentication and authorization

- Authenticate using the configured access-token mechanism.
- Resolve the actor and role from verified server-side identity.
- Check role permissions and object ownership on every protected resolver/service.
- Never rely on hidden buttons or frontend route guards as authorization.
- Supplier queries must be scoped to the authenticated supplier tenant.
- Delivery users see only their assigned delivery work.

## Mutation design

A mutation that changes business state should:
1. Validate actor and object scope.
2. Validate current state and allowed transition.
3. Validate business preconditions.
4. Start/participate in a database transaction.
5. Apply domain effects atomically.
6. Write audit and outbox events.
7. Return the updated canonical resource.

Use idempotency keys for operations likely to be retried, including order placement, payment recording, receipt posting and POD submission.

## Error contract

Distinguish authentication, authorization, validation, conflict, not-found, rate-limit and internal errors. Do not return stack traces, SQL, secrets or sensitive document metadata.

## Compatibility

- Avoid breaking field removals or enum changes without a version/deprecation plan.
- Add schema tests and representative operation tests.
- Update `docs/reference/API.md` only when the actual schema has changed; keep examples labeled as examples when not implemented.
