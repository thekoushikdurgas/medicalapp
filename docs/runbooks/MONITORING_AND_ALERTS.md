# Monitoring and Alerting

## Service health

Monitor:
- API availability and latency.
- GraphQL error rate and request volume.
- PostgreSQL connection saturation, locks, replication/backup status where applicable.
- Redis health, queue depth and job failures.
- Frontend availability and client-side error rate.
- Android crash/ANR metrics when telemetry is introduced.

## Business health

Monitor:
- Orders placed vs accepted vs cancelled.
- Orders stuck in `PLACED`, `PICKING`, `PACKED` or `IN_TRANSIT`.
- Stock reservation conflicts and negative-quantity prevention events.
- Expiry/recall/quarantine counts.
- Failed receipts and supplier discrepancies.
- Invoice/ledger reconciliation exceptions.
- Failed payment recording and duplicate idempotency attempts.
- Delivery failures and missing POD.

## Alert design

Alerts should have an owner, severity, runbook link and actionable threshold. Avoid alerting on every transient event. Use aggregated trends and dead-letter queue alerts.

## Logging

Use structured logs with correlation/request IDs. Redact credentials, tokens, sensitive customer documents and payment data. Keep audit events separate from diagnostic logs and protect both from unauthorized modification.
