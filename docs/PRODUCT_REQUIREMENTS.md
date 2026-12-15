# Product Requirements — V1 Baseline

## 1. Product purpose

Provide an always-available digital wholesale ordering channel and an operational system for pharmaceutical distribution. Chemists can browse products and place orders outside office hours; warehouse confirmation, picking, dispatch and delivery follow the business's configured operating schedule.

**24×7 ordering does not mean 24×7 warehouse dispatch.** The order must show its received timestamp and expected processing window based on the configured service calendar.

## 2. Business model

- Central warehouse: MAA Eswari Pharmaceuticals is the initial operating warehouse identified in the source project material.
- External suppliers/stockists: submit product availability, quotations, offers and price lists.
- Retail chemists: browse approved catalogue entries, see wholesale rates and availability, place orders and track fulfilment.
- Hybrid procurement: goods may be sourced from the central warehouse and/or approved stockists. The exact supplier-direct fulfilment and settlement policy remains open.
- Initial operating geography: Durgapur / West Bengal, India; the data model should not prevent additional warehouses or service areas later.

## 3. Actors and roles

Internal roles:
- `SUPER_ADMIN`: global governance and highest-level configuration.
- `ADMIN`: Operations Admin; manages day-to-day operations and may not create or assign Super Admin.
- `WAREHOUSE`: receiving, stock, batches, picking, packing, invoices, challans, returns and advance receipts.
- `DELIVERY`: assigned delivery work, pickup, transit updates and POD.
- `SHOPKEEPER`: chemist catalogue, order, invoice and ledger views within their own account.

External actor:
- Supplier/stockist: business partner with isolated supplier access. Not one of the five internal roles.

## 4. V1 capabilities

### Chemist experience
- Registration and document submission.
- Admin verification and approval.
- Browse/search medicines by brand, composition and category.
- View pack size, MRP, wholesale/trade rate, approved discount/scheme and availability indicator.
- Add items to cart, review taxes/total and submit order.
- View order status, invoice history, payments and own ledger.
- Rate products only after verified purchase.

### Admin and operations
- Manage users and role assignments within authority.
- Verify chemist and supplier business documents.
- Maintain catalogue, product visibility and display priority.
- Manage supplier records and procurement workflow.
- Review orders, credit limits, sales, stock and operational reports.
- Configure service zones, operating schedules and commercial controls.

### Warehouse
- Record purchase/inward receipt and verify physical goods.
- Maintain batch, expiry, quantity, cost and storage/location details.
- Manage stock adjustments with reasons and audit records.
- Allocate valid batches using FEFO.
- Pick, pack and generate dispatch documents.
- Issue invoices, delivery challans, credit notes and advance receipts.
- Process returns and reconcile stock/ledger impact.

### Delivery
- View assigned deliveries only.
- Confirm warehouse pickup and transit.
- Capture recipient signature or other approved POD evidence.
- Mark delivery complete only after POD validation.
- Record failed delivery with reason and follow-up disposition.

### Supplier portal
- Supplier onboarding and approval.
- Maintain company profile and required business/licence information.
- Upload offers, catalogues and price lists.
- Respond to purchase enquiries or purchase orders.
- Confirm supply quantities and expected dates.
- Track purchase order and receipt status.
- Supplier submission never directly increases sellable stock.

## 5. Product catalogue data

At minimum: product name, brand/manufacturer, composition, dosage form where applicable, pack size, category, HSN, applicable tax configuration, MRP, active/inactive state, display priority and relevant regulatory flags. Batch-specific attributes belong to inventory batches, not the global SKU.

## 6. Non-functional requirements

- Secure authenticated access and server-side authorization.
- Transactional stock reservation and ledger posting.
- Traceability for batch, order, invoice, return and delivery.
- Resilient retry handling and idempotent write operations.
- Responsive web and Android user experiences.
- Accessible forms, tables, keyboard navigation and status messaging.
- English and Bengali localization readiness.
- Operational monitoring, backups and tested restore procedures.
- Data minimization and protected storage for business documents.

## 7. Acceptance principles

A feature is accepted only when:
1. The intended role can complete the flow.
2. Unauthorized roles and cross-customer access are denied server-side.
3. State transitions are validated.
4. Inventory and ledger effects are correct and atomic.
5. Failure/retry behavior is tested.
6. Audit events are recorded for sensitive operations.
7. UI loading, empty, error and success states are present.
8. Documentation and tests reflect the delivered behavior.

## 8. Out of scope for initial release unless separately approved

Advanced GPS fleet tracking, offline courier sync, barcode hardware workflows, government API integrations, Tally/Busy integrations, complex automated replenishment, full microservice decomposition and advanced analytics.
