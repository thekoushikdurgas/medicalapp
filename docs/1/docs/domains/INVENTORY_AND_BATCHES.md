# Inventory and Batch Control

## Stock dimensions

Track stock by warehouse, storage location, product and batch. At minimum distinguish:
- physical on-hand,
- reserved,
- sellable/available,
- quarantined,
- damaged,
- expired,
- recalled,
- in-transit or pending receipt.

Define the exact formulas and whether free goods are tracked separately.

## Batch fields

Batch number, manufacturer, product, expiry date, receipt date, accepted quantity, current quantity, purchase cost, MRP, source receipt, warehouse/location and quality status.

## FEFO

Allocate eligible batches by earliest expiry date first. Eligibility requires:
- positive available quantity,
- expiry after the applicable business date,
- active product/batch status,
- accepted receipt,
- no recall, damage or quarantine hold.

FEFO selection and reservation must occur inside a transaction with row-level locking or an equivalent concurrency-safe strategy. A check-then-update outside a transaction is unsafe.

## Stock movements

Every receipt, reservation, release, pick, dispatch, return, adjustment and write-off must produce a traceable movement or event. Record source, destination, quantity, actor, reason, timestamp and reference document.

## Adjustments

Require a reason code, quantity, actor and (where appropriate) approval. Never directly overwrite a stock count without a corresponding movement record.

## Expiry controls

Provide configurable warning windows (the source specification describes 30/60/90-day bands). These are operational alerts, not permission to sell. Expired stock is always blocked from allocation.

## Reconciliation

Support physical counts and variance review. Reconciliation posts controlled adjustment movements and retains the original count, counted quantity, variance and approval.
