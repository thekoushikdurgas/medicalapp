# Initial architecture

- Next.js is the web presentation layer.
- React Native Expo is a separate mobile application; it must not import Next.js components or CSS.
- FastAPI owns domain services, authorization, validation, transactions and integrations.
- PostgreSQL is the system of record. Redis is for cache/ephemeral coordination, not the authoritative ledger.
- Start with modular monolith boundaries. Split services only when measured scale or operational isolation requires it.
- Keep domain logic out of GraphQL/HTTP resolvers.
- Use Alembic migrations and transaction-level tests.
- All tenant, district, branch and warehouse scopes are enforced by backend policy, never only by UI filtering.
