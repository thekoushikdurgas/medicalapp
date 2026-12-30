# ERD: module governance

4 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  audit_logs {
    uuid id PK
    uuid actor_user_id FK
    uuid warehouse_id FK
    uuid shop_id FK
  }
  security_events {
    uuid id PK
    uuid user_id FK
  }
  export_jobs {
    uuid id PK
    uuid requested_by FK
    text status
    uuid file_id FK
    uuid warehouse_id FK
  }
  job_runs {
    uuid id PK
    text status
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
  files {
    uuid id PK
    text storage_key UK
    uuid uploaded_by FK
  }
  users |o--o{ audit_logs : "actor_user_id"
  warehouses |o--o{ audit_logs : "warehouse_id"
  shops |o--o{ audit_logs : "shop_id"
  users |o--o{ security_events : "user_id"
  users ||--o{ export_jobs : "requested_by"
  files |o--o{ export_jobs : "file_id"
  warehouses |o--o{ export_jobs : "warehouse_id"
```
