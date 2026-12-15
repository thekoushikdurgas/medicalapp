# Incident Response Runbook

## Severity examples

- **SEV-1:** suspected data breach, corrupted financial ledger, widespread order/inventory corruption or complete production outage.
- **SEV-2:** major workflow unavailable, stock reservation failures or significant payment/invoice processing issue.
- **SEV-3:** isolated feature degradation with workaround.
- **SEV-4:** minor defect or documentation issue.

## Response steps

1. Detect and declare incident; assign incident lead.
2. Protect people, business records and customer data.
3. Preserve logs and evidence; avoid destructive debugging.
4. Contain access or affected integrations where needed.
5. Communicate impact and workaround to authorized stakeholders.
6. Restore service using approved recovery steps.
7. Reconcile orders, stock reservations, invoices and ledger entries affected during the incident.
8. Complete root-cause analysis and corrective actions.

## Security incident

Revoke affected credentials/sessions, rotate secrets, restrict access, preserve forensic logs and follow the organization's legal/regulatory notification obligations with qualified counsel.

## Post-incident review

Record timeline, customer/business impact, root cause, detection gap, recovery time, data integrity checks and preventive actions. Do not include passwords, tokens or unnecessary personal data in the report.
