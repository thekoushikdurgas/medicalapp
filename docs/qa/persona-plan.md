# Synthetic 1,000-persona test plan

Generate exactly 1,000 synthetic identities in an isolated test database:
- 100 public visitors
- 100 guests
- 50 shared-account scenarios (50 account groups with multiple memberships; do not model these as 50 independent privileged roles)
- 20 support users
- 2 super admins
- 20 operations admins
- 108 warehouse operators
- 500 shopkeepers
- 100 delivery riders

Total: 1,000 test identities/actors. Use clearly synthetic names, domains, phone numbers and documents. Never create these in production. Shared-account tests must exercise membership, invitation, session isolation and audit attribution.

Test dimensions: role, district, warehouse, KYC status, credit status, device class, language, connectivity, order volume, stock availability, batch expiry and payment state. Include negative authorization tests, concurrency tests, idempotency tests and recovery tests.
