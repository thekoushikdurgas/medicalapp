# ERD: module identity

11 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  roles {
    uuid id PK
    text code UK
  }
  permissions {
    uuid id PK
    text code UK
  }
  role_permissions {
    uuid role_id PK,FK
    uuid permission_id PK,FK
  }
  permission_groups {
    uuid id PK
    uuid role_id FK
  }
  permission_group_permissions {
    uuid group_id PK,FK
    uuid permission_id PK,FK
  }
  users {
    uuid id PK
    uuid role_id FK
    text status
  }
  user_permission_groups {
    uuid user_id PK,FK
    uuid group_id PK,FK
  }
  user_scope_assignments {
    uuid id PK
    uuid user_id FK
    uuid branch_id FK
    uuid warehouse_id FK
    uuid assigned_by FK
  }
  user_sessions {
    uuid id PK
    uuid user_id FK
    text refresh_token_hash UK
    text status
    uuid rotated_from_id FK
  }
  otp_challenges {
    uuid id PK
    uuid user_id FK
  }
  user_preferences {
    uuid user_id PK,FK
  }
  branches {
    uuid id PK
    uuid organization_id FK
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
  roles ||--o{ role_permissions : "role_id"
  permissions ||--o{ role_permissions : "permission_id"
  roles ||--o{ permission_groups : "role_id"
  permission_groups ||--o{ permission_group_permissions : "group_id"
  permissions ||--o{ permission_group_permissions : "permission_id"
  roles ||--o{ users : "role_id"
  users ||--o{ user_permission_groups : "user_id"
  permission_groups ||--o{ user_permission_groups : "group_id"
  users ||--o{ user_scope_assignments : "user_id"
  branches |o--o{ user_scope_assignments : "branch_id"
  warehouses |o--o{ user_scope_assignments : "warehouse_id"
  users |o--o{ user_scope_assignments : "assigned_by"
  users ||--o{ user_sessions : "user_id"
  user_sessions |o--o{ user_sessions : "rotated_from_id"
  users |o--o{ otp_challenges : "user_id"
  users ||--o| user_preferences : "user_id"
```
