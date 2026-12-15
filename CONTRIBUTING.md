# Contributing

## Branch and change workflow

- Create a focused branch from the current integration branch.
- Keep pull requests limited to one cohesive feature, fix or documentation change.
- Do not include generated build output, local databases, `.env` files or personal test data.
- Use descriptive commit messages, for example `feat(inventory): add batch receiving validation`.

## Before opening a pull request

- [ ] Read applicable product and domain documentation.
- [ ] Confirm role permissions and object-level access.
- [ ] Add or update database migrations.
- [ ] Add unit, integration and/or end-to-end tests.
- [ ] Verify transaction boundaries and idempotency for side effects.
- [ ] Run backend tests and frontend lint/typecheck/build as applicable.
- [ ] Update API docs, user guides and `CHANGELOG.md`.
- [ ] Add an ADR if the change alters a system-level decision.
- [ ] Confirm no secrets, real customer data or private supplier files are included.

## Code conventions

### Python
- Follow the configured formatter/linter and type hints.
- Use async database access consistently.
- Use Decimal for currency and tax.
- Keep domain logic independent of GraphQL and HTTP concerns.

### TypeScript / React
- Use strict types; avoid `any`.
- Keep pages thin and compose reusable feature components.
- Provide loading, empty, error, success and permission-denied states.
- Use semantic HTML and accessible labels/focus states.
- Use the project CSS token system; do not introduce Tailwind unless an ADR changes the decision.

### Kotlin
- Use Kotlin idioms and Jetpack Compose state patterns.
- Keep UI, domain and data layers separated.
- Do not store long-lived secrets in app preferences.
- Handle offline/retry behavior explicitly; do not imply an offline order was accepted before server confirmation.

## Pull request description

Include: purpose, user-visible behavior, affected roles, data/schema changes, security considerations, test evidence, screenshots where relevant, deployment notes and known limitations.
