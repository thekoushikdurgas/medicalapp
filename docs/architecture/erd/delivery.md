# ERD: module delivery

11 tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.

```mermaid
erDiagram
  delivery_trips {
    uuid id PK
    text trip_number UK
    uuid warehouse_id FK
    uuid rider_user_id FK
    text status
    uuid handover_confirmed_by FK
    uuid created_by FK
  }
  trip_offers {
    uuid id PK
    uuid trip_id FK
    uuid rider_user_id FK
    text status
  }
  delivery_stops {
    uuid id PK
    uuid trip_id FK
    uuid order_id FK
    uuid invoice_id FK
    uuid challan_id FK
    text status
  }
  delivery_stop_items {
    uuid id PK
    uuid stop_id FK
    uuid order_item_id FK
    uuid batch_id FK
  }
  delivery_milestones {
    uuid id PK
    uuid trip_id FK
    uuid stop_id FK
    uuid client_event_id UK
    uuid recorded_by FK
  }
  delivery_verifications {
    uuid id PK
    uuid stop_id FK,UK
    uuid verified_by FK
  }
  proof_of_delivery {
    uuid id PK
    uuid stop_id FK,UK
    uuid signature_file_id FK
    uuid photo_file_id FK
    uuid client_event_id UK
    uuid submitted_by FK
  }
  delivery_collections {
    uuid id PK
    uuid stop_id FK
    uuid trip_id FK
    uuid rider_user_id FK
    uuid shop_id FK
    text status
    uuid payment_id FK,UK
    uuid client_event_id UK
  }
  cash_handovers {
    uuid id PK
    uuid warehouse_id FK
    uuid rider_user_id FK
    text status
    uuid confirmed_by FK
  }
  cash_handover_collections {
    uuid handover_id FK
    uuid collection_id PK,FK
  }
  rider_earnings {
    uuid id PK
    uuid rider_user_id FK
    uuid trip_id FK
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
  invoices {
    uuid id PK
    text invoice_number UK
    uuid order_id FK
    uuid challan_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    uuid gst_registration_id FK
    uuid generated_by FK
  }
  challans {
    uuid id PK
    text challan_number UK
    uuid order_id FK
    uuid shop_id FK
    uuid warehouse_id FK
    uuid issued_by FK
  }
  order_items {
    uuid id PK
    uuid order_id FK
    uuid product_id FK
    uuid scheme_id FK
    text status
  }
  stock_batches {
    uuid id PK
    uuid product_id FK
    uuid supplier_id FK
  }
  files {
    uuid id PK
    text storage_key UK
    uuid uploaded_by FK
  }
  shops {
    uuid id PK
    text code UK
    uuid owner_user_id FK
    text status
    uuid home_warehouse_id FK
    uuid verified_by FK
  }
  payments {
    uuid id PK
    text payment_number UK
    uuid shop_id FK
    text status
    uuid recorded_by FK
    uuid confirmed_by FK
  }
  warehouses ||--o{ delivery_trips : "warehouse_id"
  users |o--o{ delivery_trips : "rider_user_id"
  users |o--o{ delivery_trips : "handover_confirmed_by"
  users ||--o{ delivery_trips : "created_by"
  delivery_trips ||--o{ trip_offers : "trip_id"
  users ||--o{ trip_offers : "rider_user_id"
  delivery_trips ||--o{ delivery_stops : "trip_id"
  orders ||--o{ delivery_stops : "order_id"
  invoices |o--o{ delivery_stops : "invoice_id"
  challans |o--o{ delivery_stops : "challan_id"
  delivery_stops ||--o{ delivery_stop_items : "stop_id"
  order_items ||--o{ delivery_stop_items : "order_item_id"
  stock_batches ||--o{ delivery_stop_items : "batch_id"
  delivery_trips ||--o{ delivery_milestones : "trip_id"
  delivery_stops |o--o{ delivery_milestones : "stop_id"
  users ||--o{ delivery_milestones : "recorded_by"
  delivery_stops ||--o| delivery_verifications : "stop_id"
  users ||--o{ delivery_verifications : "verified_by"
  delivery_stops ||--o| proof_of_delivery : "stop_id"
  files |o--o{ proof_of_delivery : "signature_file_id"
  files ||--o{ proof_of_delivery : "photo_file_id"
  users ||--o{ proof_of_delivery : "submitted_by"
  delivery_stops ||--o{ delivery_collections : "stop_id"
  delivery_trips ||--o{ delivery_collections : "trip_id"
  users ||--o{ delivery_collections : "rider_user_id"
  shops ||--o{ delivery_collections : "shop_id"
  payments |o--o| delivery_collections : "payment_id"
  warehouses ||--o{ cash_handovers : "warehouse_id"
  users ||--o{ cash_handovers : "rider_user_id"
  users |o--o{ cash_handovers : "confirmed_by"
  cash_handovers ||--o{ cash_handover_collections : "handover_id"
  delivery_collections ||--o| cash_handover_collections : "collection_id"
  users ||--o{ rider_earnings : "rider_user_id"
  delivery_trips |o--o{ rider_earnings : "trip_id"
```
