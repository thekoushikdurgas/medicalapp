# ERD: module finance

10 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  challans {
    uuid id PK
    text challan_number UK
    uuid order_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    uuid issued_by FK
  }
  challan_lines {
    uuid id PK
    uuid challan_id FK
    uuid order_item_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  invoices {
    uuid id PK
    text invoice_number UK
    uuid order_id FK
    uuid challan_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    uuid gst_registration_id FK
    uuid generated_by FK
  }
  invoice_lines {
    uuid id PK
    uuid invoice_id FK
    uuid order_item_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  invoice_balances {
    uuid invoice_id PK,FK
    uuid shop_id FK
  }
  payments {
    uuid id PK
    text payment_number UK
    uuid shop_id FK
    text status
    uuid recorded_by FK
    uuid confirmed_by FK
  }
  payment_allocations {
    uuid id PK
    uuid payment_id FK
    uuid invoice_id FK
    uuid reverses_allocation_id FK
    uuid allocated_by FK
  }
  ledger_entries {
    uuid id PK
    uuid shop_id FK
    uuid reverses_entry_id FK
    uuid created_by FK
  }
  utr_reconciliation_batches {
    uuid id PK
    text batch_no UK
    uuid file_id FK
    text status
    uuid created_by FK
  }
  utr_reconciliation_lines {
    uuid id PK
    uuid batch_id FK
    uuid payment_id FK
  }
  orders {
    uuid id PK
    text order_number UK
    uuid shop_id FK
    uuid placed_by FK
    uuid warehouse_id FK
    uuid quote_id FK
    text status
    uuid delivery_address_id FK
  }
  shops {
    uuid id PK
    text code UK
    uuid owner_user_id FK
    text status
    uuid home_warehouse_id FK
    uuid verified_by FK
  }
  warehouses {
    uuid id PK
    uuid branch_id FK
    uuid gst_registration_id FK
    text code UK
    text status
  }
  users {
    uuid id PK
    uuid role_id FK
    text status
  }
  order_items {
    uuid id PK
    uuid order_id FK
    uuid product_id FK
    uuid scheme_id FK
    text status
  }
  products {
    uuid id PK
    text sku UK
    uuid manufacturer_id FK
    uuid brand_id FK
    uuid category_id FK
    uuid tax_rate_id FK
    text barcode UK
    text status
  }
  stock_batches {
    uuid id PK
    uuid product_id FK
    uuid supplier_id FK
  }
  gst_registrations {
    uuid id PK
    text gstin UK
  }
  files {
    uuid id PK
    text storage_key UK
    uuid uploaded_by FK
  }
  orders ||--o{ challans : "order_id"
  shops ||--o{ challans : "shop_id"
  warehouses ||--o{ challans : "warehouse_id"
  users ||--o{ challans : "issued_by"
  challans ||--o{ challan_lines : "challan_id"
  order_items ||--o{ challan_lines : "order_item_id"
  products ||--o{ challan_lines : "product_id"
  stock_batches ||--o{ challan_lines : "batch_id"
  orders ||--o{ invoices : "order_id"
  challans |o--o{ invoices : "challan_id"
  shops ||--o{ invoices : "shop_id"
  warehouses ||--o{ invoices : "warehouse_id"
  gst_registrations ||--o{ invoices : "gst_registration_id"
  users ||--o{ invoices : "generated_by"
  invoices ||--o{ invoice_lines : "invoice_id"
  order_items |o--o{ invoice_lines : "order_item_id"
  products ||--o{ invoice_lines : "product_id"
  stock_batches |o--o{ invoice_lines : "batch_id"
  invoices ||--o| invoice_balances : "invoice_id"
  shops ||--o{ invoice_balances : "shop_id"
  shops ||--o{ payments : "shop_id"
  users ||--o{ payments : "recorded_by"
  users |o--o{ payments : "confirmed_by"
  payments ||--o{ payment_allocations : "payment_id"
  invoices |o--o{ payment_allocations : "invoice_id"
  payment_allocations |o--o{ payment_allocations : "reverses_allocation_id"
  users |o--o{ payment_allocations : "allocated_by"
  shops ||--o{ ledger_entries : "shop_id"
  ledger_entries |o--o{ ledger_entries : "reverses_entry_id"
  users |o--o{ ledger_entries : "created_by"
  files ||--o{ utr_reconciliation_batches : "file_id"
  users ||--o{ utr_reconciliation_batches : "created_by"
  utr_reconciliation_batches ||--o{ utr_reconciliation_lines : "batch_id"
  payments |o--o{ utr_reconciliation_lines : "payment_id"
```
