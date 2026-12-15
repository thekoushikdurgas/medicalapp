# Suppliers and Procurement

## Supplier actor

Suppliers/stockists are external business partners, separate from the five internal roles. Their users must be scoped to their own supplier account and cannot access internal warehouse cost, other suppliers' offers or chemist ledgers.

## Supplier onboarding

Capture business identity, contacts, addresses, required licences/registrations and verification status. Store uploaded documents privately with access logs and retention policy.

## Offers and price lists

An offer should include supplier, product mapping, quoted price, pack size, minimum quantity, available quantity claim (if supplied), validity window, lead time, terms, uploaded source and review status.

**An offer is not inventory.** Do not add supplier-declared quantities to the central warehouse's sellable stock.

## Procurement lifecycle

Suggested lifecycle:
`DRAFT → SUBMITTED → APPROVED → SENT_TO_SUPPLIER → ACKNOWLEDGED → PARTIALLY_RECEIVED/RECEIVED → CLOSED`

The exact lifecycle and supplier-direct fulfilment rules require product-owner approval.

## Goods receipt

Receiving must reconcile purchase order, supplier invoice and physical count. Each accepted batch line records batch number, expiry, quantity, free quantity, purchase rate, MRP and relevant quality checks. Rejected or damaged goods remain blocked and are recorded with a reason.

## Open commercial policy

Supplier-direct delivery, ownership transfer, invoicing party, commission, payment settlement, purchase returns and short-supply dispute handling remain unresolved. Do not infer these from the existence of supplier portal folders.
