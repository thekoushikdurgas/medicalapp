# Compliance Considerations

> This document is an engineering checklist, not legal, pharmacy, tax or regulatory advice. Obtain review from qualified Indian pharmaceutical compliance and tax professionals before production.

## Business verification

Confirm the licences, registrations and documents required for the wholesaler, each supplier/stockist, each retail chemist and each product category. Define expiry/renewal reminders and suspension behavior.

## Product and batch traceability

Maintain product, manufacturer, batch, expiry, supplier source, receipt, sale, return and recall traceability. Provide a process to block affected batches and identify customers/orders that received them.

## Prescription and controlled categories

The product master should support configurable regulatory classifications and required checks. Do not infer prescription eligibility from free-text names. Determine applicable statutory registers and access controls with qualified counsel/compliance personnel.

## GST and transport documents

Tax classification, HSN, invoice fields, credit notes, e-invoicing and e-way bill applicability depend on current law and transaction facts. Do not hard-code a universal rate or a single threshold into business logic. Use effective-dated configuration and official/current validation.

## Data and records

Define retention periods, legal holds, access logs, export controls and secure destruction policies. Keep financial and audit records immutable and retrievable.

## Operational controls

- Licence verification and expiry monitoring.
- Recall and batch-block workflow.
- Controlled return and quarantine workflow.
- Supplier/customer identity checks.
- Audit trail for price, credit, stock and financial overrides.
- Role separation for sensitive approvals.
