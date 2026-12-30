# ERD: module organisation

9 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  tax_rates {
    uuid id PK
    text code UK
  }
  organizations {
    uuid id PK
  }
  branches {
    uuid id PK
    uuid organization_id FK
    text code UK
    text status
  }
  gst_registrations {
    uuid id PK
    text gstin UK
  }
  warehouses {
    uuid id PK
    uuid branch_id FK
    uuid gst_registration_id FK
    text code UK
    text status
  }
  warehouse_zones {
    uuid id PK
    uuid warehouse_id FK
  }
  warehouse_bins {
    uuid id PK
    uuid warehouse_id FK
    uuid zone_id FK
    text status
  }
  warehouse_policies {
    uuid id PK
    uuid warehouse_id FK,UK
  }
  service_area_pincodes {
    text pincode PK
    uuid warehouse_id FK
  }
  organizations ||--o{ branches : "organization_id"
  branches ||--o{ warehouses : "branch_id"
  gst_registrations ||--o{ warehouses : "gst_registration_id"
  warehouses ||--o{ warehouse_zones : "warehouse_id"
  warehouses ||--o{ warehouse_bins : "warehouse_id"
  warehouse_zones ||--o{ warehouse_bins : "zone_id"
  warehouses ||--o| warehouse_policies : "warehouse_id"
  warehouses ||--o{ service_area_pincodes : "warehouse_id"
```
