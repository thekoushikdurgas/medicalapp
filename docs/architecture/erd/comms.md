# ERD: module comms

11 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  notifications {
    uuid id PK
    uuid user_id FK
  }
  notification_preferences {
    uuid id PK
    uuid user_id FK
  }
  notification_deliveries {
    uuid id PK
    uuid notification_id FK
    text status
  }
  push_devices {
    uuid id PK
    uuid user_id FK
    text token UK
  }
  support_tickets {
    uuid id PK
    text ticket_number UK
    uuid requester_user_id FK
    uuid shop_id FK
    text status
    uuid assigned_to FK
  }
  support_ticket_messages {
    uuid id PK
    uuid ticket_id FK
    uuid author_user_id FK
    uuid file_id FK
  }
  partner_enquiries {
    uuid id PK
    text status
    uuid handled_by FK
  }
  announcements {
    uuid id PK
    text status
    uuid branch_id FK
    uuid warehouse_id FK
    uuid created_by FK
  }
  announcement_audiences {
    uuid announcement_id PK,FK
    uuid role_id PK,FK
  }
  legal_documents {
    uuid id PK
    text status
    uuid published_by FK
  }
  tracking_tokens {
    uuid id PK
    uuid order_id FK
    text token_hash UK
  }
  users {
    uuid id PK
    uuid role_id FK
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
  roles {
    uuid id PK
    text code UK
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
  users ||--o{ notifications : "user_id"
  users ||--o{ notification_preferences : "user_id"
  notifications ||--o{ notification_deliveries : "notification_id"
  users ||--o{ push_devices : "user_id"
  users ||--o{ support_tickets : "requester_user_id"
  shops |o--o{ support_tickets : "shop_id"
  users |o--o{ support_tickets : "assigned_to"
  support_tickets ||--o{ support_ticket_messages : "ticket_id"
  users ||--o{ support_ticket_messages : "author_user_id"
  files |o--o{ support_ticket_messages : "file_id"
  users |o--o{ partner_enquiries : "handled_by"
  branches |o--o{ announcements : "branch_id"
  warehouses |o--o{ announcements : "warehouse_id"
  users ||--o{ announcements : "created_by"
  announcements ||--o{ announcement_audiences : "announcement_id"
  roles ||--o{ announcement_audiences : "role_id"
  users |o--o{ legal_documents : "published_by"
  orders ||--o{ tracking_tokens : "order_id"
```
