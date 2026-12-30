# ERD: module returns

6 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  challan_returns {
    uuid id PK
    text return_number UK
    uuid challan_id FK
    uuid stop_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    text status
    uuid requested_by FK
    uuid received_by FK
  }
  challan_return_items {
    uuid id PK
    uuid challan_return_id FK
    uuid challan_line_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  sales_returns {
    uuid id PK
    text return_number UK
    uuid invoice_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    text status
    uuid requested_by FK
    uuid approved_by FK
    uuid inspected_by FK
  }
  sales_return_items {
    uuid id PK
    uuid sales_return_id FK
    uuid invoice_line_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  credit_notes {
    uuid id PK
    text credit_note_number UK
    uuid sales_return_id FK,UK
    uuid invoice_id FK
    uuid shop_id FK
    uuid issued_by FK
  }
  credit_note_lines {
    uuid id PK
    uuid credit_note_id FK
    uuid invoice_line_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  challans {
    uuid id PK
    text challan_number UK
    uuid order_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    uuid issued_by FK
  }
  delivery_stops {
    uuid id PK
    uuid trip_id FK
    uuid order_id FK
    uuid invoice_id FK
    uuid challan_id FK
    text status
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
  challan_lines {
    uuid id PK
    uuid challan_id FK
    uuid order_item_id FK
    uuid product_id FK
    uuid batch_id FK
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
  challans ||--o{ challan_returns : "challan_id"
  delivery_stops |o--o{ challan_returns : "stop_id"
  shops ||--o{ challan_returns : "shop_id"
  warehouses ||--o{ challan_returns : "warehouse_id"
  users ||--o{ challan_returns : "requested_by"
  users |o--o{ challan_returns : "received_by"
  challan_returns ||--o{ challan_return_items : "challan_return_id"
  challan_lines ||--o{ challan_return_items : "challan_line_id"
  products ||--o{ challan_return_items : "product_id"
  stock_batches ||--o{ challan_return_items : "batch_id"
  invoices ||--o{ sales_returns : "invoice_id"
  shops ||--o{ sales_returns : "shop_id"
  warehouses ||--o{ sales_returns : "warehouse_id"
  users ||--o{ sales_returns : "requested_by"
  users |o--o{ sales_returns : "approved_by"
  users |o--o{ sales_returns : "inspected_by"
  sales_returns ||--o{ sales_return_items : "sales_return_id"
  invoice_lines ||--o{ sales_return_items : "invoice_line_id"
  products ||--o{ sales_return_items : "product_id"
  stock_batches |o--o{ sales_return_items : "batch_id"
  sales_returns ||--o| credit_notes : "sales_return_id"
  invoices ||--o{ credit_notes : "invoice_id"
  shops ||--o{ credit_notes : "shop_id"
  users ||--o{ credit_notes : "issued_by"
  credit_notes ||--o{ credit_note_lines : "credit_note_id"
  invoice_lines ||--o{ credit_note_lines : "invoice_line_id"
  products ||--o{ credit_note_lines : "product_id"
  stock_batches |o--o{ credit_note_lines : "batch_id"
```
