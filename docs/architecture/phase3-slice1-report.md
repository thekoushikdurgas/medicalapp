# Phase 3 – Slice 1 report (foundation, identity, scope, audit, idempotency)

**Gate decision: NOT PASS – IN PROGRESS.** Slice 1 is green, but 150 of 164 operations are still `NOT_IMPLEMENTED`. The Phase 3 gate requires none.

## Delivered

- FastAPI app factory, settings (fail-fast on missing `DATABASE_URL`/`JWT_SECRET`), `/health`, `/ready`, correlation id, body cap.
- Schema-first GraphQL runtime built from the approved `schema.graphql` (graphql-core). Query depth limit 12; introspection off in production; Decimal/DateTime scalars (floats and naive datetimes rejected).
- Central gate for every operation: authenticate (DB lookup per request) → role from catalogue (deny by default) → handler → idempotency claim for REQUIRED mutations → one transaction (handler + audit + outbox + idempotency completion). Denied writes are audited as DENIED.
- Auth: Argon2id, 15-minute HS256 access token (sub/role/sid only), opaque refresh token stored as SHA-256, rotation with reuse detection (family revoked), lockout from `system_settings`, timing-safe unknown-account path.
- Scope policy: warehouse scope resolved from DB; out-of-scope read → `NOT_FOUND`, write → `SCOPE_VIOLATION`; ADMIN manages only WAREHOUSE/DELIVERY users inside its own scope.
- Audit (scrubbed/masked), security events, outbox (validated against `events.schema.json`), idempotency (fingerprint, replay, in-progress, stale re-claim), keyset pagination (max 100).
- Generated from the Phase 2 DSL: 118 SQLAlchemy tables, 53 error codes, 164-operation manifest.

## Implemented operations (14 of 164)

loginWithCredentials, refreshAccessToken, activeSessions, revokeSession, changeMyPassword, permissionCatalogue, scopePolicy, users, warehouses, createUser, updateUser, deactivateUser, assignUserScope, updateMyProfile (plus the `Warehouse.zones` field resolver). Full per-module status: `phase3-operation-status.md/.csv`.

## Not implemented (Phase 3 remains open)

KYC/onboarding (13), credit (7), catalogue (11), procurement (10), inventory/FEFO (26), orders (10), finance (12), delivery (15), returns (10), comms (12), governance (15), identity remainder (9: OTP, password reset, role permission editing, shop team, etc.). Also: Redis rate limiting (`RATE_LIMITED`), KYC-gated onboarding scope on login (FR-IAM-01 AC4), outbox publisher worker, subscription gateway.

## Evidence (commands and real output)

| Command | Result | File |
| --- | --- | --- |
| `powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q` | `alembic upgrade head` on fresh PG16 test DB; **252 passed, 0 failed, 0 skipped**, 2 third-party warnings | `phase3-evidence/01-…txt`, `02-pytest-output.txt` |
| `python -m ruff check .` (backend) | All checks passed | – |
| `python scripts\phase2\p2_99_validate.py` | 51/51 (Phase 2 not regressed by the compose/alembic.ini/.env.example hygiene edits) | – |
| `python scripts\phase3\p3_90_status.py` | 14/164 implemented | `phase3-evidence/03-operation-status.txt` |

Test composition: 29 unit; authorization matrix over all 163 non-subscription operations × 5 roles + anonymous (gate behaviour proven for every operation, handled or not); auth, lockout, refresh reuse, session revocation; user/scope isolation (cross-warehouse, shared-account); contract edge cases (idempotency replay/conflict, depth, page size, scalars, introspection).

## Defects and risks

1. **`users.version` is bumped by the `pf_touch_row` trigger on every update**, including login stamps and failed-login counters. Concurrent logins can cause spurious `VERSION_CONFLICT` on profile edits. Mitigated in tests (login returns post-update version). Recommended fix needs owner approval: exclude login/lockout columns from the version bump, or move them to a separate table (new migration).
2. `NOT_IMPLEMENTED` is a transitional internal code, not in `errors-v1.csv`; must be unreachable at gate.
3. Authorisation maps role → operation from the approved catalogue, not from the DB `permissions` table (the latter is only surfaced via `permissionCatalogue`). `updateRolePermissions` is not built, so DB grants cannot drift yet; this needs a decision before it is built.
4. INVITED users created by `createUser` cannot obtain a first password until OTP/password reset (OQ-03 provider choice) is built.
5. Local PostgreSQL is a Windows EDB build (port 55432), not the Docker image; behaviour is PG16.9 either way.
6. Working tree: `frontend/.env.online` etc. show as deleted – pre-existing user change, untouched. `contact360app.pem` is git-ignored; rotation recommended if it was ever shared.
7. Only the slice-1 modules were load-tested for correctness, not performance; no performance evidence yet.

## Decision requested

Approve continuing Phase 3 with the next slice(s). Suggested order: (2) KYC/onboarding + credit, (3) catalogue + inventory/FEFO + procurement, (4) orders + finance + returns + delivery, (5) comms/governance + OTP/reset + rate limiting + outbox worker, then the full Phase 3 gate. Also decide on risk 1 (migration) and risk 3.
