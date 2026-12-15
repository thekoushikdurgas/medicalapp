# Orders and Fulfilment

## Order submission

Validate:
- chemist is approved and active,
- chemist is serviceable,
- products are active and orderable,
- requested quantities and pack multiples are valid,
- customer-specific pricing and schemes are valid,
- available stock or approved sourcing path exists,
- credit policy passes,
- duplicate submission is prevented.

The server returns a durable order ID only after the transaction commits.

## Order statuses

Baseline:
`DRAFT → PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED/IN_TRANSIT → DELIVERED`

`CANCELLED` is allowed only under policy and before the irreversible dispatch point. Store status history with actor, time and reason.

## Reservation

Reserve stock atomically after confirmation/acceptance according to the agreed order workflow. Reservation records identify batch, quantity and order line. Cancellation or approved short-pick releases unused reservations.

## Picking and packing

Picking list should identify product, batch, expiry, location and required quantity. Staff confirm picked quantities. Packing records cartons/packages and any discrepancy.

## Partial fulfilment

Partial shipment, backorder, substitution and split invoicing are not yet fully specified. Keep the data model extensible, but do not expose these behaviors until policy is approved.

## 24×7 ordering

The customer-facing order endpoint can accept orders at any time, subject to service availability. Warehouse work queues and delivery schedules must use configured business hours and cut-offs. Communicate that an after-hours order is received, not necessarily immediately processed.
