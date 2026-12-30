# ERD: module orders

13 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  carts {
    uuid id PK
    uuid shop_id FK
    uuid created_by FK
    text status
  }
  cart_items {
    uuid id PK
    uuid cart_id FK
    uuid product_id FK
  }
  quotes {
    uuid id PK
    uuid shop_id FK
    uuid cart_id FK
    uuid warehouse_id FK
    text status
    uuid created_by FK
  }
  quote_lines {
    uuid id PK
    uuid quote_id FK
    uuid product_id FK
    uuid scheme_id FK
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
  order_items {
    uuid id PK
    uuid order_id FK
    uuid product_id FK
    uuid scheme_id FK
    text status
  }
  order_status_history {
    uuid id PK
    uuid order_id FK
    uuid actor_user_id FK
  }
  order_exceptions {
    uuid id PK
    uuid order_id FK
    text status
    uuid opened_by FK
    uuid resolved_by FK
  }
  stock_reservations {
    uuid id PK
    uuid order_item_id FK
    uuid warehouse_id FK
    uuid batch_id FK
    uuid product_id FK
    text status
  }
  pick_lists {
    uuid id PK
    uuid order_id FK
    uuid warehouse_id FK
    text status
    uuid assigned_to FK
    uuid verified_by FK
  }
  pick_list_lines {
    uuid id PK
    uuid pick_list_id FK
    uuid reservation_id FK,UK
    text status
  }
  packages {
    uuid id PK
    uuid order_id FK
    text barcode UK
    uuid packed_by FK
  }
  package_items {
    uuid package_id PK,FK
    uuid order_item_id PK,FK
    uuid batch_id PK,FK
  }
  shops {
    uuid id PK
    text code UK
    uuid owner_user_id FK
    text status
    uuid home_warehouse_id FK
    uuid verified_by FK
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
  warehouses {
    uuid id PK
    uuid branch_id FK
    uuid gst_registration_id FK
    text code UK
    text status
  }
  trade_schemes {
    uuid id PK
    text code UK
    uuid product_id FK
    uuid warehouse_id FK
    text status
    uuid created_by FK
  }
  shop_addresses {
    uuid id PK
    uuid shop_id FK
    text status
  }
  stock_batches {
    uuid id PK
    uuid product_id FK
    uuid supplier_id FK
  }
  shops ||--o{ carts : "shop_id"
  users ||--o{ carts : "created_by"
  carts ||--o{ cart_items : "cart_id"
  products ||--o{ cart_items : "product_id"
  shops ||--o{ quotes : "shop_id"
  carts |o--o{ quotes : "cart_id"
  warehouses ||--o{ quotes : "warehouse_id"
  users ||--o{ quotes : "created_by"
  quotes ||--o{ quote_lines : "quote_id"
  products ||--o{ quote_lines : "product_id"
  trade_schemes |o--o{ quote_lines : "scheme_id"
  shops ||--o{ orders : "shop_id"
  users ||--o{ orders : "placed_by"
  warehouses ||--o{ orders : "warehouse_id"
  quotes |o--o{ orders : "quote_id"
  shop_addresses ||--o{ orders : "delivery_address_id"
  orders ||--o{ order_items : "order_id"
  products ||--o{ order_items : "product_id"
  trade_schemes |o--o{ order_items : "scheme_id"
  orders ||--o{ order_status_history : "order_id"
  users |o--o{ order_status_history : "actor_user_id"
  orders ||--o{ order_exceptions : "order_id"
  users |o--o{ order_exceptions : "opened_by"
  users |o--o{ order_exceptions : "resolved_by"
  order_items ||--o{ stock_reservations : "order_item_id"
  warehouses ||--o{ stock_reservations : "warehouse_id"
  stock_batches ||--o{ stock_reservations : "batch_id"
  products ||--o{ stock_reservations : "product_id"
  orders ||--o{ pick_lists : "order_id"
  warehouses ||--o{ pick_lists : "warehouse_id"
  users |o--o{ pick_lists : "assigned_to"
  users |o--o{ pick_lists : "verified_by"
  pick_lists ||--o{ pick_list_lines : "pick_list_id"
  stock_reservations ||--o| pick_list_lines : "reservation_id"
  orders ||--o{ packages : "order_id"
  users ||--o{ packages : "packed_by"
  packages ||--o{ package_items : "package_id"
  order_items ||--o{ package_items : "order_item_id"
  stock_batches ||--o{ package_items : "batch_id"
```
