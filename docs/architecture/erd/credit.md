# ERD: module credit

4 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  credit_applications {
    uuid id PK
    uuid shop_id FK
    text status
    uuid submitted_by FK
    uuid decided_by FK
    uuid second_approver_id FK
  }
  credit_terms {
    uuid id PK
    uuid shop_id FK
    uuid application_id FK
    uuid approved_by FK
    uuid second_approved_by FK
  }
  credit_holds {
    uuid id PK
    uuid shop_id FK
    uuid placed_by FK
    uuid released_by FK
  }
  credit_accounts {
    uuid shop_id PK,FK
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
  shops ||--o{ credit_applications : "shop_id"
  users ||--o{ credit_applications : "submitted_by"
  users |o--o{ credit_applications : "decided_by"
  users |o--o{ credit_applications : "second_approver_id"
  shops ||--o{ credit_terms : "shop_id"
  credit_applications |o--o{ credit_terms : "application_id"
  users ||--o{ credit_terms : "approved_by"
  users |o--o{ credit_terms : "second_approved_by"
  shops ||--o{ credit_holds : "shop_id"
  users |o--o{ credit_holds : "placed_by"
  users |o--o{ credit_holds : "released_by"
  shops ||--o| credit_accounts : "shop_id"
```
