# Incident Response Procedure — Pharmacy Fantasy

> **Baseline:** `docs/runbooks/INCIDENT_RESPONSE.md`, `docs/runbooks/DATABASE_BACKUP_RESTORE.md`, `SECURITY.md`.

---

## 1. Severity Classification

| Severity | Definition | Examples in Pharmacy Fantasy |
|---|---|---|
| **SEV-1 (Critical)** | Suspected data breach, credential/secret exposure, corrupted financial ledger or stock invariants, or total production outage. | Exposed `SECRET_KEY`, cross-tenant IDOR leak, negative/corrupted `StockBatch` or `LedgerEntry` state, PostgreSQL outage. |
| **SEV-2 (High)** | Major operational workflow degraded or blocked without complete outage. | `allocate_fefo` lock contention/failures, GraphQL `/graphql` errors, POD upload failures, worker outbox backlog. |
| **SEV-3 (Medium)** | Isolated feature degradation with an operational workaround. | Non-critical report export failure, single notification channel delay. |
| **SEV-4 (Low)** | Minor UI defect or documentation mismatch. | Non-blocking display formatting issue. |

---

## 2. Response & Containment Steps

1. **Detect & Declare:** Assign Incident Lead; correlate errors using `X-Request-ID` (`backend/app/core/middleware/request_id.py`) and `/health` (`backend/app/main.py` checks `database` and `redis`).
2. **Preserve Evidence:** Capture application logs, `AuditEvent` rows, and DB state **before** restarting containers or running ad-hoc fixes. Never log passwords, JWTs, or private licence/POD files.
3. **Contain:**
   - **Credential / Token Compromise:** Rotate `SECRET_KEY` in production environment, revoke active user sessions (`auth_service.py` session revocation), and force password resets via `create_password_reset_token()`.
   - **Account Abuse / Privilege Escalation:** Deactivate affected `User.is_active = False` (enforced on every request in `backend/app/graphql/context.py`) and inspect `AuditEvent` records.
   - **Batch / Recall Incident:** Set `StockBatch.is_recalled = True` / `is_quarantined = True` (`inventory_service.py`) to immediately block FEFO allocation and trace affected `OrderAllocation` / `Invoice` records.
4. **Recover:** Restore PostgreSQL to an isolated target first per `docs/runbooks/DATABASE_BACKUP_RESTORE.md` (never overwrite the sole production copy), verify ledger & batch invariants, then switch traffic.
5. **Post-Incident Review:** Document timeline, root cause, affected orders/batches/ledgers, and preventive regression tests (`backend/tests/test_security_regression.py`).
