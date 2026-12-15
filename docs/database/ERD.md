# Conceptual Entity Relationship Diagram

This is a domain-level reference, not a final migration specification. Confirm exact columns, constraints and cardinalities against SQLAlchemy models and `docs/reference/DATABASE.md`.

```mermaid
erDiagram
  USER ||--o| CHEMIST_PROFILE : has
  USER ||--o| SUPPLIER_USER : has
  SUPPLIER ||--o{ SUPPLIER_OFFER : publishes
  PRODUCT ||--o{ SUPPLIER_OFFER : offered_as
  PRODUCT ||--o{ STOCK_BATCH : has
  WAREHOUSE ||--o{ STOCK_BATCH : stores
  SUPPLIER ||--o{ PURCHASE_ORDER : receives_order
  PURCHASE_ORDER ||--o{ GOODS_RECEIPT : fulfilled_by
  GOODS_RECEIPT ||--o{ GOODS_RECEIPT_LINE : contains
  STOCK_BATCH ||--o{ STOCK_MOVEMENT : records
  CHEMIST_PROFILE ||--o{ CUSTOMER_ORDER : places
  CUSTOMER_ORDER ||--|{ ORDER_LINE : contains
  ORDER_LINE ||--o{ STOCK_RESERVATION : reserves
  STOCK_BATCH ||--o{ STOCK_RESERVATION : allocated_from
  CUSTOMER_ORDER ||--o{ DELIVERY : fulfilled_by
  DELIVERY ||--o{ POD_RECORD : evidenced_by
  CUSTOMER_ORDER ||--o| SALES_INVOICE : invoiced_as
  SALES_INVOICE ||--|{ INVOICE_LINE : contains
  SALES_INVOICE ||--o{ CREDIT_NOTE : adjusted_by
  CHEMIST_PROFILE ||--o{ PAYMENT : makes
  CHEMIST_PROFILE ||--o{ LEDGER_ENTRY : owns
  SALES_INVOICE ||--o{ LEDGER_ENTRY : posts
  PAYMENT ||--o{ LEDGER_ENTRY : posts
```

## Modeling notes

- Supplier offers are commercial records, not stock quantities.
- A `StockBatch` is the batch-specific inventory unit; catalogue product data is separate.
- Stock movement history is append-only and should explain every quantity change.
- Reservations are distinct from physical stock movement.
- Financial ledger entries reference immutable source documents.
- POD binaries should live in private object storage; the database stores metadata and a protected object key.
