# ERD: module platform

6 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  files {
    uuid id PK
    text storage_key UK
    uuid uploaded_by FK
  }
  idempotency_keys {
    uuid id PK
    uuid actor_user_id FK
    text status
  }
  outbox_events {
    uuid id PK
    text status
  }
  number_series {
    uuid id PK
    uuid warehouse_id FK
  }
  system_settings {
    uuid id PK
    text key UK
    uuid updated_by FK
  }
  import_jobs {
    uuid id PK
    uuid file_id FK
    text status
    uuid warehouse_id FK
    uuid requested_by FK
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
  users |o--o{ files : "uploaded_by"
  users ||--o{ idempotency_keys : "actor_user_id"
  warehouses |o--o{ number_series : "warehouse_id"
  users |o--o{ system_settings : "updated_by"
  files ||--o{ import_jobs : "file_id"
  warehouses |o--o{ import_jobs : "warehouse_id"
  users ||--o{ import_jobs : "requested_by"
```
