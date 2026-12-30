# ERD: module procurement

5 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  purchase_orders {
    uuid id PK
    text po_number UK
    uuid supplier_id FK
    uuid warehouse_id FK
    text status
    uuid created_by FK
    uuid approved_by FK
  }
  purchase_order_items {
    uuid id PK
    uuid purchase_order_id FK
    uuid product_id FK
    uuid tax_rate_id FK
  }
  goods_receipts {
    uuid id PK
    text grn_number UK
    uuid purchase_order_id FK
    uuid supplier_id FK
    uuid warehouse_id FK
    text status
    uuid received_by FK
    uuid import_job_id FK
  }
  goods_receipt_items {
    uuid id PK
    uuid goods_receipt_id FK
    uuid po_item_id FK
    uuid product_id FK
    uuid batch_id FK
  }
  receipt_discrepancies {
    uuid id PK
    uuid goods_receipt_id FK
    uuid goods_receipt_item_id FK
    text status
    uuid resolved_by FK
  }
  suppliers {
    uuid id PK
    text code UK
    text status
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
  tax_rates {
    uuid id PK
    text code UK
  }
  import_jobs {
    uuid id PK
    uuid file_id FK
    text status
    uuid warehouse_id FK
    uuid requested_by FK
  }
  stock_batches {
    uuid id PK
    uuid product_id FK
    uuid supplier_id FK
  }
  suppliers ||--o{ purchase_orders : "supplier_id"
  warehouses ||--o{ purchase_orders : "warehouse_id"
  users ||--o{ purchase_orders : "created_by"
  users |o--o{ purchase_orders : "approved_by"
  purchase_orders ||--o{ purchase_order_items : "purchase_order_id"
  products ||--o{ purchase_order_items : "product_id"
  tax_rates ||--o{ purchase_order_items : "tax_rate_id"
  purchase_orders |o--o{ goods_receipts : "purchase_order_id"
  suppliers ||--o{ goods_receipts : "supplier_id"
  warehouses ||--o{ goods_receipts : "warehouse_id"
  users ||--o{ goods_receipts : "received_by"
  import_jobs |o--o{ goods_receipts : "import_job_id"
  goods_receipts ||--o{ goods_receipt_items : "goods_receipt_id"
  purchase_order_items |o--o{ goods_receipt_items : "po_item_id"
  products ||--o{ goods_receipt_items : "product_id"
  stock_batches ||--o{ goods_receipt_items : "batch_id"
  goods_receipts ||--o{ receipt_discrepancies : "goods_receipt_id"
  goods_receipt_items |o--o{ receipt_discrepancies : "goods_receipt_item_id"
  users |o--o{ receipt_discrepancies : "resolved_by"
```
