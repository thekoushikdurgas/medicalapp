# API Change Policy

- Additive schema changes are preferred.
- Deprecate fields before removal.
- Do not repurpose existing enum values.
- Keep authorization and data filtering server-side.
- Add contract tests for critical operations.
- Version external integrations separately where required.
- Update examples only when they match the actual schema.
- Document idempotency, pagination, rate limits and error behavior for mutations.
