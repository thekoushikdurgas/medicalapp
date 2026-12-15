# Database Backup and Restore Runbook

## Principles

- Backups must be encrypted, access-controlled and stored separately from the primary host.
- Define RPO and RTO with business owners.
- Retention must satisfy legal/accounting requirements; do not assume a generic period is sufficient.
- A backup is not verified until a restore test succeeds.

## Backup

Use PostgreSQL-native logical or physical backup tooling appropriate to database size and recovery needs. For a logical backup, an operator may use `pg_dump` with a consistent snapshot and compress the output. Keep credentials out of shell history and process listings where possible.

Example pattern (adapt service/container names and secret handling to the deployed environment):

```bash
pg_dump --format=custom --no-owner --file=pharmacy_fantasy.dump "$DATABASE_URL"
```

Encrypt and upload the artifact to private off-site storage. Record timestamp, database version, checksum and backup job result.

## Restore test

1. Provision an isolated recovery database.
2. Restore the backup.
3. Apply any documented recovery steps.
4. Run schema checks and application smoke tests.
5. Verify representative orders, batches, invoices and ledger balances.
6. Record duration and any data gaps.
7. Destroy or secure the test environment according to policy.

## Production recovery

Obtain incident authorization, stop or control writes if needed, preserve evidence, restore to a new target, validate data and only then switch traffic. Never overwrite the only copy of a production database during an incident.
