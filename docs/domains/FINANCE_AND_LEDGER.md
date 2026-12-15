# Invoicing, Payments and Ledger

## Invoice

An invoice is a posted financial document with immutable seller, buyer, product, quantity, price, discount, HSN, tax and total snapshots. Invoice numbering and statutory fields must follow the approved accounting process.

The source specification describes seller details for MAA Eswari Pharmaceuticals and buyer details for the chemist. Keep business identity and licence/GST fields configurable per legal entity.

## Tax and rounding

- Use Decimal/NUMERIC.
- Define tax-inclusive/exclusive behavior and rounding policy.
- Calculate from effective product/transaction tax configuration.
- Never assume every medicine uses the same GST rate.
- Confirm GST, e-invoice and e-way bill applicability with a qualified tax professional and current official guidance before launch.

## Payments and advances

The source project identifies Cash, UPI, Cheque and Bank Transfer as payment modes. Record amount, method, received timestamp, reference, receiving actor, customer, allocation state and supporting evidence as applicable.

Advance payment is a customer credit until allocated or refunded under policy. It must not disappear into a mutable outstanding-balance field.

## Ledger

Use append-only entries with:
- customer account,
- debit/credit direction,
- amount and currency,
- source document,
- posting timestamp,
- actor/system process,
- reversal reference where applicable.

Outstanding balance should be derived from or reconciled to ledger entries, not independently edited without an auditable adjustment.

## Credit limit

The source baseline describes checking outstanding balance plus order net total against the credit limit. The exact treatment of pending orders, taxes, advances, overdue amounts and reservations must be formally confirmed. Enforce the approved formula server-side in a transaction.

## Reconciliation

Support invoice-to-payment allocation, unapplied advances, partial payments, refunds, credit notes and discrepancy reports. Every correction must be traceable.
