# Returns and Credit Notes

## Distinguish return types

### Challan return
Used for goods rejected during dispatch/handover under the pre-invoice or dispatch-document workflow defined by the business. It adjusts the dispatch quantities and inventory movement.

### Invoice return
Used after invoice posting. It requires a credit note or equivalent approved financial correction referencing the original invoice and line items.

## Return workflow

1. Identify original order, challan/invoice and line items.
2. Capture quantity, reason, date, actor and supporting evidence.
3. Validate return window and policy.
4. Inspect physical goods and record condition.
5. Decide disposition: quarantine, restock after approval, damaged write-off, supplier return or other approved state.
6. Calculate financial credit from the original invoice snapshot and applicable tax treatment.
7. Post credit note and ledger credit transactionally.
8. Notify customer and preserve the audit trail.

## Safety rules

- Returned stock is quarantined by default.
- Never automatically return goods to sellable stock.
- Do not edit the original invoice.
- A credit note must reference original invoice/line items and use controlled numbering.
- Prevent duplicate returns beyond the invoiced/fulfilled quantity.
- Tax reversal and physical stock disposition are related but separate decisions.
