# Rollback Runbook — Pharmacy Fantasy

> **Rule:** Never overwrite the sole copy of a production database during an incident. Always prefer forward-fix for data-preserving schema changes; use database restore only when data corruption cannot be repaired by reversal entries.

---

## 1. Application Rollback (No Schema Change)

1. Identify the last known-good image/commit tag.
2. Re-deploy the previous `backend`, `worker`, and `frontend` containers:
   ```bash
   docker compose up -d --no-deps backend worker frontend
   ```
3. Verify `/health` returns `200 OK` and check `X-Request-ID` logs for errors.

---

## 2. Schema / Migration Rollback

1. **Assess Migration Impact:**
   - If the failed migration only added nullable columns/tables, rolling back the app container may be sufficient while preparing a forward-fix migration.
   - Only run `alembic downgrade -1` if the downgrade script is non-destructive and tested.
2. **If Data Corruption Occurred:**
   - Put the system into maintenance mode (stop `backend` and `worker` writes).
   - Follow `docs/BACKUP_RESTORE_RUNBOOK.md` to restore the pre-deployment backup into an **isolated recovery database**, verify financial/stock invariants (`StockBatch`, `LedgerEntry`, `Invoice`), and then switch traffic.

---

## 3. Post-Rollback Verification

- Confirm `/health` (`database: ok`, `redis: ok`).
- Run smoke queries (`health`, `products`) and verify `AuditEvent` / `LedgerEntry` continuity.
