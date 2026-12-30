# ERD: module catalogue

8 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  suppliers {
    uuid id PK
    text code UK
    text status
  }
  manufacturers {
    uuid id PK
    text status
  }
  brands {
    uuid id PK
    uuid manufacturer_id FK
    text status
  }
  categories {
    uuid id PK
    uuid parent_id FK
    text slug UK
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
  product_prices {
    uuid id PK
    uuid product_id FK
    uuid created_by FK
  }
  trade_schemes {
    uuid id PK
    text code UK
    uuid product_id FK
    uuid warehouse_id FK
    text status
    uuid created_by FK
  }
  favourite_products {
    uuid shop_id PK,FK
    uuid product_id PK,FK
  }
  tax_rates {
    uuid id PK
    text code UK
  }
  users {
    uuid id PK
    uuid role_id FK
    text status
  }
  warehouses {
    uuid id PK
    uuid branch_id FK
    uuid gst_registration_id FK
    text code UK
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
  manufacturers ||--o{ brands : "manufacturer_id"
  categories |o--o{ categories : "parent_id"
  manufacturers ||--o{ products : "manufacturer_id"
  brands |o--o{ products : "brand_id"
  categories ||--o{ products : "category_id"
  tax_rates ||--o{ products : "tax_rate_id"
  products ||--o{ product_prices : "product_id"
  users ||--o{ product_prices : "created_by"
  products ||--o{ trade_schemes : "product_id"
  warehouses |o--o{ trade_schemes : "warehouse_id"
  users ||--o{ trade_schemes : "created_by"
  shops ||--o{ favourite_products : "shop_id"
  products ||--o{ favourite_products : "product_id"
```
