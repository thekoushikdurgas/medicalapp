# ERD: module inventory

10 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  stock_batches {
    uuid id PK
    uuid product_id FK
    uuid supplier_id FK
  }
  stock_balances {
    uuid warehouse_id PK,FK
    uuid batch_id PK,FK
    uuid product_id FK
  }
  stock_movements {
    uuid id PK
    uuid warehouse_id FK
    uuid batch_id FK
    uuid product_id FK
    uuid actor_user_id FK
  }
  stock_adjustments {
    uuid id PK
    text adjustment_number UK
    uuid warehouse_id FK
    uuid batch_id FK
    uuid product_id FK
    text status
    uuid requested_by FK
    uuid approved_by FK
    uuid posted_movement_id FK
  }
  quarantine_holds {
    uuid id PK
    uuid warehouse_id FK
    uuid batch_id FK
    text status
    uuid placed_by FK
    uuid closed_by FK
  }
  stock_transfers {
    uuid id PK
    text transfer_number UK
    uuid from_warehouse_id FK
    uuid to_warehouse_id FK
    text status
    uuid created_by FK
    uuid received_by FK
  }
  stock_transfer_items {
    uuid id PK
    uuid transfer_id FK
    uuid batch_id FK
    uuid product_id FK
  }
  stock_audits {
    uuid id PK
    text audit_number UK
    uuid warehouse_id FK
    uuid zone_id FK
    text status
    uuid started_by FK
    uuid approved_by FK
  }
  stock_audit_lines {
    uuid id PK
    uuid audit_id FK
    uuid batch_id FK
    uuid product_id FK
    uuid adjustment_id FK
  }
  reorder_floors {
    uuid id PK
    uuid warehouse_id FK
    uuid product_id FK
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
  warehouse_zones {
    uuid id PK
    uuid warehouse_id FK
  }
  products ||--o{ stock_batches : "product_id"
  suppliers |o--o{ stock_batches : "supplier_id"
  warehouses ||--o{ stock_balances : "warehouse_id"
  stock_batches ||--o{ stock_balances : "batch_id"
  products ||--o{ stock_balances : "product_id"
  warehouses ||--o{ stock_movements : "warehouse_id"
  stock_batches ||--o{ stock_movements : "batch_id"
  products ||--o{ stock_movements : "product_id"
  users |o--o{ stock_movements : "actor_user_id"
  warehouses ||--o{ stock_adjustments : "warehouse_id"
  stock_batches ||--o{ stock_adjustments : "batch_id"
  products ||--o{ stock_adjustments : "product_id"
  users ||--o{ stock_adjustments : "requested_by"
  users |o--o{ stock_adjustments : "approved_by"
  stock_movements |o--o{ stock_adjustments : "posted_movement_id"
  warehouses ||--o{ quarantine_holds : "warehouse_id"
  stock_batches ||--o{ quarantine_holds : "batch_id"
  users |o--o{ quarantine_holds : "placed_by"
  users |o--o{ quarantine_holds : "closed_by"
  warehouses ||--o{ stock_transfers : "from_warehouse_id"
  warehouses ||--o{ stock_transfers : "to_warehouse_id"
  users ||--o{ stock_transfers : "created_by"
  users |o--o{ stock_transfers : "received_by"
  stock_transfers ||--o{ stock_transfer_items : "transfer_id"
  stock_batches ||--o{ stock_transfer_items : "batch_id"
  products ||--o{ stock_transfer_items : "product_id"
  warehouses ||--o{ stock_audits : "warehouse_id"
  warehouse_zones |o--o{ stock_audits : "zone_id"
  users ||--o{ stock_audits : "started_by"
  users |o--o{ stock_audits : "approved_by"
  stock_audits ||--o{ stock_audit_lines : "audit_id"
  stock_batches ||--o{ stock_audit_lines : "batch_id"
  products ||--o{ stock_audit_lines : "product_id"
  stock_adjustments |o--o{ stock_audit_lines : "adjustment_id"
  warehouses ||--o{ reorder_floors : "warehouse_id"
  products ||--o{ reorder_floors : "product_id"
```
