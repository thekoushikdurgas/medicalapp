# V1 domain workflows

1. Chemist onboarding: registration → documents → review → verification → catalogue/trade access.
2. Credit: independent application → review → approved limit/terms → ledger controls.
3. Procurement: internal supplier records → purchase order → goods receipt → batch capture → stock posting.
4. Inventory: warehouse-scoped stock → batch/expiry → FEFO allocation → reservation → pick/pack/dispatch.
5. Orders: cart → server price/availability validation → credit/payment validation → idempotent order placement.
6. Delivery: assigned trip → pickup → milestones → recipient verification → POD → completion.
7. Returns: pre-invoice challan return differs from post-invoice sales return; GST credit note and stock disposition are auditable.
8. Finance: invoices, payments, allocations, outstanding, credit limits and ledger adjustments have immutable audit events.

Do not implement medicine clinical recommendations as a V1 capability. Product catalog and trade information require verified source governance.
