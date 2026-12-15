# Database Schema Reference — Pharmacy Fantasy

> **Authoritative ORM:** [`backend/app/db/models.py`](file:///e:/chanchal/pharmacyfantasy/backend/app/db/models.py) (`51` SQLAlchemy 2.0 mapped tables, `23` PostgreSQL enum types)  
> **Alembic Migrations:** [`0001_initial_schema.py`](file:///e:/chanchal/pharmacyfantasy/backend/alembic/versions/0001_initial_schema.py) (`0001_initial`) → [`0002_complete_v1_schema.py`](file:///e:/chanchal/pharmacyfantasy/backend/alembic/versions/0002_complete_v1_schema.py) (`0002_complete_v1_schema`)  
> **Governance:** [`AGENTS.md`](file:///e:/chanchal/pharmacyfantasy/AGENTS.md), [`docs/DATABASE_GUIDE.md`](DATABASE_GUIDE.md), [`docs/adr/0002-postgresql-as-primary-database.md`](adr/0002-postgresql-as-primary-database.md), [`docs/adr/0003-fefo-batch-allocation.md`](adr/0003-fefo-batch-allocation.md)

---

## 1. Design Principles & Non-Negotiable Invariants

1. **PostgreSQL Primary Store:** UUID primary keys (`UUID(as_uuid=True)`), timezone-aware UTC timestamps (`TIMESTAMPTZ` via `DateTime(timezone=True)`), and `JSONB` payloads (`JSON().with_variant(JSONB(), "postgresql")`).
2. **Exact Monetary & Tax Precision:** All monetary amounts, rates, percentages, and coordinates use `NUMERIC` (`Decimal`) — never binary floating point (`float`).
3. **Supplier Offers Are Not Inventory:** `supplier_offers` are commercial records only; physical stock batches (`stock_batches`) are created/incremented only from verified `goods_receipt_lines`.
4. **Transactional FEFO & Quality Isolation:** `stock_batches` separates `quantity_received`, `quantity_available`, `quantity_reserved`, `quantity_sold`, `quantity_damaged`, and `free_quantity_received`, enforced with non-negative check constraints and `quality_status` / `is_quarantined` / `is_recalled` / `is_damaged` flags.
5. **Immutable Financial & Audit History:** `invoices`, `invoice_lines`, `credit_notes`, `customer_ledger_entries`, `supplier_ledger_entries`, `stock_movements`, `order_status_history`, and `audit_events` are append-only/snapshot tables with unique source-document constraints and reversal links (`reversal_of_entry_id`).
6. **External Supplier Tenant Isolation:** External supplier actors authenticate via `supplier_users` scoped to `suppliers.id` (`ActorType.SUPPLIER_USER`), separate from the five internal roles (`SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`).
7. **Protected Object Keys Over Raw Blobs:** Sensitive documents (chemist/supplier KYC licences, POD signatures/photos, invoice/credit-note PDFs) live in private object storage and are referenced via `document_metadata.object_key`.
8. **Zero Hardcoded Policy / Tax Constants in Schema:** Seller legal entity/GSTIN/DL live on `warehouses`; tax slabs live in effective-dated `tax_configurations`; operational thresholds live in `system_config`.

---

## 2. Entity-Relationship Overview

```mermaid
erDiagram
  users ||--o| shopkeeper_profiles : has
  users ||--o| delivery_profiles : has
  users ||--o| supplier_users : optional_link
  suppliers ||--o{ supplier_users : employs
  suppliers ||--o{ supplier_offers : publishes
  suppliers ||--o{ purchase_orders : receives
  warehouses ||--o{ storage_locations : contains
  warehouses ||--o{ stock_batches : holds
  products ||--o{ supplier_offers : offered_as
  products ||--o{ stock_batches : stocked_as
  purchase_orders ||--o{ goods_receipts : fulfilled_by
  goods_receipts ||--o{ goods_receipt_lines : contains
  goods_receipt_lines ||--o{ stock_batches : creates
  stock_batches ||--o{ stock_movements : logs
  users ||--o{ orders : places
  shopkeeper_profiles ||--o{ orders : owns
  orders ||--|{ order_items : contains
  order_items ||--o{ order_allocations : reserves
  stock_batches ||--o{ order_allocations : allocates
  orders ||--o{ delivery_challans : dispatches
  orders ||--o{ delivery_assignments : assigned_to
  delivery_assignments ||--o{ pod_records : evidenced_by
  orders ||--o{ invoices : billed_as
  invoices ||--|{ invoice_lines : contains
  invoices ||--o{ invoice_returns : returned_via
  invoice_returns ||--o| credit_notes : issues
  shopkeeper_profiles ||--o{ advance_payments : deposits
  shopkeeper_profiles ||--o{ payments : pays
  invoices ||--o{ payment_allocations : settled_by
  shopkeeper_profiles ||--o{ customer_ledger_entries : posts
  suppliers ||--o{ supplier_ledger_entries : posts
```

---

## 3. PostgreSQL Enum Types (`23`)

| Enum Name | Values | Migration |
|---|---|---|
| `user_role` | `SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER` | `0001_initial` |
| `shopkeeper_status` | `PENDING`, `APPROVED`, `REJECTED` | `0001_initial` |
| `order_status` | `DRAFT`, `PLACED`, `CONFIRMED`, `PICKING`, `PACKED`, `DISPATCHED`, `DELIVERED`, `CANCELLED` | `0001_initial` |
| `actor_type` | `INTERNAL_USER`, `SUPPLIER_USER`, `SYSTEM` | `0002_complete_v1_schema` |
| `supplier_status` | `PENDING`, `APPROVED`, `REJECTED`, `SUSPENDED` | `0002_complete_v1_schema` |
| `offer_review_status` | `SUBMITTED`, `UNDER_REVIEW`, `APPROVED`, `REJECTED`, `EXPIRED` | `0002_complete_v1_schema` |
| `purchase_order_status` | `DRAFT`, `SUBMITTED`, `APPROVED`, `SENT_TO_SUPPLIER`, `ACKNOWLEDGED`, `PARTIALLY_RECEIVED`, `RECEIVED`, `CLOSED`, `CANCELLED` | `0002_complete_v1_schema` |
| `goods_receipt_status` | `DRAFT`, `INSPECTING`, `PARTIALLY_ACCEPTED`, `POSTED`, `REJECTED` | `0002_complete_v1_schema` |
| `inspection_status` | `PENDING`, `ACCEPTED`, `REJECTED`, `QUARANTINED` | `0002_complete_v1_schema` |
| `batch_quality_status` | `PENDING_INSPECTION`, `ACCEPTED`, `QUARANTINED`, `DAMAGED`, `RECALLED`, `EXPIRED` | `0002_complete_v1_schema` |
| `allocation_status` | `RESERVED`, `PICKED`, `DISPATCHED`, `RELEASED` | `0002_complete_v1_schema` |
| `challan_status` | `ISSUED`, `IN_TRANSIT`, `DELIVERED`, `PARTIALLY_RETURNED`, `RETURNED`, `CANCELLED` | `0002_complete_v1_schema` |
| `delivery_status` | `ASSIGNED`, `PICKED_UP`, `IN_TRANSIT`, `DELIVERED`, `FAILED` | `0002_complete_v1_schema` |
| `pod_evidence_type` | `DIGITAL_SIGNATURE`, `COUNTER_STAMP_PHOTO`, `OTP_VERIFICATION`, `RECIPIENT_PHOTO` | `0002_complete_v1_schema` |
| `invoice_status` | `POSTED`, `PARTIALLY_PAID`, `PAID`, `CREDITED`, `VOID_REVERSED` | `0002_complete_v1_schema` |
| `return_disposition_status` | `QUARANTINED`, `RESTOCKED`, `SCRAPPED`, `SUPPLIER_RETURNED` | `0002_complete_v1_schema` |
| `payment_method` | `CASH`, `UPI`, `CHEQUE`, `BANK_TRANSFER` | `0002_complete_v1_schema` |
| `payment_status` | `RECORDED`, `VERIFIED`, `REVERSED`, `BOUNCED` | `0002_complete_v1_schema` |
| `ledger_direction` | `DEBIT`, `CREDIT` | `0002_complete_v1_schema` |
| `scheme_type` | `BONUS_QTY`, `PERCENT_DISCOUNT`, `COMBINED` | `0002_complete_v1_schema` |
| `outbox_status` | `QUEUED`, `SENT`, `DELIVERED`, `FAILED`, `SUPPRESSED` | `0002_complete_v1_schema` |
| `storage_zone_type` | `AMBIENT`, `COLD_CHAIN`, `QUARANTINE`, `NARCOTIC`, `DISPATCH_BAY` | `0002_complete_v1_schema` |
| `idempotency_status` | `PROCESSING`, `COMPLETED`, `FAILED` | `0002_complete_v1_schema` |

---

## 4. Complete Table Inventory (`51` Tables)

### 4.1 Identity, Sessions, Governance & Documents (`11` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `users` | `User` | `id` (PK), `email`, `phone`, `password_hash`, `role` (`user_role`), `full_name`, `is_active`, `failed_login_attempts`, `locked_until`, `last_login_at`, `password_changed_at`, `mfa_enabled`, `mfa_secret_encrypted`, `deleted_at`, `created_at`, `updated_at` | `ix_users_email` (UQ), `ix_users_phone` (UQ), `ix_users_role`, `ck_users_email_or_phone`, `ck_users_failed_logins_nonneg` |
| `shopkeeper_profiles` | `ShopkeeperProfile` | `id` (PK), `user_id` (FK `users.id` CASCADE, UQ), `shop_name`, `shop_address`, `gstin`, `drug_license_no`, `drug_license_expiry`, `fssai_no`, `area`, `city`, `state`, `state_code`, `pincode`, `customer_tier`, `credit_limit` (`12,2`), `outstanding_balance` (`12,2`), `credit_override_allowed`, `is_serviceable`, `verification_status`, `verified_by` (FK `users.id`), `verified_at`, `rejection_reason`, `deleted_at`, `created_at`, `updated_at` | `ix_shopkeeper_profiles_area`, `ix_shopkeeper_profiles_gstin`, `ck_shopkeeper_credit_limit_nonneg` |
| `delivery_profiles` | `DeliveryProfile` | `id` (PK), `user_id` (FK `users.id` CASCADE, UQ), `vehicle_type`, `vehicle_number`, `driver_license_no`, `assigned_area`, `is_available`, `created_at`, `updated_at` | UQ(`user_id`) |
| `suppliers` | `Supplier` | `id` (PK), `code` (UQ), `business_name`, `legal_name`, `contact_name`, `email`, `phone`, `address`, `city`, `state`, `state_code`, `pincode`, `gstin`, `pan`, `drug_license_no`, `drug_license_expiry`, `payment_terms_days`, `verification_status` (`supplier_status`), `verified_by` (FK `users.id`), `verified_at`, `rejection_reason`, `is_active`, `deleted_at`, `created_at`, `updated_at` | `ix_suppliers_business_name`, `ix_suppliers_gstin`, `ix_suppliers_verification_status` |
| `supplier_users` | `SupplierUser` | `id` (PK), `supplier_id` (FK `suppliers.id` CASCADE), `user_id` (FK `users.id` SET NULL, UQ), `email`, `phone`, `password_hash`, `full_name`, `is_primary`, `is_active`, `failed_login_attempts`, `locked_until`, `last_login_at`, `password_changed_at`, `created_at`, `updated_at` | `ix_supplier_users_email` (UQ), `ix_supplier_users_phone` (UQ), `ix_supplier_users_supplier_id`, `ck_supplier_users_email_or_phone`, `ck_supplier_users_failed_logins` |
| `user_sessions` | `UserSession` | `id` (PK), `user_id` (FK `users.id` CASCADE), `supplier_user_id` (FK `supplier_users.id` CASCADE), `actor_type`, `access_jti`, `ip_address`, `user_agent`, `expires_at`, `revoked_at`, `revoked_reason`, `last_seen_at`, `created_at` | `ix_user_sessions_access_jti` (UQ), `ix_user_sessions_user_id`, `ix_user_sessions_supplier_user_id`, `ix_user_sessions_revoked_at`, `ck_user_sessions_actor_present` |
| `refresh_tokens` | `RefreshToken` | `id` (PK), `session_id` (FK `user_sessions.id` CASCADE), `user_id` (FK `users.id` CASCADE), `supplier_user_id` (FK `supplier_users.id` CASCADE), `token_hash` (UQ), `token_family_id`, `parent_token_id` (self-FK), `replaced_by_token_id` (self-FK), `expires_at`, `used_at`, `revoked_at`, `created_at` | `ix_refresh_tokens_session_id`, `ix_refresh_tokens_token_family_id`, `ix_refresh_tokens_revoked_at`, `ck_refresh_tokens_actor_present` |
| `password_reset_tokens` | `PasswordResetToken` | `id` (PK), `user_id` (FK `users.id` CASCADE), `supplier_user_id` (FK `supplier_users.id` CASCADE), `token_hash` (UQ), `expires_at`, `used_at`, `requested_ip`, `created_at` | `ix_password_reset_tokens_user_id`, `ix_password_reset_tokens_supplier_user_id`, `ck_password_reset_actor_present` |
| `audit_events` | `AuditEvent` | `id` (PK), `actor_type`, `actor_id`, `actor_role`, `action`, `entity_type`, `entity_id` (`VARCHAR(128)`), `reason`, `before_state` (`JSONB`), `after_state` (`JSONB`), `request_id`, `ip_address`, `user_agent`, `occurred_at` | `ix_audit_events_action`, `ix_audit_events_actor`, `ix_audit_events_entity`, `ix_audit_events_occurred_at` |
| `idempotency_keys` | `IdempotencyKey` | `id` (PK), `key`, `actor_type`, `actor_id`, `operation`, `request_hash`, `status`, `resource_type`, `resource_id`, `response_payload` (`JSONB`), `expires_at`, `created_at`, `updated_at` | `uq_idempotency_actor_op_key(actor_id, operation, key)` |
| `document_metadata` | `DocumentMetadata` | `id` (PK), `owner_type`, `owner_id`, `storage_bucket`, `object_key` (UQ), `original_filename`, `mime_type`, `byte_size`, `sha256_checksum`, `scan_status`, `uploaded_by_user_id` (FK `users.id`), `uploaded_by_supplier_user_id` (FK `supplier_users.id`), `deleted_at`, `created_at` | `ix_document_metadata_owner`, `ck_document_byte_size_nonneg` |
| `system_config` | `SystemConfig` | `id` (PK), `config_key` (UQ), `config_value` (`JSONB`), `description`, `is_sensitive`, `updated_by` (FK `users.id`), `created_at`, `updated_at` | UQ(`config_key`) |

*(Note: `12` tables in §4.1 including `system_config`.)*

### 4.2 Warehouse, Catalogue & Pricing (`8` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `warehouses` | `Warehouse` | `id` (PK), `code` (UQ), `name`, `legal_entity_name`, `gstin`, `drug_license_no`, `address`, `city`, `state`, `state_code`, `pincode`, `is_default`, `is_active`, `created_at`, `updated_at` | UQ(`code`) |
| `storage_locations` | `StorageLocation` | `id` (PK), `warehouse_id` (FK `warehouses.id` CASCADE), `code`, `zone_type`, `description`, `is_active`, `created_at` | `uq_warehouse_location_code`, `ix_storage_locations_warehouse_id` |
| `manufacturers` | `Manufacturer` | `id` (PK), `name` (UQ), `short_code`, `country`, `is_active`, `deleted_at`, `created_at`, `updated_at` | `ix_manufacturers_name` (UQ) |
| `categories` | `Category` | `id` (PK), `name` (UQ), `parent_id` (self-FK `categories.id`), `description`, `display_order`, `is_active`, `deleted_at`, `created_at`, `updated_at` | `ix_categories_name` (UQ) |
| `tax_configurations` | `TaxConfiguration` | `id` (PK), `name`, `hsn_code`, `cgst_rate`, `sgst_rate`, `igst_rate`, `cess_rate`, `effective_from`, `effective_to`, `is_active`, `created_by` (FK `users.id`), `created_at` | `ix_tax_configurations_hsn_code`, `ck_tax_{cgst,sgst,igst,cess}_range` |
| `products` | `Product` | `id` (PK), `sku_code` (UQ), `name`, `composition`, `manufacturer`, `manufacturer_id` (FK), `category`, `category_id` (FK), `tax_configuration_id` (FK), `dosage_form`, `pack_size`, `unit_of_measure`, `hsn_code`, `default_mrp`, `default_trade_rate`, `sgst_rate`, `cgst_rate`, `igst_rate`, `schedule_classification`, `is_cold_chain`, `is_returnable`, `min_order_qty`, `order_multiple`, `low_stock_threshold`, `display_priority`, `is_active`, `deleted_at`, `created_at`, `updated_at` | Indexes on `name`, `manufacturer`, `category`, `hsn_code`, `manufacturer_id`, `category_id`, `tax_configuration_id`; checks `min_order_qty > 0`, `order_multiple > 0`, non-neg rates |
| `price_lists` | `PriceList` | `id` (PK), `code` (UQ), `name`, `product_id` (FK), `shopkeeper_id` (FK `shopkeeper_profiles.id`), `customer_tier`, `min_qty`, `trade_rate`, `discount1_pct`, `discount2_pct`, `is_tax_inclusive`, `currency`, `effective_from`, `effective_to`, `is_active`, `approved_by` (FK `users.id`), `created_at`, `updated_at` | Indexes on `product_id`, `shopkeeper_id`, `customer_tier`; checks on `min_qty`, `trade_rate`, `discount1_pct`, `discount2_pct` |
| `schemes` | `Scheme` | `id` (PK), `code` (UQ), `name`, `product_id` (FK), `shopkeeper_id` (FK `shopkeeper_profiles.id`), `scheme_type`, `min_qty`, `free_qty`, `extra_discount_pct`, `is_stackable`, `valid_from`, `valid_to`, `is_active`, `approved_by` (FK `users.id`), `created_at`, `updated_at` | Indexes on `product_id`, `shopkeeper_id`; checks on `min_qty`, `free_qty`, `extra_discount_pct` |

### 4.3 Procurement & Inward Receiving (`6` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `supplier_offers` | `SupplierOffer` | `id` (PK), `supplier_id` (FK), `product_id` (FK), `supplier_sku_code`, `pack_size`, `quoted_rate`, `mrp`, `discount_pct`, `currency`, `min_order_qty`, `declared_available_qty`, `lead_time_days`, `valid_from`, `valid_until`, `source_document_id` (FK `document_metadata.id`), `review_status`, `reviewed_by` (FK), `reviewed_at`, `review_notes`, `created_at`, `updated_at` | Indexes on `supplier_id`, `product_id`, `review_status`; checks on `quoted_rate`, `min_order_qty`, `discount_pct` |
| `purchase_orders` | `PurchaseOrder` | `id` (PK), `po_number` (UQ), `supplier_id` (FK), `warehouse_id` (FK), `status`, `currency`, `subtotal`, `discount_amount`, `tax_amount`, `total_amount`, `expected_delivery_date`, `notes`, `created_by` (FK), `approved_by` (FK), `approved_at`, `sent_at`, `acknowledged_at`, `created_at`, `updated_at` | Indexes on `supplier_id`, `warehouse_id`, `status`; non-neg amount checks |
| `purchase_order_items` | `PurchaseOrderItem` | `id` (PK), `purchase_order_id` (FK CASCADE), `product_id` (FK), `supplier_offer_id` (FK), `ordered_qty`, `free_qty`, `received_qty`, `unit_cost`, `discount_pct`, `tax_rate_pct`, `line_total`, `supplier_confirmed_qty`, `expected_ship_date` | Indexes on `purchase_order_id`, `product_id`; qty/cost checks |
| `purchase_invoices` | `PurchaseInvoice` | `id` (PK), `purchase_order_id` (FK), `supplier_id` (FK), `supplier_invoice_number`, `invoice_date`, `currency`, `subtotal`, `discount_amount`, `tax_amount`, `grand_total`, `document_id` (FK), `recorded_by` (FK), `created_at` | `uq_supplier_purchase_invoice(supplier_id, supplier_invoice_number)`, non-neg total check |
| `goods_receipts` | `GoodsReceipt` | `id` (PK), `grn_number` (UQ), `purchase_order_id` (FK), `purchase_invoice_id` (FK), `supplier_id` (FK), `warehouse_id` (FK), `status`, `notes`, `received_at`, `inspected_by` (FK), `posted_by` (FK), `posted_at`, `created_at` | Indexes on `purchase_order_id`, `purchase_invoice_id`, `supplier_id`, `warehouse_id`, `status` |
| `goods_receipt_lines` | `GoodsReceiptLine` | `id` (PK), `goods_receipt_id` (FK CASCADE), `purchase_order_item_id` (FK), `product_id` (FK), `storage_location_id` (FK), `batch_number`, `expiry_date`, `received_qty`, `accepted_qty`, `rejected_qty`, `free_qty`, `purchase_rate`, `mrp`, `inspection_status`, `rejection_reason`, `created_at` | `ck_grn_lines_qty_sum(accepted_qty + rejected_qty <= received_qty)`, qty/price checks |

### 4.4 Inventory & Stock Movements (`2` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `stock_batches` | `StockBatch` | `id` (PK), `product_id` (FK), `warehouse_id` (FK), `storage_location_id` (FK), `goods_receipt_line_id` (FK), `batch_number`, `expiry_date`, `purchase_rate`, `mrp`, `quantity_received`, `quantity_available`, `quantity_reserved`, `quantity_sold`, `quantity_damaged`, `free_quantity_received`, `is_quarantined`, `is_recalled`, `is_damaged`, `quality_status`, `supplier_invoice_no`, `received_at`, `updated_at` | `uq_warehouse_product_batch_receipt`, `ix_stock_batch_fefo(product_id, expiry_date, quantity_available)`, `ix_stock_batch_wh_product_lot`, non-neg qty & rate checks |
| `stock_movements` | `StockMovement` | `id` (PK), `stock_batch_id` (FK), `warehouse_id` (FK), `movement_type`, `quantity_delta`, `before_qty`, `after_qty`, `reference_type`, `reference_id`, `reason`, `created_by` (FK), `created_at` | `ix_stock_movements_stock_batch_id`, `ix_stock_movements_warehouse_id`, `ix_stock_movements_ref`, `ix_stock_movements_created_at` |

### 4.5 Orders, Allocations & Status History (`4` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `orders` | `Order` | `id` (PK), `order_number` (UQ), `shopkeeper_id` (FK `users.id`), `shopkeeper_profile_id` (FK `shopkeeper_profiles.id`), `warehouse_id` (FK), `confirmed_by` (FK `users.id`), `status`, `remarks`, `currency`, `total_amount`, `discount_amount`, `gst_amount`, `net_amount`, `idempotency_key` (UQ), `expected_processing_window`, `cancellation_reason`, `placed_at`, `confirmed_at`, `packed_at`, `dispatched_at`, `delivered_at`, `cancelled_at` | `ix_orders_shopkeeper_status`, `ix_orders_status_placed`, non-neg total checks |
| `order_items` | `OrderItem` | `id` (PK), `order_id` (FK CASCADE), `product_id` (FK), `quantity`, `free_quantity`, `picked_quantity`, `unit_rate`, `discount_pct`, `discount2_pct`, `tax_rate_cgst`, `tax_rate_sgst`, `tax_rate_igst`, `taxable_value`, `cgst_amount`, `sgst_amount`, `igst_amount`, `line_total`, `short_pick_reason` | `ix_order_items_order_id`, qty/rate/discount checks |
| `order_allocations` | `OrderAllocation` | `id` (PK), `order_item_id` (FK CASCADE), `stock_batch_id` (FK), `quantity`, `status`, `allocated_at`, `released_at`, `released_by` (FK) | `ix_order_allocations_order_item_id`, `ix_order_allocations_stock_batch_id`, `ck_order_allocations_qty_positive` |
| `order_status_history` | `OrderStatusHistory` | `id` (PK), `order_id` (FK CASCADE), `from_status`, `to_status`, `changed_by` (FK), `reason`, `metadata_json` (`JSONB`), `changed_at` | `ix_order_status_history_order_id`, `ix_order_status_history_order_time` |

### 4.6 Dispatch Challans, Deliveries & POD (`6` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `delivery_challans` | `DeliveryChallan` | `id` (PK), `order_id` (FK), `warehouse_id` (FK), `challan_number` (UQ), `challan_date`, `transporter_name`, `vehicle_number`, `total_cartons`, `eway_bill_number`, `status`, `created_by` (FK), `created_at` | `ck_challan_cartons_pos`, indexes on `order_id`, `warehouse_id`, `status` |
| `challan_items` | `ChallanItem` | `id` (PK), `challan_id` (FK CASCADE), `order_item_id` (FK), `product_id` (FK), `stock_batch_id` (FK), `quantity`, `free_quantity` | `ix_challan_items_challan_id`, qty checks |
| `challan_returns` | `ChallanReturn` | `id` (PK), `challan_id` (FK), `return_number` (UQ), `return_date`, `reason`, `disposition_status` (default `QUARANTINED`), `processed_by` (FK), `approved_by` (FK), `created_at` | `ix_challan_returns_challan_id` |
| `challan_return_items` | `ChallanReturnItem` | `id` (PK), `challan_return_id` (FK CASCADE), `challan_item_id` (FK), `product_id` (FK), `stock_batch_id` (FK), `quantity` | `ix_challan_return_items_challan_return_id`, `ck_challan_return_items_qty_pos` |
| `delivery_assignments` | `DeliveryAssignment` | `id` (PK), `order_id` (FK), `challan_id` (FK), `delivery_boy_id` (FK `users.id`), `assigned_by` (FK `users.id`), `run_sequence`, `status`, `delivery_notes`, `failure_reason`, `disposition_action`, `assigned_at`, `picked_up_at`, `in_transit_at`, `delivered_at`, `failed_at` | `ix_delivery_assignments_courier_status(delivery_boy_id, status)`, indexes on `order_id`, `challan_id` |
| `pod_records` | `ProofOfDelivery` | `id` (PK), `delivery_assignment_id` (FK), `order_id` (FK), `evidence_type`, `document_id` (FK `document_metadata.id`), `recipient_name`, `recipient_phone`, `otp_verified`, `latitude`, `longitude`, `is_validated`, `validated_by` (FK), `validated_at`, `captured_by` (FK), `captured_at`, `created_at` | `ix_pod_records_delivery_assignment_id`, `ix_pod_records_order_id` |

### 4.7 Invoicing, Returns, Credit Notes, Payments & Ledgers (`10` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `invoices` | `Invoice` | `id` (PK), `order_id` (FK), `shopkeeper_id` (FK), `shopkeeper_profile_id` (FK), `warehouse_id` (FK), `invoice_number` (UQ), `invoice_date`, `status`, `currency`, `seller_snapshot` (`JSONB`), `buyer_snapshot` (`JSONB`), `subtotal`, `total_discount`, `taxable_value`, `total_sgst`, `total_cgst`, `total_igst`, `round_off_amount`, `grand_total`, `irn`, `eway_bill_number`, `pdf_document_id` (FK), `idempotency_key` (UQ), `posted_by` (FK), `posted_at`, `created_at` | Indexes on `order_id`, `shopkeeper_id`, `shopkeeper_profile_id`, `warehouse_id`, `invoice_date`, `status`; non-neg checks |
| `invoice_lines` | `InvoiceLine` | `id` (PK), `invoice_id` (FK CASCADE), `order_item_id` (FK), `product_id` (FK), `stock_batch_id` (FK), `product_name_snapshot`, `pack_size_snapshot`, `hsn_code_snapshot`, `batch_number_snapshot`, `expiry_date_snapshot`, `quantity`, `free_quantity`, `mrp`, `unit_rate`, `discount1_pct`, `discount2_pct`, `taxable_value`, `cgst_rate`, `cgst_amount`, `sgst_rate`, `sgst_amount`, `igst_rate`, `igst_amount`, `line_total` | `ix_invoice_lines_invoice_id`, `ck_invoice_lines_qty_pos`, `ck_invoice_lines_total_nonneg` |
| `invoice_returns` | `InvoiceReturn` | `id` (PK), `invoice_id` (FK), `return_number` (UQ), `return_date`, `reason`, `restock_status` (default `QUARANTINED`), `refund_subtotal`, `refund_sgst`, `refund_cgst`, `refund_igst`, `grand_refund`, `created_by` (FK), `disposition_approved_by` (FK), `disposition_approved_at`, `created_at` | `ix_invoice_returns_invoice_id`, `ck_invoice_returns_refund_nonneg` |
| `invoice_return_items` | `InvoiceReturnItem` | `id` (PK), `invoice_return_id` (FK CASCADE), `invoice_line_id` (FK), `product_id` (FK), `stock_batch_id` (FK), `quantity`, `unit_rate_snapshot`, `taxable_refund`, `sgst_refund`, `cgst_refund`, `igst_refund`, `refund_amount` | `ix_invoice_return_items_invoice_return_id`, qty & refund checks |
| `credit_notes` | `CreditNote` | `id` (PK), `credit_note_number` (UQ), `invoice_id` (FK), `invoice_return_id` (FK, UQ), `shopkeeper_id` (FK), `shopkeeper_profile_id` (FK), `issue_date`, `currency`, `subtotal`, `sgst_amount`, `cgst_amount`, `igst_amount`, `round_off_amount`, `grand_total`, `reason`, `pdf_document_id` (FK), `idempotency_key` (UQ), `posted_by` (FK), `posted_at`, `created_at` | `ck_credit_notes_total_nonneg`, indexes on `invoice_id`, `shopkeeper_id`, `shopkeeper_profile_id` |
| `advance_payments` | `AdvancePayment` | `id` (PK), `receipt_number` (UQ), `shopkeeper_id` (FK), `shopkeeper_profile_id` (FK), `currency`, `amount`, `unapplied_amount`, `payment_method`, `reference_no`, `notes`, `evidence_document_id` (FK), `idempotency_key` (UQ), `recorded_by` (FK), `paid_at`, `created_at` | Checks `amount > 0`, `unapplied_amount >= 0`; indexes on `shopkeeper_id`, `shopkeeper_profile_id` |
| `payments` | `Payment` | `id` (PK), `payment_number` (UQ), `shopkeeper_id` (FK), `shopkeeper_profile_id` (FK), `currency`, `amount`, `payment_method`, `status`, `reference_no`, `notes`, `evidence_document_id` (FK), `idempotency_key` (UQ), `recorded_by` (FK), `paid_at`, `created_at` | Check `amount > 0`; indexes on `shopkeeper_id`, `shopkeeper_profile_id` |
| `payment_allocations` | `PaymentAllocation` | `id` (PK), `payment_id` (FK), `advance_payment_id` (FK), `invoice_id` (FK), `allocated_amount`, `allocated_by` (FK), `allocated_at` | `ck_payment_alloc_source`, `ck_payment_alloc_positive`, indexes on `payment_id`, `advance_payment_id`, `invoice_id` |
| `customer_ledger_entries` | `CustomerLedgerEntry` | `id` (PK), `shopkeeper_id` (FK), `shopkeeper_profile_id` (FK), `entry_type` (`DEBIT`/`CREDIT`), `amount`, `currency`, `running_balance`, `source_type`, `source_id`, `reversal_of_entry_id` (self-FK), `description`, `idempotency_key` (UQ), `posted_by` (FK), `posted_at` | `uq_customer_ledger_source`, `ix_customer_ledger_shopkeeper_time`, `ck_customer_ledger_amount_pos` |
| `supplier_ledger_entries` | `SupplierLedgerEntry` | `id` (PK), `supplier_id` (FK), `entry_type` (`DEBIT`/`CREDIT`), `amount`, `currency`, `running_balance`, `source_type`, `source_id`, `reversal_of_entry_id` (self-FK), `description`, `idempotency_key` (UQ), `posted_by` (FK), `posted_at` | `uq_supplier_ledger_source`, `ix_supplier_ledger_supplier_time`, `ck_supplier_ledger_amount_pos` |

### 4.8 Ratings & Notifications (`3` Tables)

| Table | ORM Class | Key Columns & FKs | Constraints & Indexes |
|---|---|---|---|
| `product_ratings` | `ProductRating` | `id` (PK), `product_id` (FK), `shopkeeper_id` (FK), `order_item_id` (FK, UQ), `rating`, `review_text`, `is_visible`, `moderated_by` (FK), `moderated_at`, `created_at`, `updated_at` | `ck_product_ratings_stars_range(1..5)`, UQ(`order_item_id`) |
| `notifications` | `Notification` | `id` (PK), `recipient_user_id` (FK CASCADE), `recipient_supplier_user_id` (FK CASCADE), `category`, `title`, `body`, `channel`, `reference_type`, `reference_id`, `is_read`, `read_at`, `created_at` | `ck_notifications_recipient_present`, indexes on both recipient FKs |
| `notification_outbox` | `NotificationOutbox` | `id` (PK), `event_type`, `aggregate_type`, `aggregate_id`, `recipient_user_id` (FK), `recipient_supplier_user_id` (FK), `channel`, `payload` (`JSONB`), `status`, `idempotency_key` (UQ), `retry_count`, `next_retry_at`, `last_error`, `sent_at`, `created_at`, `updated_at` | `ix_notification_outbox_status_retry`, `ck_outbox_retry_nonneg` |

---

## 5. Migration Verification Commands & Operational Notes

- **Migrations:**
  - `0001_initial` (`0001_initial_schema.py`): Explicit `op.create_table` / `op.create_index` / `postgresql.ENUM` DDL for the 9 initial tables (`users`, `products`, `shopkeeper_profiles`, `delivery_profiles`, `stock_batches`, `orders`, `order_items`, `stock_movements`, `order_allocations`).
  - `0002_complete_v1_schema` (`0002_complete_v1_schema.py`): Explicit DDL creating the `20` new PostgreSQL enums, creating `42` new tables in dependency order, and extending the existing tables with missing FKs, constraints, snapshots, and indexes (`51` application tables + `alembic_version` = `52` total tables).
- **Offline DDL Verification (`backend/`):**
  - `python -B -m alembic heads` -> `0002_complete_v1_schema (head)`
  - `python -B -m alembic upgrade head --sql` -> exits `0`
  - `python -B -m alembic downgrade 0002_complete_v1_schema:base --sql` -> exits `0`
- **Live PostgreSQL Execution (Required when DB is running):**
  - `alembic upgrade head`
  - `alembic downgrade 0001_initial` -> `alembic upgrade head` (round-trip check in staging/CI)
