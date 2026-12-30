# ERD: module onboarding

10 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  shops {
    uuid id PK
    text code UK
    uuid owner_user_id FK
    text status
    uuid home_warehouse_id FK
    uuid verified_by FK
  }
  shop_members {
    uuid shop_id PK,FK
    uuid user_id PK,FK
    text status
  }
  shop_licences {
    uuid id PK
    uuid shop_id FK
    uuid file_id FK
  }
  shop_addresses {
    uuid id PK
    uuid shop_id FK
    text status
  }
  kyc_cases {
    uuid id PK
    uuid shop_id FK
    text status
    uuid reviewer_user_id FK
  }
  kyc_case_documents {
    uuid id PK
    uuid kyc_case_id FK
    uuid file_id FK
  }
  kyc_case_events {
    uuid id PK
    uuid kyc_case_id FK
    uuid actor_user_id FK
  }
  shop_profile_change_requests {
    uuid id PK
    uuid shop_id FK
    text status
    uuid requested_by FK
    uuid reviewed_by FK
  }
  rider_profiles {
    uuid id PK
    uuid user_id FK,UK
    uuid home_warehouse_id FK
    uuid verified_by FK
  }
  rider_documents {
    uuid id PK
    uuid rider_profile_id FK
    uuid file_id FK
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
  files {
    uuid id PK
    text storage_key UK
    uuid uploaded_by FK
  }
  users ||--o{ shops : "owner_user_id"
  warehouses |o--o{ shops : "home_warehouse_id"
  users |o--o{ shops : "verified_by"
  shops ||--o{ shop_members : "shop_id"
  users ||--o{ shop_members : "user_id"
  shops ||--o{ shop_licences : "shop_id"
  files |o--o{ shop_licences : "file_id"
  shops ||--o{ shop_addresses : "shop_id"
  shops ||--o{ kyc_cases : "shop_id"
  users |o--o{ kyc_cases : "reviewer_user_id"
  kyc_cases ||--o{ kyc_case_documents : "kyc_case_id"
  files ||--o{ kyc_case_documents : "file_id"
  kyc_cases ||--o{ kyc_case_events : "kyc_case_id"
  users ||--o{ kyc_case_events : "actor_user_id"
  shops ||--o{ shop_profile_change_requests : "shop_id"
  users ||--o{ shop_profile_change_requests : "requested_by"
  users |o--o{ shop_profile_change_requests : "reviewed_by"
  users ||--o| rider_profiles : "user_id"
  warehouses |o--o{ rider_profiles : "home_warehouse_id"
  users |o--o{ rider_profiles : "verified_by"
  rider_profiles ||--o{ rider_documents : "rider_profile_id"
  files ||--o{ rider_documents : "file_id"
```
