# Backup & Restore Runbook — Pharmacy Fantasy

> **Baseline:** `docs/runbooks/DATABASE_BACKUP_RESTORE.md`, `scripts/db/backup_postgres.sh`, `scripts/db/restore_postgres.sh`.

---

## 1. Backup Procedure

- Automated daily backups run `scripts/db/backup_postgres.sh` using `pg_dump --format=custom --no-owner`.
- Backups must be encrypted and replicated off-site to private storage; never store unencrypted production dumps on the primary host only.
- Record timestamp, checksum, and exit status for each backup run.

---

## 2. Restore Procedure (Isolated Target First)

1. **Provision an isolated recovery database** (never overwrite the live production database directly during triage).
2. **Restore using `scripts/db/restore_postgres.sh`:**
   - Verify checksum/decryption of the backup artifact.
   - Restore into the isolated target DB.
3. **Verify Data & Invariants:**
   - Check `alembic current` matches expected revision.
   - Verify representative `StockBatch` quantities (`quantity_available >= 0`), `Order` states, `Invoice` totals, and `LedgerEntry` balances.
4. **Cutover (Production Recovery Only):**
   - Obtain incident authorization, stop writes on `backend`/`worker`, switch `DATABASE_URL` to the verified recovery instance, and restart services.

---

## 3. Restore Drill Cadence

- Execute a monthly restore drill into an isolated environment and record duration against RPO/RTO targets (`DR-TEC-11`).
