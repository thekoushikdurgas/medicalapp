# Data dictionary v1 (Phase 2)

118 tables in 14 modules, generated from `scripts/phase2/spec_*.py` (single source for this file, the migrations, the ERDs and the GraphQL record types). Machine-readable: `data-dictionary.csv`, `table-register-v1.csv`.

## Conventions

- **Keys:** UUID primary keys (`gen_random_uuid()`), except link tables and shared-key tables where the primary key is the stated column list.
- **Money:** `numeric(14,2)`; GST rate `numeric(5,2)`; percentages `numeric(7,4)`; quantities are whole units (`integer`, ADR-0115). Currency is a `char(3)` column constrained to `INR` on every monetary document (V1 is India only).
- **Time:** `timestamptz` (UTC at rest); business dates are `date`. `created_at` on every table; `updated_at` and `version` on mutable tables (maintained by trigger `pf_touch_row`).
- **Append-only tables:** UPDATE, DELETE and TRUNCATE raise an error (trigger `pf_forbid_change`). Corrections are new rows.
- **Enumerations:** `text` with a `CHECK ... IN (...)` constraint (so adding a value is a small migration, not a type change).
- **Scope columns:** `warehouse_id`, `shop_id`, `branch_id`. The scope column of each table is listed in its heading line; the policy layer must filter on it.
- **Flags:** *PII* = personal data (masked in logs and audit values); *hidden* = never exposed through the API.
- **Status:** every table is `IMPLEMENTED_NOT_VERIFIED` until the migration dry-run evidence marks it verified (see `table-register-v1.csv`). Business behaviour is not verified by Phase 2.

## Modules

| Module | Tables |
|---|---|
| [organisation](#module-organisation) | tax_rates, organizations, branches, gst_registrations, warehouses, warehouse_zones, warehouse_bins, warehouse_policies, service_area_pincodes |
| [identity](#module-identity) | roles, permissions, role_permissions, permission_groups, permission_group_permissions, users, user_permission_groups, user_scope_assignments, user_sessions, otp_challenges, user_preferences |
| [platform](#module-platform) | files, idempotency_keys, outbox_events, number_series, system_settings, import_jobs |
| [onboarding](#module-onboarding) | shops, shop_members, shop_licences, shop_addresses, kyc_cases, kyc_case_documents, kyc_case_events, shop_profile_change_requests, rider_profiles, rider_documents |
| [credit](#module-credit) | credit_applications, credit_terms, credit_holds, credit_accounts |
| [catalogue](#module-catalogue) | suppliers, manufacturers, brands, categories, products, product_prices, trade_schemes, favourite_products |
| [inventory](#module-inventory) | stock_batches, stock_balances, stock_movements, stock_adjustments, quarantine_holds, stock_transfers, stock_transfer_items, stock_audits, stock_audit_lines, reorder_floors |
| [procurement](#module-procurement) | purchase_orders, purchase_order_items, goods_receipts, goods_receipt_items, receipt_discrepancies |
| [orders](#module-orders) | carts, cart_items, quotes, quote_lines, orders, order_items, order_status_history, order_exceptions, stock_reservations, pick_lists, pick_list_lines, packages, package_items |
| [finance](#module-finance) | challans, challan_lines, invoices, invoice_lines, invoice_balances, payments, payment_allocations, ledger_entries, utr_reconciliation_batches, utr_reconciliation_lines |
| [delivery](#module-delivery) | delivery_trips, trip_offers, delivery_stops, delivery_stop_items, delivery_milestones, delivery_verifications, proof_of_delivery, delivery_collections, cash_handovers, cash_handover_collections, rider_earnings |
| [returns](#module-returns) | challan_returns, challan_return_items, sales_returns, sales_return_items, credit_notes, credit_note_lines |
| [comms](#module-comms) | notifications, notification_preferences, notification_deliveries, push_devices, support_tickets, support_ticket_messages, partner_enquiries, announcements, announcement_audiences, legal_documents, tracking_tokens |
| [governance](#module-governance) | audit_logs, security_events, export_jobs, job_runs |

## Module organisation

### `tax_rates`

Effective-dated GST rate slabs (FR-FIN-10). A product points at a slab; history is kept by effective dates.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-FIN-10. *Source names collapsed here:* gst_tax_slabs, tax_slabs.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | unique |
| name | text | no |  |  |  |
| rate | numeric(5,2) | no |  |  | rate >=0; Total GST percent, e.g. 12.00 |
| effective_from | date | no |  |  |  |
| effective_to | date | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check dates: `effective_to IS NULL OR effective_to > effective_from`; check rate_max: `rate <= 100`.

### `organizations`

The single company profile (OQ-11 default: one organisation). Public fields feed the marketing pages.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-GOV-05, FR-PUB-01. *Source names collapsed here:* organization_profile.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| legal_name | text | no |  |  |  |
| trade_name | text | yes |  |  |  |
| pan | text | yes |  |  | PII |
| drug_licence_no | text | yes |  |  |  |
| email | text | yes |  |  |  |
| phone | text | yes |  |  |  |
| website | text | yes |  |  |  |
| address_line1 | text | yes |  |  |  |
| address_line2 | text | yes |  |  |  |
| city | text | yes |  |  |  |
| state_code | text | yes |  |  |  |
| pincode | text | yes |  |  |  |
| logo_storage_key | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `branches`

Operating branches of the organisation. Governance scope level above warehouses (DEC-004: no districts).

*Kind:* mutable. *Scope:* branch. *Requirements:* FR-GOV-05, FR-INV-01. *Source names collapsed here:* organization_branches.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| organization_id | uuid | no |  | FK organizations.id |  |
| code | text | no |  |  | unique |
| name | text | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE |
| phone | text | yes |  |  |  |
| address_line1 | text | yes |  |  |  |
| city | text | yes |  |  |  |
| state_code | text | yes |  |  |  |
| pincode | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `gst_registrations`

Seller GST registrations (one per state of operation). Warehouses issue invoices under one of them.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-FIN-01, FR-FIN-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| gstin | text | no |  |  | unique |
| state_code | text | no |  |  | 2-digit GST state code |
| legal_name | text | no |  |  |  |
| address | jsonb | yes |  |  |  |
| is_active | boolean | no | true |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check gstin_fmt: `gstin ~ '^[0-9]{2}[A-Z0-9]{13}$'`; check state_fmt: `state_code ~ '^[0-9]{2}$'`.

### `warehouses`

Stock-holding locations. Authoritative scope unit for WAREHOUSE users and stock (DEC-004).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| branch_id | uuid | no |  | FK branches.id |  |
| gst_registration_id | uuid | no |  | FK gst_registrations.id |  |
| code | text | no |  |  | unique |
| name | text | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE, CLOSED |
| state_code | text | no |  |  | place of supply origin |
| pincode | text | yes |  |  |  |
| address_line1 | text | yes |  |  |  |
| city | text | yes |  |  |  |
| phone | text | yes |  |  |  |
| timezone | text | no | 'Asia/Kolkata' |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `warehouse_zones`

Named areas inside a warehouse (ambient, cold, quarantine, dispatch, returns).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| code | text | no |  |  |  |
| name | text | no |  |  |  |
| zone_type | text | no |  |  | one of AMBIENT, COLD, CONTROLLED, QUARANTINE, DISPATCH, RETURNS |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (warehouse_id, code).

### `warehouse_bins`

Pick locations. V1 keeps bins as master data only; stock balances are per warehouse and batch (assumption A2).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| zone_id | uuid | no |  | FK warehouse_zones.id |  |
| code | text | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (warehouse_id, code).

### `warehouse_policies`

Per-warehouse operating rules read by services (reservation timeout, near-expiry window, dispatch shelf life).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-01, FR-INV-04, FR-INV-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id | unique |
| reservation_timeout_minutes | integer | no | 30 |  | reservation_timeout_minutes >0; PROPOSED default; FR-INV-04 names a timeout without a value |
| near_expiry_days | integer | no | 90 |  | near_expiry_days >=0; FR-INV-06 default 90 |
| min_receipt_shelf_life_days | integer | no | 90 |  | min_receipt_shelf_life_days >=0; FR-PRC-03 default 90; ADMIN override with reason |
| allow_partial_fulfilment | boolean | no | true |  | PROPOSED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `service_area_pincodes`

Pincodes served by a warehouse; a pincode has one serving warehouse in V1 (assumption A3).

*Kind:* link. *Scope:* warehouse. *Requirements:* FR-INV-01, FR-ONB-02. *Source names collapsed here:* service_areas.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| pincode | text | no |  | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check pin_fmt: `pincode ~ '^[0-9]{6}$'`.

## Module identity

### `roles`

The five fixed roles (DEC-003). Sub-roles are permission_groups.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-IAM-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | one of SUPER_ADMIN, ADMIN, WAREHOUSE, DELIVERY, SHOPKEEPER; unique |
| name | text | no |  |  |  |
| description | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `permissions`

Permission catalogue generated from the Phase 1 capability matrix (read and write per capability).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-IAM-06, FR-IAM-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | unique |
| capability_id | text | no |  |  | CAP-nn from role-permission-matrix.csv |
| access | text | no |  |  | one of READ, WRITE |
| description | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `role_permissions`

Permissions granted to a role with the scope rule the policy layer must apply.

*Kind:* link. *Scope:* global. *Requirements:* FR-IAM-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| role_id | uuid | no |  | PK FK roles.id |  |
| permission_id | uuid | no |  | PK FK permissions.id |  |
| scope_rule | text | no |  |  | one of ALL, ASSIGNED_SCOPE, OWN_SHOP, SELF, ASSIGNED_ONLY, PUBLIC_SUBSET |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (permission_id).

### `permission_groups`

Sub-roles: named bundles of permissions that narrow or extend inside one role (OQ-13 pending names).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-IAM-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| role_id | uuid | no |  | FK roles.id |  |
| code | text | no |  |  |  |
| name | text | no |  |  |  |
| description | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (role_id, code).

### `permission_group_permissions`

Permissions inside a permission group.

*Kind:* link. *Scope:* global. *Requirements:* FR-IAM-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| group_id | uuid | no |  | PK FK permission_groups.id |  |
| permission_id | uuid | no |  | PK FK permissions.id |  |
| scope_rule | text | no |  |  | one of ALL, ASSIGNED_SCOPE, OWN_SHOP, SELF, ASSIGNED_ONLY, PUBLIC_SUBSET |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (permission_id).

### `users`

People who sign in: staff, chemist users and riders. Exactly one role each.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-IAM-01, FR-IAM-05, FR-IAM-08. *Source names collapsed here:* shopkeeper_profiles(identity part), warehouse_users.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| role_id | uuid | no |  | FK roles.id |  |
| email | text | yes |  |  | PII |
| phone | text | yes |  |  | PII |
| password_hash | text | yes |  |  | hidden; Argon2id |
| display_name | text | no |  |  | PII |
| status | text | no | 'INVITED' |  | one of INVITED, ACTIVE, SUSPENDED, DEACTIVATED |
| failed_login_count | integer | no | 0 |  | failed_login_count >=0 |
| locked_until | timestamptz | yes |  |  |  |
| last_login_at | timestamptz | yes |  |  |  |
| locale | text | no | 'en' |  | one of en, bn |
| must_change_password | boolean | no | false |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (lower(email) where email IS NOT NULL); unique (phone where phone IS NOT NULL); check contact: `email IS NOT NULL OR phone IS NOT NULL`; index (role_id, status).

### `user_permission_groups`

Permission groups assigned to a user (must belong to the user's role; enforced by service).

*Kind:* link. *Scope:* global. *Requirements:* FR-IAM-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| user_id | uuid | no |  | PK FK users.id |  |
| group_id | uuid | no |  | PK FK permission_groups.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (group_id).

### `user_scope_assignments`

Warehouse and branch scope per staff user (FR-IAM-07). Backend filters every query by these rows.

*Kind:* mutable. *Scope:* user. *Requirements:* FR-IAM-07, FR-INV-11. *Source names collapsed here:* warehouse_staff, warehouse_staff_assignments.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id |  |
| scope_type | text | no |  |  | one of BRANCH, WAREHOUSE |
| branch_id | uuid | yes |  | FK branches.id |  |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| is_active | boolean | no | true |  |  |
| assigned_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (user_id, scope_type, coalesce(branch_id, warehouse_id) where is_active); check one_target: `(scope_type='BRANCH' AND branch_id IS NOT NULL AND warehouse_id IS NULL) OR (scope_type='WAREHOUSE' AND warehouse_id IS NOT NULL AND branch_id IS NULL)`.

### `user_sessions`

One row per refresh token. A rotated token that is presented again revokes the whole family (ADR-0112).

*Kind:* mutable. *Scope:* user. *Requirements:* FR-IAM-01, FR-IAM-04. *Source names collapsed here:* refresh_sessions.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id |  |
| family_id | uuid | no |  |  |  |
| refresh_token_hash | text | no |  |  | unique; hidden |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, ROTATED, REVOKED, EXPIRED |
| device_label | text | yes |  |  |  |
| ip_address | inet | yes |  |  | PII |
| user_agent | text | yes |  |  |  |
| issued_at | timestamptz | no | now() |  |  |
| expires_at | timestamptz | no |  |  |  |
| rotated_from_id | uuid | yes |  | FK user_sessions.id |  |
| revoked_at | timestamptz | yes |  |  |  |
| revoked_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check expiry: `expires_at > issued_at`; index (user_id, status).

### `otp_challenges`

Single-use one-time passcodes, stored hashed and rate limited (FR-IAM-02, FR-IAM-03).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-IAM-02, FR-IAM-03. *Source names collapsed here:* otp_tokens, otp_verifications.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | yes |  | FK users.id |  |
| purpose | text | no |  |  | one of LOGIN, REGISTER, PASSWORD_RESET, DELIVERY_VERIFICATION |
| destination_hash | text | no |  |  | hidden |
| code_hash | text | no |  |  | hidden |
| attempts | integer | no | 0 |  | attempts >=0 |
| max_attempts | integer | no | 5 |  | max_attempts >0 |
| expires_at | timestamptz | no |  |  |  |
| consumed_at | timestamptz | yes |  |  |  |
| ip_address | inet | yes |  |  | PII |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (destination_hash, purpose, created_at).

### `user_preferences`

Per-user display and notification preferences.

*Kind:* mutable. *Scope:* user. *Requirements:* FR-IAM-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| user_id | uuid | no |  | PK FK users.id |  |
| theme | text | no | 'system' |  | one of light, dark, system |
| settings | jsonb | no | '{}'::jsonb |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

## Module platform

### `files`

Metadata for private object storage (ADR-0111). Bytes never live in PostgreSQL; access is by signed URL after a policy check.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ONB-02, FR-DLV-06, FR-PRC-04. *Source names collapsed here:* document_files.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| storage_key | text | no |  |  | unique; hidden |
| display_name | text | yes |  |  |  |
| content_type | text | no |  |  |  |
| size_bytes | bigint | no |  |  | size_bytes >0 |
| sha256 | char(64) | no |  |  |  |
| purpose | text | no |  |  | one of KYC_DOCUMENT, RIDER_DOCUMENT, POD_PHOTO, POD_SIGNATURE, SUPPLIER_INVOICE, IMPORT, EXPORT, ATTACHMENT |
| scan_status | text | no | 'PENDING_SCAN' |  | one of PENDING_SCAN, CLEAN, QUARANTINED, REJECTED |
| uploaded_by | uuid | yes |  | FK users.id |  |
| owner_shop_id | uuid | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (purpose, scan_status); index (sha256).

### `idempotency_keys`

Replay protection for retried mutations (ADR-0106, NFR-DAT-05). Response is stored for at least 24 hours.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-05, FR-FIN-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| actor_user_id | uuid | no |  | FK users.id |  |
| operation | text | no |  |  |  |
| idempotency_key | text | no |  |  |  |
| request_hash | text | no |  |  |  |
| status | text | no | 'IN_PROGRESS' |  | one of IN_PROGRESS, COMPLETED, FAILED |
| response | jsonb | yes |  |  |  |
| expires_at | timestamptz | no |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (actor_user_id, operation, idempotency_key); check key_len: `char_length(idempotency_key) BETWEEN 8 AND 128`; index (expires_at).

### `outbox_events`

Transactional outbox (ADR-0113): events are committed with the business change and published by a worker.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-COM-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| aggregate_type | text | no |  |  |  |
| aggregate_id | uuid | no |  |  |  |
| event_type | text | no |  |  |  |
| event_version | integer | no | 1 |  | event_version >0 |
| payload | jsonb | no |  |  |  |
| correlation_id | uuid | yes |  |  |  |
| status | text | no | 'PENDING' |  | one of PENDING, PUBLISHED, FAILED, DEAD |
| attempts | integer | no | 0 |  | attempts >=0 |
| next_attempt_at | timestamptz | no | now() |  |  |
| published_at | timestamptz | yes |  |  |  |
| last_error | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (status, next_attempt_at); index (aggregate_type, aggregate_id).

### `number_series`

Gapless document numbering per type, warehouse (optional) and financial year (OQ-15 default). Locked in the issuing transaction.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-FIN-01, FR-FIN-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| document_type | text | no |  |  | one of ORDER, INVOICE, CREDIT_NOTE, CHALLAN, PURCHASE_ORDER, GRN, PAYMENT, RETURN, TRANSFER, ADJUSTMENT, AUDIT, TICKET, TRIP, SHOP |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| financial_year | text | no |  |  |  |
| prefix | text | no |  |  |  |
| last_value | bigint | no | 0 |  | last_value >=0 |
| padding | integer | no | 6 |  | padding >0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check fy: `financial_year ~ '^[0-9]{4}-[0-9]{2}$'`.

### `system_settings`

Typed configuration read by services: thresholds (OQ-06), client config flags, SLA values. Changes are audited.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-GOV-04, FR-COM-05, FR-FIN-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| key | text | no |  |  | unique |
| value | jsonb | no |  |  |  |
| value_type | text | no |  |  | one of STRING, INT, DECIMAL, BOOL, JSON |
| description | text | yes |  |  |  |
| is_public | boolean | no | false |  | exposed to unauthenticated client config |
| updated_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `import_jobs`

Bulk import runs (supplier purchases, products, opening stock) with row-level errors (FR-PRC-04).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-04, FR-GOV-07.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| import_type | text | no |  |  | one of SUPPLIER_PURCHASE, PRODUCT, OPENING_STOCK |
| file_id | uuid | no |  | FK files.id |  |
| status | text | no | 'QUEUED' |  | one of QUEUED, RUNNING, COMPLETED, FAILED, EXPIRED |
| total_rows | integer | no | 0 |  | total_rows >=0 |
| success_rows | integer | no | 0 |  | success_rows >=0 |
| error_rows | integer | no | 0 |  | error_rows >=0 |
| errors | jsonb | yes |  |  |  |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| requested_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

## Module onboarding

### `shops`

A chemist business (the tenant of the SHOPKEEPER role). KYC status gates trade access; credit is separate (DEC-012).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-01, FR-ONB-02, FR-ONB-05. *Source names collapsed here:* retailers, retailer_profiles, shopkeeper_profiles.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | unique |
| legal_name | text | no |  |  | PII |
| trade_name | text | yes |  |  |  |
| owner_user_id | uuid | no |  | FK users.id |  |
| kyc_status | text | no | 'DRAFT' |  | one of DRAFT, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, ON_HOLD |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, SUSPENDED, CLOSED |
| gstin | text | yes |  |  | PII |
| pan | text | yes |  |  | PII |
| phone | text | yes |  |  | PII |
| email | text | yes |  |  | PII |
| home_warehouse_id | uuid | yes |  | FK warehouses.id |  |
| trade_hold | boolean | no | false |  | licence/KYC hold set by policy job |
| trade_hold_reason | text | yes |  |  |  |
| verified_at | timestamptz | yes |  |  |  |
| verified_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (kyc_status); index (home_warehouse_id).

### `shop_members`

Users who act for a shop. Exactly one OWNER per shop; staff are managed by the owner (FR-IAM-09).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-IAM-09.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| shop_id | uuid | no |  | PK FK shops.id |  |
| user_id | uuid | no |  | PK FK users.id |  |
| member_role | text | no |  |  | one of OWNER, STAFF |
| status | text | no | 'ACTIVE' |  | one of INVITED, ACTIVE, REMOVED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id where member_role='OWNER' AND status='ACTIVE'); index (user_id).

### `shop_licences`

Licences and registrations with expiry (drives the licence-expiry hold, OQ-05).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-02, FR-ONB-05.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| licence_type | text | no |  |  | one of DRUG_LICENCE_RETAIL, GST_CERTIFICATE, PAN, OWNER_ID_PROOF, SHOP_PHOTO, OTHER |
| licence_no | text | no |  |  | PII |
| issued_on | date | yes |  |  |  |
| valid_until | date | yes |  |  |  |
| file_id | uuid | yes |  | FK files.id |  |
| is_primary | boolean | no | false |  |  |
| verification_status | text | no | 'PENDING' |  | one of PENDING, ACCEPTED, REJECTED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, licence_type, licence_no); index (valid_until).

### `shop_addresses`

Billing and delivery addresses. A new delivery address needs first-use confirmation (OQ-05 default).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-02, FR-ONB-07. *Source names collapsed here:* shopkeeper_addresses.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| address_type | text | no |  |  | one of REGISTERED, BILLING, DELIVERY |
| line1 | text | no |  |  | PII |
| line2 | text | yes |  |  | PII |
| landmark | text | yes |  |  |  |
| city | text | no |  |  |  |
| state_code | text | no |  |  |  |
| pincode | text | no |  |  |  |
| latitude | numeric(9,6) | yes |  |  |  |
| longitude | numeric(9,6) | yes |  |  |  |
| is_default | boolean | no | false |  |  |
| status | text | no | 'PENDING_CONFIRMATION' |  | one of PENDING_CONFIRMATION, CONFIRMED, INACTIVE |
| confirmed_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, address_type where is_default); check pin: `pincode ~ '^[0-9]{6}$'`.

### `kyc_cases`

One verification attempt. Resubmission opens a new attempt (FR-ONB-03). Reviewer must not be the shop owner (AZ-10).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-03, FR-ONB-04. *Source names collapsed here:* shopkeeper_verifications, retailer_kyc.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| attempt_no | integer | no | 1 |  | attempt_no >0 |
| status | text | no | 'DRAFT' |  | one of DRAFT, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, ON_HOLD |
| onboarding_step | integer | no | 1 |  | onboarding_step >0 |
| draft_data | jsonb | yes |  |  |  |
| submitted_at | timestamptz | yes |  |  |  |
| reviewer_user_id | uuid | yes |  | FK users.id |  |
| decided_at | timestamptz | yes |  |  |  |
| decision_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, attempt_no); unique (shop_id where status IN ('DRAFT','SUBMITTED','UNDER_REVIEW')); index (status, submitted_at).

### `kyc_case_documents`

Documents attached to a KYC attempt with a per-document review.

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-02, FR-ONB-04. *Source names collapsed here:* retailer_kyc_documents, shopkeeper_documents.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| kyc_case_id | uuid | no |  | FK kyc_cases.id |  |
| file_id | uuid | no |  | FK files.id |  |
| document_type | text | no |  |  | one of DRUG_LICENCE_RETAIL, GST_CERTIFICATE, PAN, OWNER_ID_PROOF, SHOP_PHOTO, OTHER |
| review_status | text | no | 'PENDING' |  | one of PENDING, ACCEPTED, REJECTED |
| review_note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (kyc_case_id, file_id).

### `kyc_case_events`

State transitions of a KYC attempt (who, when, why).

*Kind:* append-only. *Scope:* shop. *Requirements:* FR-ONB-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| kyc_case_id | uuid | no |  | FK kyc_cases.id |  |
| from_status | text | yes |  |  | one of DRAFT, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, ON_HOLD |
| to_status | text | no |  |  | one of DRAFT, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, ON_HOLD |
| actor_user_id | uuid | no |  | FK users.id |  |
| reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (kyc_case_id, created_at).

### `shop_profile_change_requests`

Post-verification changes to licence, GST, legal name or address that need approval (FR-ONB-07).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ONB-07.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| change_group | text | no |  |  | one of LICENCE, GST, ADDRESS, LEGAL_NAME |
| proposed | jsonb | no |  |  |  |
| status | text | no | 'PENDING' |  | one of PENDING, APPROVED, REJECTED |
| requested_by | uuid | no |  | FK users.id |  |
| reviewed_by | uuid | yes |  | FK users.id |  |
| reviewed_at | timestamptz | yes |  |  |  |
| decision_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (status, created_at).

### `rider_profiles`

Delivery rider onboarding data and duty state (FR-ONB-06). Unverified riders cannot be assigned (AZ-09).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-ONB-06, FR-DLV-02. *Source names collapsed here:* delivery_profiles.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id | unique |
| home_warehouse_id | uuid | yes |  | FK warehouses.id |  |
| vehicle_type | text | no |  |  | one of BICYCLE, BIKE, SCOOTER, VAN, OTHER |
| vehicle_number | text | yes |  |  | PII |
| driving_licence_no | text | yes |  |  | PII |
| verification_status | text | no | 'DRAFT' |  | one of DRAFT, SUBMITTED, VERIFIED, REJECTED, SUSPENDED |
| is_on_duty | boolean | no | false |  |  |
| duty_changed_at | timestamptz | yes |  |  |  |
| verified_by | uuid | yes |  | FK users.id |  |
| verified_at | timestamptz | yes |  |  |  |
| decision_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (home_warehouse_id, verification_status).

### `rider_documents`

Documents for rider verification.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-ONB-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| rider_profile_id | uuid | no |  | FK rider_profiles.id |  |
| file_id | uuid | no |  | FK files.id |  |
| document_type | text | no |  |  | one of DRIVING_LICENCE, ID_PROOF, VEHICLE_REGISTRATION, PHOTO, OTHER |
| review_status | text | no | 'PENDING' |  | one of PENDING, ACCEPTED, REJECTED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (rider_profile_id, file_id).

## Module credit

### `credit_applications`

Request for a credit limit (FR-CRD-01). Independent from KYC.

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-CRD-01, FR-CRD-02. *Source names collapsed here:* credit_requests, shopkeeper_credit_reviews.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| requested_limit | numeric(14,2) | no |  |  | requested_limit >0 |
| requested_terms_days | integer | no |  |  | requested_terms_days >=0 |
| status | text | no | 'SUBMITTED' |  | one of SUBMITTED, UNDER_REVIEW, APPROVED, REJECTED, WITHDRAWN |
| submitted_by | uuid | no |  | FK users.id |  |
| decided_by | uuid | yes |  | FK users.id |  |
| second_approver_id | uuid | yes |  | FK users.id | dual control above the threshold setting (OQ-06) |
| approved_limit | numeric(14,2) | yes |  |  | approved_limit >=0 |
| approved_terms_days | integer | yes |  |  | approved_terms_days >=0 |
| decided_at | timestamptz | yes |  |  |  |
| decision_note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check dual: `second_approver_id IS NULL OR (second_approver_id <> decided_by AND second_approver_id <> submitted_by)`; check decided: `status NOT IN ('APPROVED','REJECTED') OR decided_by IS NOT NULL`; check approved: `status <> 'APPROVED' OR approved_limit IS NOT NULL`; index (shop_id, status); index (status, created_at).

### `credit_terms`

Effective-dated approved credit terms. A change is a new row; current terms are the latest effective_from not in the future.

*Kind:* append-only. *Scope:* shop. *Requirements:* FR-CRD-02, FR-CRD-04. *Source names collapsed here:* credit_limits.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| application_id | uuid | yes |  | FK credit_applications.id |  |
| credit_limit | numeric(14,2) | no |  |  | credit_limit >=0 |
| payment_terms_days | integer | no |  |  | payment_terms_days >=0 |
| effective_from | timestamptz | no | now() |  |  |
| approved_by | uuid | no |  | FK users.id |  |
| second_approved_by | uuid | yes |  | FK users.id |  |
| reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (shop_id, effective_from desc).

### `credit_holds`

Manual or automatic blocks on credit purchases (overdue, licence, manual).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-CRD-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| hold_type | text | no |  |  | one of MANUAL, OVERDUE, LICENCE, KYC |
| reason | text | no |  |  |  |
| placed_by | uuid | yes |  | FK users.id |  |
| placed_at | timestamptz | no | now() |  |  |
| released_by | uuid | yes |  | FK users.id |  |
| released_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, hold_type where released_at IS NULL).

### `credit_accounts`

Lock target and running exposure per shop. Orders lock this row so parallel orders cannot exceed the limit (ADR-0110).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-CRD-03, FR-CRD-04. *Source names collapsed here:* advance_balances.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| shop_id | uuid | no |  | PK FK shops.id |  |
| outstanding_balance | numeric(14,2) | no | 0 |  | sum of ledger (invoices minus payments and credit notes) |
| reserved_amount | numeric(14,2) | no | 0 |  | reserved_amount >=0; value of open orders not yet invoiced |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

## Module catalogue

### `suppliers`

Internal supplier records. There is no supplier login in V1 (FR-PRC-01).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-PRC-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | unique |
| name | text | no |  |  |  |
| gstin | text | yes |  |  |  |
| pan | text | yes |  |  |  |
| drug_licence_no | text | yes |  |  |  |
| contact_name | text | yes |  |  | PII |
| phone | text | yes |  |  | PII |
| email | text | yes |  |  | PII |
| address_line1 | text | yes |  |  |  |
| city | text | yes |  |  |  |
| state_code | text | yes |  |  |  |
| payment_terms_days | integer | no | 0 |  | payment_terms_days >=0 |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE, BLOCKED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check gstin_fmt: `gstin IS NULL OR gstin ~ '^[0-9]{2}[A-Z0-9]{13}$'`.

### `manufacturers`

Product manufacturers / marketing companies.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| name | text | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (lower(name)).

### `brands`

Brands under a manufacturer (public brand information, FR-PUB-02).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-01, FR-PUB-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| manufacturer_id | uuid | no |  | FK manufacturers.id |  |
| name | text | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (manufacturer_id, lower(name)).

### `categories`

Product category tree.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| parent_id | uuid | yes |  | FK categories.id |  |
| name | text | no |  |  |  |
| slug | text | no |  |  | unique |
| sort_order | integer | no | 0 |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, INACTIVE |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `products`

Product master (FR-ORD-01). No clinical advice content is stored (DEC on PUB-KC).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-01, FR-ORD-02. *Source names collapsed here:* products.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| sku | text | no |  |  | unique |
| name | text | no |  |  |  |
| generic_name | text | yes |  |  |  |
| manufacturer_id | uuid | no |  | FK manufacturers.id |  |
| brand_id | uuid | yes |  | FK brands.id |  |
| category_id | uuid | no |  | FK categories.id |  |
| hsn_code | text | no |  |  |  |
| tax_rate_id | uuid | no |  | FK tax_rates.id |  |
| pack_label | text | yes |  |  | e.g. strip of 10 |
| units_per_pack | integer | no | 1 |  | units_per_pack >0 |
| mrp | numeric(14,2) | no |  |  | mrp >0 |
| min_dispatch_shelf_life_days | integer | no | 0 |  | min_dispatch_shelf_life_days >=0; FR-INV-03: minimum remaining shelf life a batch needs to be allocated |
| drug_schedule | text | no | 'NONE' |  | one of NONE, H, H1, X |
| requires_cold_chain | boolean | no | false |  |  |
| barcode | text | yes |  |  | unique |
| image_storage_key | text | yes |  |  |  |
| description | text | yes |  |  |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, ACTIVE, DISCONTINUED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check hsn_fmt: `hsn_code ~ '^[0-9]{4,8}$'`; index (category_id, status); index (manufacturer_id); index (lower(name)).

### `product_prices`

Effective-dated trade price (price to retailer). Price is global in V1 (assumption A5). Never edited in place: close the old row, open a new one.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-01, FR-ORD-04. *Source names collapsed here:* product_prices.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| product_id | uuid | no |  | FK products.id |  |
| trade_price | numeric(14,2) | no |  |  | trade_price >0 |
| effective_from | timestamptz | no |  |  |  |
| effective_to | timestamptz | yes |  |  |  |
| created_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check window: `effective_to IS NULL OR effective_to > effective_from`.

### `trade_schemes`

Offers: percent discount or bonus quantity, no stacking (OQ-07 default).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-ORD-10. *Source names collapsed here:* product_schemes.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| code | text | no |  |  | unique |
| name | text | no |  |  |  |
| scheme_type | text | no |  |  | one of PERCENT_DISCOUNT, BONUS_QUANTITY |
| product_id | uuid | no |  | FK products.id |  |
| min_qty | integer | no |  |  | min_qty >0; buy quantity that triggers the scheme |
| discount_pct | numeric(7,4) | yes |  |  |  |
| bonus_qty | integer | yes |  |  | bonus_qty >0 |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| valid_from | timestamptz | no |  |  |  |
| valid_to | timestamptz | yes |  |  |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, ACTIVE, ENDED |
| created_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check shape: `(scheme_type='PERCENT_DISCOUNT' AND discount_pct > 0 AND discount_pct <= 100 AND bonus_qty IS NULL) OR (scheme_type='BONUS_QUANTITY' AND bonus_qty > 0 AND discount_pct IS NULL)`; check window: `valid_to IS NULL OR valid_to > valid_from`; index (product_id, status, valid_from).

### `favourite_products`

Chemist favourites for reorder (FR-ORD-09).

*Kind:* link. *Scope:* shop. *Requirements:* FR-ORD-09.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| shop_id | uuid | no |  | PK FK shops.id |  |
| product_id | uuid | no |  | PK FK products.id |  |
| created_at | timestamptz | no | now() |  |  |

## Module inventory

### `stock_batches`

A manufacturer batch of a product (FEFO unit). Batch identity is product + batch number.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-PRC-03, FR-INV-02, FR-INV-03. *Source names collapsed here:* batches, stock_batches.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_no | text | no |  |  |  |
| manufactured_on | date | yes |  |  |  |
| expiry_date | date | no |  |  |  |
| mrp | numeric(14,2) | yes |  |  | mrp >0 |
| supplier_id | uuid | yes |  | FK suppliers.id |  |
| first_received_on | date | no | current_date |  | FEFO tie-break after expiry |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (product_id, batch_no); check dates: `manufactured_on IS NULL OR expiry_date > manufactured_on`; index (product_id, expiry_date, first_received_on, id); index (expiry_date).

### `stock_balances`

Current quantities per warehouse and batch, maintained in the same transaction as the movement. Row lock target for allocation.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-02, FR-INV-03, FR-INV-04. *Source names collapsed here:* warehouse_inventory.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| warehouse_id | uuid | no |  | PK FK warehouses.id |  |
| batch_id | uuid | no |  | PK FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| qty_on_hand | integer | no | 0 |  | qty_on_hand >=0 |
| qty_reserved | integer | no | 0 |  | qty_reserved >=0 |
| qty_quarantined | integer | no | 0 |  | qty_quarantined >=0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check commitment: `qty_reserved + qty_quarantined <= qty_on_hand`; index (warehouse_id, product_id); index (batch_id).

### `stock_movements`

Append-only stock ledger (ADR-0110). Every quantity change is a row; corrections are new rows.

*Kind:* append-only. *Scope:* warehouse. *Requirements:* FR-INV-02, FR-INV-05. *Source names collapsed here:* batch_stock_movements, stock_movements.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| movement_type | text | no |  |  | one of OPENING_BALANCE, RECEIPT, RESERVE, RELEASE_RESERVATION, DISPATCH, RETURN_RESTOCK, ADJUSTMENT_IN, ADJUSTMENT_OUT, TRANSFER_OUT, TRANSFER_IN, QUARANTINE, RELEASE_QUARANTINE, WRITE_OFF |
| qty_delta | integer | no | 0 |  | change to on-hand |
| reserved_delta | integer | no | 0 |  |  |
| quarantine_delta | integer | no | 0 |  |  |
| on_hand_after | integer | no |  |  | on_hand_after >=0 |
| reserved_after | integer | no |  |  | reserved_after >=0 |
| quarantined_after | integer | no |  |  | quarantined_after >=0 |
| reference_type | text | yes |  |  |  |
| reference_id | uuid | yes |  |  |  |
| reason_code | text | yes |  |  |  |
| actor_user_id | uuid | yes |  | FK users.id |  |
| correlation_id | uuid | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check nonzero: `qty_delta <> 0 OR reserved_delta <> 0 OR quarantine_delta <> 0`; index (warehouse_id, batch_id, created_at); index (reference_type, reference_id); index (product_id, created_at).

### `stock_adjustments`

Manual stock changes with a reason code and approval (FR-INV-05).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-05. *Source names collapsed here:* stock_adjustments.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| adjustment_number | text | no |  |  | unique |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| direction | text | no |  |  | one of INCREASE, DECREASE |
| quantity | integer | no |  |  | quantity >0 |
| reason_code | text | no |  |  | one of DAMAGE, EXPIRY, THEFT, COUNT_CORRECTION, FOUND, OTHER |
| note | text | yes |  |  |  |
| status | text | no | 'PENDING_APPROVAL' |  | one of PENDING_APPROVAL, APPROVED, REJECTED, POSTED |
| requested_by | uuid | no |  | FK users.id |  |
| approved_by | uuid | yes |  | FK users.id |  |
| approved_at | timestamptz | yes |  |  |  |
| posted_movement_id | uuid | yes |  | FK stock_movements.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check approver: `approved_by IS NULL OR approved_by <> requested_by`; index (warehouse_id, status).

### `quarantine_holds`

Stock held out of sale (expiry, damage, recall, return inspection). Reduces available quantity via qty_quarantined.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-06, FR-RET-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| quantity | integer | no |  |  | quantity >0 |
| reason | text | no |  |  | one of EXPIRY, DAMAGE, RECALL, INSPECTION, RETURN_INSPECTION |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, RELEASED, DISPOSED |
| outcome | text | yes |  |  | one of RELEASE, DESTROY, RETURN_TO_SUPPLIER |
| placed_by | uuid | yes |  | FK users.id |  |
| closed_by | uuid | yes |  | FK users.id |  |
| closed_at | timestamptz | yes |  |  |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (warehouse_id, status).

### `stock_transfers`

Inter-warehouse transfer header (FR-INV-07).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-07. *Source names collapsed here:* warehouse_transfers, stock_transfers.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| transfer_number | text | no |  |  | unique |
| from_warehouse_id | uuid | no |  | FK warehouses.id |  |
| to_warehouse_id | uuid | no |  | FK warehouses.id |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, DISPATCHED, RECEIVED, RECEIVED_WITH_DISCREPANCY, CANCELLED |
| created_by | uuid | no |  | FK users.id |  |
| dispatched_at | timestamptz | yes |  |  |  |
| received_at | timestamptz | yes |  |  |  |
| received_by | uuid | yes |  | FK users.id |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check distinct: `from_warehouse_id <> to_warehouse_id`; index (from_warehouse_id, status); index (to_warehouse_id, status).

### `stock_transfer_items`

Transfer lines per batch with dispatched and received quantities.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-07, FR-RET-05.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| transfer_id | uuid | no |  | FK stock_transfers.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| dispatched_qty | integer | no |  |  | dispatched_qty >0 |
| received_qty | integer | yes |  |  | received_qty >=0 |
| discrepancy_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (transfer_id, batch_id).

### `stock_audits`

Physical audit / cycle count session (FR-INV-08).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| audit_number | text | no |  |  | unique |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| audit_type | text | no |  |  | one of CYCLE_COUNT, FULL |
| zone_id | uuid | yes |  | FK warehouse_zones.id |  |
| status | text | no | 'OPEN' |  | one of OPEN, COUNTING, SUBMITTED, APPROVED, CLOSED, CANCELLED |
| started_by | uuid | no |  | FK users.id |  |
| submitted_at | timestamptz | yes |  |  |  |
| approved_by | uuid | yes |  | FK users.id |  |
| approved_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check approver: `approved_by IS NULL OR approved_by <> started_by`; index (warehouse_id, status).

### `stock_audit_lines`

Expected (snapshot) and counted quantity per batch.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| audit_id | uuid | no |  | FK stock_audits.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| expected_qty | integer | no |  |  | expected_qty >=0 |
| counted_qty | integer | yes |  |  | counted_qty >=0 |
| adjustment_id | uuid | yes |  | FK stock_adjustments.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (audit_id, batch_id).

### `reorder_floors`

Low-stock floor per warehouse and product (FR-INV-09).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-09.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| product_id | uuid | no |  | FK products.id |  |
| floor_qty | integer | no |  |  | floor_qty >=0 |
| target_qty | integer | yes |  |  | target_qty >=0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (warehouse_id, product_id); check target: `target_qty IS NULL OR target_qty >= floor_qty`.

## Module procurement

### `purchase_orders`

Purchase order (FR-PRC-02). Approver must differ from creator (AZ-10).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| po_number | text | no |  |  | unique |
| supplier_id | uuid | no |  | FK suppliers.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, PENDING_APPROVAL, APPROVED, PARTIALLY_RECEIVED, RECEIVED, CANCELLED, CLOSED |
| order_date | date | no | current_date |  |  |
| expected_date | date | yes |  |  |  |
| currency | char(3) | no | 'INR' |  |  |
| subtotal | numeric(14,2) | no | 0 |  | subtotal >=0 |
| tax_total | numeric(14,2) | no | 0 |  | tax_total >=0 |
| grand_total | numeric(14,2) | no | 0 |  | grand_total >=0 |
| notes | text | yes |  |  |  |
| created_by | uuid | no |  | FK users.id |  |
| approved_by | uuid | yes |  | FK users.id |  |
| approved_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check approver: `approved_by IS NULL OR approved_by <> created_by`; check total: `grand_total = subtotal + tax_total`; index (warehouse_id, status); index (supplier_id, status).

### `purchase_order_items`

Ordered products and unit cost.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| purchase_order_id | uuid | no |  | FK purchase_orders.id |  |
| product_id | uuid | no |  | FK products.id |  |
| ordered_qty | integer | no |  |  | ordered_qty >0 |
| received_qty | integer | no | 0 |  | received_qty >=0 |
| unit_cost | numeric(14,2) | no |  |  | unit_cost >=0 |
| tax_rate_id | uuid | no |  | FK tax_rates.id |  |
| line_total | numeric(14,2) | no |  |  | line_total >=0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (purchase_order_id, product_id).

### `goods_receipts`

Goods receipt (GRN). Posting creates batches, movements and a payable reference. Same supplier invoice cannot be posted twice.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-03, FR-PRC-04. *Source names collapsed here:* goods_receipts, grn_receipts, supplier_invoices.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| grn_number | text | no |  |  | unique |
| purchase_order_id | uuid | yes |  | FK purchase_orders.id |  |
| supplier_id | uuid | no |  | FK suppliers.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| supplier_invoice_no | text | yes |  |  |  |
| supplier_invoice_date | date | yes |  |  |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, POSTED, CANCELLED |
| received_by | uuid | no |  | FK users.id |  |
| posted_at | timestamptz | yes |  |  |  |
| import_job_id | uuid | yes |  | FK import_jobs.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (supplier_id, supplier_invoice_no where supplier_invoice_no IS NOT NULL AND status <> 'CANCELLED'); index (warehouse_id, status).

### `goods_receipt_items`

Received lines per batch; accepted + rejected must equal received.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-03, FR-PRC-05. *Source names collapsed here:* goods_receipt_items, supplier_invoice_items.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| goods_receipt_id | uuid | no |  | FK goods_receipts.id |  |
| po_item_id | uuid | yes |  | FK purchase_order_items.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| received_qty | integer | no |  |  | received_qty >0 |
| accepted_qty | integer | no |  |  | accepted_qty >=0 |
| rejected_qty | integer | no |  |  | rejected_qty >=0 |
| unit_cost | numeric(14,2) | yes |  |  | unit_cost >=0 |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (goods_receipt_id, batch_id); check split: `accepted_qty + rejected_qty = received_qty`.

### `receipt_discrepancies`

Recorded differences between ordered, invoiced and received goods (FR-PRC-05).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-PRC-05.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| goods_receipt_id | uuid | no |  | FK goods_receipts.id |  |
| goods_receipt_item_id | uuid | yes |  | FK goods_receipt_items.id |  |
| discrepancy_type | text | no |  |  | one of SHORT, EXCESS, DAMAGED, WRONG_ITEM, NEAR_EXPIRY |
| quantity | integer | no |  |  | quantity >0 |
| note | text | yes |  |  |  |
| status | text | no | 'OPEN' |  | one of OPEN, RESOLVED |
| resolved_by | uuid | yes |  | FK users.id |  |
| resolved_at | timestamptz | yes |  |  |  |
| resolution_note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (status, created_at).

## Module orders

### `carts`

Working basket of a shop. Holds no prices; prices come from the server quote (FR-ORD-03).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ORD-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| created_by | uuid | no |  | FK users.id |  |
| status | text | no | 'OPEN' |  | one of OPEN, CHECKED_OUT, ABANDONED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id where status='OPEN').

### `cart_items`

Product and quantity in a cart.

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ORD-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| cart_id | uuid | no |  | FK carts.id |  |
| product_id | uuid | no |  | FK products.id |  |
| quantity | integer | no |  |  | quantity >0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (cart_id, product_id).

### `quotes`

Server-side price and credit quote, valid for a short time (FR-ORD-04). Client prices are never trusted (AZ-17).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-ORD-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| cart_id | uuid | yes |  | FK carts.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| currency | char(3) | no | 'INR' |  |  |
| subtotal | numeric(14,2) | no |  |  | subtotal >=0 |
| discount_total | numeric(14,2) | no |  |  | discount_total >=0 |
| tax_total | numeric(14,2) | no |  |  | tax_total >=0 |
| round_off | numeric(14,2) | no | 0 |  |  |
| grand_total | numeric(14,2) | no |  |  | grand_total >=0 |
| available_credit | numeric(14,2) | yes |  |  |  |
| credit_ok | boolean | no |  |  |  |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, EXPIRED, CONSUMED |
| expires_at | timestamptz | no |  |  |  |
| pricing_snapshot | jsonb | yes |  |  |  |
| created_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check total: `grand_total = subtotal - discount_total + tax_total + round_off`; index (shop_id, status, expires_at).

### `quote_lines`

Priced lines of a quote.

*Kind:* append-only. *Scope:* shop. *Requirements:* FR-ORD-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| quote_id | uuid | no |  | FK quotes.id |  |
| product_id | uuid | no |  | FK products.id |  |
| quantity | integer | no |  |  | quantity >0 |
| bonus_qty | integer | no | 0 |  | bonus_qty >=0 |
| unit_price | numeric(14,2) | no |  |  | unit_price >=0 |
| scheme_id | uuid | yes |  | FK trade_schemes.id |  |
| discount_amount | numeric(14,2) | no | 0 |  | discount_amount >=0 |
| taxable_value | numeric(14,2) | no |  |  | taxable_value >=0 |
| tax_rate | numeric(5,2) | no |  |  | tax_rate >=0 |
| tax_amount | numeric(14,2) | no |  |  | tax_amount >=0 |
| line_total | numeric(14,2) | no |  |  | line_total >=0 |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: unique (quote_id, product_id); check taxable: `taxable_value = quantity * unit_price - discount_amount`; check total: `line_total = taxable_value + tax_amount`.

### `orders`

Chemist order. Placement is idempotent per shop and placement key; totals are server computed (FR-ORD-05).

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-ORD-05, FR-ORD-06, FR-ORD-07.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_number | text | no |  |  | unique |
| shop_id | uuid | no |  | FK shops.id |  |
| placed_by | uuid | no |  | FK users.id |  |
| on_behalf | boolean | no | false |  |  |
| on_behalf_reason | text | yes |  |  |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| quote_id | uuid | yes |  | FK quotes.id |  |
| status | text | no | 'PLACED' |  | one of PLACED, CONFIRMED, PICKING, PACKED, DISPATCHED, DELIVERED, PARTIALLY_DELIVERED, FAILED_DELIVERY, CANCELLED, ON_HOLD |
| payment_mode | text | no |  |  | one of CREDIT, PREPAID, PAY_ON_DELIVERY |
| currency | char(3) | no | 'INR' |  |  |
| subtotal | numeric(14,2) | no |  |  | subtotal >=0 |
| discount_total | numeric(14,2) | no | 0 |  | discount_total >=0 |
| tax_total | numeric(14,2) | no |  |  | tax_total >=0 |
| round_off | numeric(14,2) | no | 0 |  |  |
| grand_total | numeric(14,2) | no |  |  | grand_total >=0 |
| delivery_address_id | uuid | no |  | FK shop_addresses.id |  |
| delivery_address_snapshot | jsonb | no |  |  |  |
| placement_key | text | no |  |  |  |
| credit_check | jsonb | yes |  |  |  |
| placed_at | timestamptz | no | now() |  |  |
| confirmed_at | timestamptz | yes |  |  |  |
| cancelled_at | timestamptz | yes |  |  |  |
| cancel_reason | text | yes |  |  |  |
| notes | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, placement_key); check total: `grand_total = subtotal - discount_total + tax_total + round_off`; check behalf: `NOT on_behalf OR on_behalf_reason IS NOT NULL`; check cancel: `status <> 'CANCELLED' OR (cancelled_at IS NOT NULL AND cancel_reason IS NOT NULL)`; index (shop_id, placed_at desc); index (warehouse_id, status, placed_at); index (status).

### `order_items`

Order lines with quantities per stage. Price and tax are snapshotted.

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-ORD-05, FR-ORD-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| line_no | integer | no |  |  | line_no >0 |
| product_id | uuid | no |  | FK products.id |  |
| ordered_qty | integer | no |  |  | ordered_qty >0 |
| bonus_qty | integer | no | 0 |  | bonus_qty >=0 |
| allocated_qty | integer | no | 0 |  | allocated_qty >=0 |
| packed_qty | integer | no | 0 |  | packed_qty >=0 |
| delivered_qty | integer | no | 0 |  | delivered_qty >=0 |
| unit_price | numeric(14,2) | no |  |  | unit_price >=0 |
| scheme_id | uuid | yes |  | FK trade_schemes.id |  |
| discount_amount | numeric(14,2) | no | 0 |  | discount_amount >=0 |
| taxable_value | numeric(14,2) | no |  |  | taxable_value >=0 |
| tax_rate | numeric(5,2) | no |  |  | tax_rate >=0 |
| tax_amount | numeric(14,2) | no |  |  | tax_amount >=0 |
| line_total | numeric(14,2) | no |  |  | line_total >=0 |
| status | text | no | 'OPEN' |  | one of OPEN, ALLOCATED, SHORT, CANCELLED |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (order_id, line_no); check taxable: `taxable_value = ordered_qty * unit_price - discount_amount`; check total: `line_total = taxable_value + tax_amount`; check stages: `allocated_qty <= ordered_qty + bonus_qty AND packed_qty <= allocated_qty AND delivered_qty <= packed_qty`; index (product_id).

### `order_status_history`

Every order status change with actor and reason.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-ORD-06. *Source names collapsed here:* order_status_history.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| from_status | text | yes |  |  | one of PLACED, CONFIRMED, PICKING, PACKED, DISPATCHED, DELIVERED, PARTIALLY_DELIVERED, FAILED_DELIVERY, CANCELLED, ON_HOLD |
| to_status | text | no |  |  | one of PLACED, CONFIRMED, PICKING, PACKED, DISPATCHED, DELIVERED, PARTIALLY_DELIVERED, FAILED_DELIVERY, CANCELLED, ON_HOLD |
| actor_user_id | uuid | yes |  | FK users.id |  |
| reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (order_id, created_at).

### `order_exceptions`

Orders needing human attention (short stock, credit hold, address, price review) (FR-ORD-08).

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-ORD-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| exception_type | text | no |  |  | one of SHORT_STOCK, CREDIT_HOLD, ADDRESS_ISSUE, PRICE_REVIEW, OTHER |
| status | text | no | 'OPEN' |  | one of OPEN, RESOLVED |
| detail | text | yes |  |  |  |
| opened_by | uuid | yes |  | FK users.id |  |
| resolved_by | uuid | yes |  | FK users.id |  |
| resolved_at | timestamptz | yes |  |  |  |
| resolution | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (status, created_at); index (order_id).

### `stock_reservations`

FEFO allocation: units reserved from a specific batch for an order line. Expires unless consumed (FR-INV-03, FR-INV-04).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-03, FR-INV-04. *Source names collapsed here:* order_allocations, batch_allocations, order_item_batches, stock_reservations.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_item_id | uuid | no |  | FK order_items.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| product_id | uuid | no |  | FK products.id |  |
| quantity | integer | no |  |  | quantity >0 |
| status | text | no | 'ACTIVE' |  | one of ACTIVE, CONSUMED, RELEASED, EXPIRED |
| expires_at | timestamptz | yes |  |  |  |
| released_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (order_item_id); index (warehouse_id, batch_id, status); index (expires_at where status='ACTIVE').

### `pick_lists`

Pick, verify and pack work for one order (FR-INV-10).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| status | text | no | 'OPEN' |  | one of OPEN, IN_PROGRESS, VERIFIED, PACKED, CANCELLED |
| assigned_to | uuid | yes |  | FK users.id |  |
| started_at | timestamptz | yes |  |  |  |
| verified_by | uuid | yes |  | FK users.id |  |
| completed_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (order_id where status <> 'CANCELLED'); index (warehouse_id, status).

### `pick_list_lines`

Pick line per reservation with picked and verified quantities.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| pick_list_id | uuid | no |  | FK pick_lists.id |  |
| reservation_id | uuid | no |  | FK stock_reservations.id | unique |
| picked_qty | integer | no | 0 |  | picked_qty >=0 |
| verified_qty | integer | no | 0 |  | verified_qty >=0 |
| status | text | no | 'PENDING' |  | one of PENDING, PICKED, SHORT, VERIFIED |
| short_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check qty: `verified_qty <= picked_qty`.

### `packages`

Cartons packed for an order.

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-INV-10. *Source names collapsed here:* packing_cartons.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| package_no | integer | no |  |  | package_no >0 |
| barcode | text | yes |  |  | unique |
| weight_grams | integer | yes |  |  | weight_grams >0 |
| packed_by | uuid | no |  | FK users.id |  |
| packed_at | timestamptz | no | now() |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (order_id, package_no).

### `package_items`

What is in each carton, by order line and batch.

*Kind:* link. *Scope:* warehouse. *Requirements:* FR-INV-10.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| package_id | uuid | no |  | PK FK packages.id |  |
| order_item_id | uuid | no |  | PK FK order_items.id |  |
| batch_id | uuid | no |  | PK FK stock_batches.id |  |
| quantity | integer | no |  |  | quantity >0 |
| created_at | timestamptz | no | now() |  |  |

## Module finance

### `challans`

Delivery challan issued at dispatch (FR-FIN-02). Immutable once issued.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-FIN-02. *Source names collapsed here:* delivery_challans.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| challan_number | text | no |  |  | unique |
| order_id | uuid | no |  | FK orders.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| issued_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (order_id); index (shop_id, created_at).

### `challan_lines`

Items on a challan by batch.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-FIN-02. *Source names collapsed here:* challan_items.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| challan_id | uuid | no |  | FK challans.id |  |
| order_item_id | uuid | no |  | FK order_items.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| batch_no | text | no |  |  |  |
| expiry_date | date | no |  |  |  |
| quantity | integer | no |  |  | quantity >0 |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (order_item_id).

### `invoices`

GST tax invoice (FR-FIN-01). Immutable; cancellation is a credit note. Parties are snapshotted.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-FIN-01. *Source names collapsed here:* invoices, gst_invoices.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| invoice_number | text | no |  |  | unique |
| order_id | uuid | no |  | FK orders.id |  |
| challan_id | uuid | yes |  | FK challans.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| gst_registration_id | uuid | no |  | FK gst_registrations.id |  |
| invoice_date | date | no |  |  |  |
| due_date | date | yes |  |  |  |
| seller_snapshot | jsonb | no |  |  |  |
| buyer_snapshot | jsonb | no |  |  |  |
| place_of_supply_state | text | no |  |  |  |
| is_interstate | boolean | no |  |  |  |
| currency | char(3) | no | 'INR' |  |  |
| taxable_total | numeric(14,2) | no |  |  | taxable_total >=0 |
| cgst_total | numeric(14,2) | no | 0 |  | cgst_total >=0 |
| sgst_total | numeric(14,2) | no | 0 |  | sgst_total >=0 |
| igst_total | numeric(14,2) | no | 0 |  | igst_total >=0 |
| round_off | numeric(14,2) | no | 0 |  |  |
| grand_total | numeric(14,2) | no |  |  | grand_total >=0 |
| generated_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check total: `grand_total = taxable_total + cgst_total + sgst_total + igst_total + round_off`; check tax_split: `(is_interstate AND cgst_total = 0 AND sgst_total = 0) OR (NOT is_interstate AND igst_total = 0)`; index (shop_id, invoice_date desc); index (order_id); index (warehouse_id, invoice_date).

### `invoice_lines`

Invoice lines per batch with HSN and split tax.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-FIN-01. *Source names collapsed here:* gst_invoice_lines.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| invoice_id | uuid | no |  | FK invoices.id |  |
| line_no | integer | no |  |  | line_no >0 |
| order_item_id | uuid | yes |  | FK order_items.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | yes |  | FK stock_batches.id |  |
| description | text | no |  |  |  |
| hsn_code | text | no |  |  |  |
| batch_no | text | yes |  |  |  |
| expiry_date | date | yes |  |  |  |
| quantity | integer | no |  |  | quantity >0 |
| unit_price | numeric(14,2) | no |  |  | unit_price >=0 |
| discount_amount | numeric(14,2) | no | 0 |  | discount_amount >=0 |
| taxable_value | numeric(14,2) | no |  |  | taxable_value >=0 |
| cgst_rate | numeric(5,2) | no | 0 |  | cgst_rate >=0 |
| sgst_rate | numeric(5,2) | no | 0 |  | sgst_rate >=0 |
| igst_rate | numeric(5,2) | no | 0 |  | igst_rate >=0 |
| cgst_amount | numeric(14,2) | no | 0 |  | cgst_amount >=0 |
| sgst_amount | numeric(14,2) | no | 0 |  | sgst_amount >=0 |
| igst_amount | numeric(14,2) | no | 0 |  | igst_amount >=0 |
| line_total | numeric(14,2) | no |  |  | line_total >=0 |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: unique (invoice_id, line_no); check taxable: `taxable_value = quantity * unit_price - discount_amount`; check total: `line_total = taxable_value + cgst_amount + sgst_amount + igst_amount`; check split: `(igst_amount = 0 AND igst_rate = 0) OR (cgst_amount = 0 AND sgst_amount = 0 AND cgst_rate = 0 AND sgst_rate = 0)`; index (product_id); index (batch_id).

### `invoice_balances`

Settlement state per invoice, updated in the payment/credit-note transaction. Derived; reconciled against payment_allocations.

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-FIN-03, FR-FIN-06, FR-FIN-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| invoice_id | uuid | no |  | PK FK invoices.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| invoice_total | numeric(14,2) | no |  |  | invoice_total >=0 |
| amount_paid | numeric(14,2) | no | 0 |  | amount_paid >=0 |
| amount_credited | numeric(14,2) | no | 0 |  | amount_credited >=0 |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check settled: `amount_paid + amount_credited <= invoice_total`; index (shop_id).

### `payments`

Money received from a shop. Retries with the same idempotency key return the same payment (FR-FIN-03).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-FIN-03, FR-FIN-04, FR-FIN-07. *Source names collapsed here:* payments, advance_payments.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| payment_number | text | no |  |  | unique |
| shop_id | uuid | no |  | FK shops.id |  |
| amount | numeric(14,2) | no |  |  | amount >0 |
| currency | char(3) | no | 'INR' |  |  |
| method | text | no |  |  | one of CASH, UPI, NEFT, IMPS, RTGS, CHEQUE |
| utr | text | yes |  |  |  |
| cheque_no | text | yes |  |  |  |
| received_on | date | no |  |  |  |
| source | text | no |  |  | one of RIDER_COLLECTION, SHOP_SUBMITTED, ADMIN_ENTRY, BANK_IMPORT |
| status | text | no | 'PENDING_CONFIRMATION' |  | one of PENDING_CONFIRMATION, CONFIRMED, REJECTED |
| recorded_by | uuid | no |  | FK users.id |  |
| confirmed_by | uuid | yes |  | FK users.id |  |
| confirmed_at | timestamptz | yes |  |  |  |
| idempotency_key | text | no |  |  |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (shop_id, idempotency_key); unique (utr where utr IS NOT NULL AND status <> 'REJECTED'); check utr_required: `method IN ('CASH','CHEQUE') OR utr IS NOT NULL`; check cheque_required: `method <> 'CHEQUE' OR cheque_no IS NOT NULL`; index (shop_id, received_on desc); index (status).

### `payment_allocations`

How a payment is applied: to an invoice or held as advance. Reversals are new rows.

*Kind:* append-only. *Scope:* shop. *Requirements:* FR-FIN-03, FR-FIN-07.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| payment_id | uuid | no |  | FK payments.id |  |
| allocation_type | text | no |  |  | one of INVOICE, ADVANCE |
| invoice_id | uuid | yes |  | FK invoices.id |  |
| amount | numeric(14,2) | no |  |  | amount >0 |
| reverses_allocation_id | uuid | yes |  | FK payment_allocations.id |  |
| allocated_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check target: `(allocation_type = 'ADVANCE') = (invoice_id IS NULL)`; index (invoice_id); index (payment_id).

### `ledger_entries`

Per-shop financial ledger (FR-FIN-05). Debit increases what the shop owes. balance_after is computed under the credit_accounts lock.

*Kind:* append-only. *Scope:* shop. *Requirements:* FR-FIN-05, FR-CRD-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| shop_id | uuid | no |  | FK shops.id |  |
| entry_type | text | no |  |  | one of OPENING_BALANCE, INVOICE, PAYMENT, CREDIT_NOTE, ADJUSTMENT, REVERSAL |
| entry_date | date | no |  |  |  |
| debit | numeric(14,2) | no | 0 |  | debit >=0 |
| credit | numeric(14,2) | no | 0 |  | credit >=0 |
| balance_after | numeric(14,2) | no |  |  |  |
| currency | char(3) | no | 'INR' |  |  |
| reference_type | text | no |  |  |  |
| reference_id | uuid | no |  |  |  |
| narration | text | yes |  |  |  |
| reverses_entry_id | uuid | yes |  | FK ledger_entries.id |  |
| created_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: unique (reference_type, reference_id, entry_type); check one_side: `(debit > 0) <> (credit > 0)`; index (shop_id, created_at); index (shop_id, entry_date).

### `utr_reconciliation_batches`

A bank statement import used to match payments by UTR (FR-FIN-04).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-FIN-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| batch_no | text | no |  |  | unique |
| file_id | uuid | no |  | FK files.id |  |
| status | text | no | 'QUEUED' |  | one of QUEUED, RUNNING, COMPLETED, FAILED, EXPIRED |
| total_rows | integer | no | 0 |  | total_rows >=0 |
| matched_rows | integer | no | 0 |  | matched_rows >=0 |
| unmatched_rows | integer | no | 0 |  | unmatched_rows >=0 |
| created_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `utr_reconciliation_lines`

One statement line and its match result.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-FIN-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| batch_id | uuid | no |  | FK utr_reconciliation_batches.id |  |
| utr | text | no |  |  |  |
| amount | numeric(14,2) | no |  |  | amount >0 |
| bank_date | date | yes |  |  |  |
| match_status | text | no |  |  | one of MATCHED, UNMATCHED, AMBIGUOUS, DUPLICATE |
| payment_id | uuid | yes |  | FK payments.id |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (batch_id, match_status); index (utr).

## Module delivery

### `delivery_trips`

A rider's run for one warehouse (FR-DLV-01). Rider must be a verified rider once assigned.

*Kind:* mutable. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-01, FR-DLV-03. *Source names collapsed here:* delivery_trips, delivery_runs, deliveries, delivery_assignments.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| trip_number | text | no |  |  | unique |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| rider_user_id | uuid | yes |  | FK users.id |  |
| status | text | no | 'PLANNED' |  | one of PLANNED, OFFERED, ASSIGNED, HANDED_OVER, IN_PROGRESS, COMPLETED, CANCELLED |
| planned_date | date | no |  |  |  |
| vehicle_number | text | yes |  |  |  |
| handover_confirmed_at | timestamptz | yes |  |  |  |
| handover_confirmed_by | uuid | yes |  | FK users.id |  |
| handover_note | text | yes |  |  |  |
| rider_acknowledged_at | timestamptz | yes |  |  |  |
| started_at | timestamptz | yes |  |  |  |
| completed_at | timestamptz | yes |  |  |  |
| created_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check rider: `status IN ('PLANNED','OFFERED','CANCELLED') OR rider_user_id IS NOT NULL`; index (warehouse_id, status, planned_date); index (rider_user_id, status).

### `trip_offers`

Offers of a trip to riders; at most one accepted offer per trip (FR-DLV-02).

*Kind:* mutable. *Scope:* assigned. *Requirements:* FR-DLV-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| trip_id | uuid | no |  | FK delivery_trips.id |  |
| rider_user_id | uuid | no |  | FK users.id |  |
| status | text | no | 'OFFERED' |  | one of OFFERED, ACCEPTED, DECLINED, EXPIRED |
| offered_at | timestamptz | no | now() |  |  |
| expires_at | timestamptz | no |  |  |  |
| responded_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (trip_id, rider_user_id); unique (trip_id where status='ACCEPTED'); index (rider_user_id, status).

### `delivery_stops`

One order on a trip with its address snapshot and outcome.

*Kind:* mutable. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-01, FR-DLV-04, FR-DLV-07. *Source names collapsed here:* delivery_stops.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| trip_id | uuid | no |  | FK delivery_trips.id |  |
| order_id | uuid | no |  | FK orders.id |  |
| invoice_id | uuid | yes |  | FK invoices.id |  |
| challan_id | uuid | yes |  | FK challans.id |  |
| sequence | integer | no |  |  | sequence >0 |
| status | text | no | 'PENDING' |  | one of PENDING, ARRIVED, DELIVERED, PARTIALLY_DELIVERED, FAILED, RETURNED_TO_WAREHOUSE |
| address_snapshot | jsonb | no |  |  |  |
| eta | timestamptz | yes |  |  |  |
| arrived_at | timestamptz | yes |  |  |  |
| completed_at | timestamptz | yes |  |  |  |
| failure_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (trip_id, order_id); unique (trip_id, sequence); check failed: `status <> 'FAILED' OR failure_reason IS NOT NULL`; index (order_id).

### `delivery_stop_items`

Dispatched, delivered and rejected quantity per order line and batch (partial deliveries, FR-DLV-05).

*Kind:* mutable. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-05, FR-DLV-07.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| stop_id | uuid | no |  | FK delivery_stops.id |  |
| order_item_id | uuid | no |  | FK order_items.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| qty_dispatched | integer | no |  |  | qty_dispatched >0 |
| qty_delivered | integer | no | 0 |  | qty_delivered >=0 |
| qty_rejected | integer | no | 0 |  | qty_rejected >=0 |
| reject_reason | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (stop_id, order_item_id, batch_id); check qty: `qty_delivered + qty_rejected <= qty_dispatched`.

### `delivery_milestones`

Append-only trip and stop events. client_event_id makes offline replay idempotent (FR-DLV-10).

*Kind:* append-only. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-04, FR-DLV-10. *Source names collapsed here:* delivery_events.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| trip_id | uuid | no |  | FK delivery_trips.id |  |
| stop_id | uuid | yes |  | FK delivery_stops.id |  |
| milestone_type | text | no |  |  | one of DEPARTED_WAREHOUSE, TRIP_STARTED, ARRIVED, VERIFICATION_STARTED, DELIVERED, FAILED, TRIP_COMPLETED |
| latitude | numeric(9,6) | yes |  |  |  |
| longitude | numeric(9,6) | yes |  |  |  |
| occurred_at | timestamptz | no |  |  |  |
| client_event_id | uuid | no |  |  | unique |
| recorded_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (trip_id, occurred_at); index (stop_id).

### `delivery_verifications`

Recipient and item verification before proof of delivery (FR-DLV-05).

*Kind:* mutable. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-05.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| stop_id | uuid | no |  | FK delivery_stops.id | unique |
| recipient_name | text | no |  |  | PII |
| recipient_role | text | no |  |  | one of OWNER, STAFF, OTHER |
| items_verified | boolean | no |  |  |  |
| discrepancy_note | text | yes |  |  |  |
| otp_verified_at | timestamptz | yes |  |  |  |
| verified_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

### `proof_of_delivery`

Evidence that a stop was delivered. A stop cannot complete without it (AZ-09, OQ-08 default: signature or OTP, plus photo).

*Kind:* append-only. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-06. *Source names collapsed here:* pod_records, proof_of_deliveries, proof_of_delivery.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| stop_id | uuid | no |  | FK delivery_stops.id | unique |
| signature_file_id | uuid | yes |  | FK files.id |  |
| photo_file_id | uuid | no |  | FK files.id |  |
| otp_verified | boolean | no | false |  |  |
| delivered_at | timestamptz | no |  |  |  |
| latitude | numeric(9,6) | yes |  |  |  |
| longitude | numeric(9,6) | yes |  |  |  |
| evidence_sha256 | char(64) | no |  |  |  |
| client_event_id | uuid | no |  |  | unique |
| submitted_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check proof: `signature_file_id IS NOT NULL OR otp_verified`.

### `delivery_collections`

Money collected by a rider at a stop; becomes a payment (FR-DLV-08).

*Kind:* mutable. *Scope:* assigned. *Requirements:* FR-DLV-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| stop_id | uuid | no |  | FK delivery_stops.id |  |
| trip_id | uuid | no |  | FK delivery_trips.id |  |
| rider_user_id | uuid | no |  | FK users.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| amount | numeric(14,2) | no |  |  | amount >0 |
| method | text | no |  |  | one of CASH, UPI, CHEQUE |
| status | text | no | 'COLLECTED' |  | one of COLLECTED, HANDED_OVER, SETTLED, DISPUTED |
| payment_id | uuid | yes |  | FK payments.id | unique |
| collected_at | timestamptz | no |  |  |  |
| client_event_id | uuid | no |  |  | unique |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (rider_user_id, status); index (trip_id).

### `cash_handovers`

Rider hands collected cash to the warehouse; shortage is flagged, not hidden (FR-DLV-08).

*Kind:* mutable. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| rider_user_id | uuid | no |  | FK users.id |  |
| declared_amount | numeric(14,2) | no |  |  | declared_amount >=0 |
| received_amount | numeric(14,2) | yes |  |  | received_amount >=0 |
| status | text | no | 'PENDING' |  | one of PENDING, CONFIRMED, SHORT |
| confirmed_by | uuid | yes |  | FK users.id |  |
| confirmed_at | timestamptz | yes |  |  |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (warehouse_id, status).

### `cash_handover_collections`

Collections covered by a cash handover; a collection is handed over once.

*Kind:* link. *Scope:* warehouse+assigned. *Requirements:* FR-DLV-08.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| handover_id | uuid | no |  | FK cash_handovers.id |  |
| collection_id | uuid | no |  | PK FK delivery_collections.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (handover_id).

### `rider_earnings`

Rider earning records for the earnings view (FR-DLV-11). Calculation rules are not defined yet (OQ-17).

*Kind:* mutable. *Scope:* assigned. *Requirements:* FR-DLV-11.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| rider_user_id | uuid | no |  | FK users.id |  |
| trip_id | uuid | yes |  | FK delivery_trips.id |  |
| earning_type | text | no |  |  | one of TRIP_FEE, BONUS, DEDUCTION |
| amount | numeric(14,2) | no |  |  | amount >=0 |
| status | text | no | 'ACCRUED' |  | one of ACCRUED, PAID |
| paid_at | timestamptz | yes |  |  |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (rider_user_id, created_at).

## Module returns

### `challan_returns`

Pre-invoice return of delivered goods against a challan. No GST credit note (DEC-011, ADR-0107).

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-RET-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| return_number | text | no |  |  | unique |
| challan_id | uuid | no |  | FK challans.id |  |
| stop_id | uuid | yes |  | FK delivery_stops.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| status | text | no | 'REQUESTED' |  | one of REQUESTED, RECEIVED, INSPECTED, CLOSED, REJECTED |
| reason_code | text | no |  |  | one of DAMAGED, EXPIRED, WRONG_ITEM, QUALITY, SHORT_SHELF_LIFE, NOT_ORDERED, OTHER |
| requested_by | uuid | no |  | FK users.id |  |
| received_by | uuid | yes |  | FK users.id |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (warehouse_id, status); index (shop_id).

### `challan_return_items`

Returned quantity per challan line and batch with the inspection outcome.

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-RET-01, FR-RET-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| challan_return_id | uuid | no |  | FK challan_returns.id |  |
| challan_line_id | uuid | no |  | FK challan_lines.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | no |  | FK stock_batches.id |  |
| quantity | integer | no |  |  | quantity >0 |
| disposition | text | yes |  |  | one of RESTOCK, QUARANTINE, WRITE_OFF, RETURN_TO_SUPPLIER |
| inspection_note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (challan_return_id, challan_line_id).

### `sales_returns`

Post-invoice return that ends in a GST credit note (FR-RET-02). Window defaults to 7 days from delivery (OQ-09).

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-RET-02, FR-RET-03. *Source names collapsed here:* return_requests, invoice_returns.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| return_number | text | no |  |  | unique |
| invoice_id | uuid | no |  | FK invoices.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| warehouse_id | uuid | no |  | FK warehouses.id |  |
| status | text | no | 'REQUESTED' |  | one of REQUESTED, APPROVED, REJECTED, RECEIVED, INSPECTED, CREDITED, CLOSED, CANCELLED |
| reason_code | text | no |  |  | one of DAMAGED, EXPIRED, WRONG_ITEM, QUALITY, SHORT_SHELF_LIFE, NOT_ORDERED, OTHER |
| requested_by | uuid | no |  | FK users.id |  |
| eligible_until | timestamptz | no |  |  |  |
| approved_by | uuid | yes |  | FK users.id |  |
| approved_at | timestamptz | yes |  |  |  |
| rejection_reason | text | yes |  |  |  |
| inspected_by | uuid | yes |  | FK users.id |  |
| note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check reject: `status <> 'REJECTED' OR rejection_reason IS NOT NULL`; index (shop_id, status); index (warehouse_id, status); index (invoice_id).

### `sales_return_items`

Requested, approved, received and accepted quantity per invoice line and batch.

*Kind:* mutable. *Scope:* shop+warehouse. *Requirements:* FR-RET-02, FR-RET-03. *Source names collapsed here:* return_items, invoice_return_items, return_inspections.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| sales_return_id | uuid | no |  | FK sales_returns.id |  |
| invoice_line_id | uuid | no |  | FK invoice_lines.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | yes |  | FK stock_batches.id |  |
| requested_qty | integer | no |  |  | requested_qty >0 |
| approved_qty | integer | yes |  |  | approved_qty >=0 |
| received_qty | integer | yes |  |  | received_qty >=0 |
| accepted_qty | integer | yes |  |  | accepted_qty >=0 |
| disposition | text | yes |  |  | one of RESTOCK, QUARANTINE, WRITE_OFF, RETURN_TO_SUPPLIER |
| inspection_note | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (sales_return_id, invoice_line_id); check flow: `accepted_qty IS NULL OR (received_qty IS NOT NULL AND accepted_qty <= received_qty)`; check approved: `approved_qty IS NULL OR approved_qty <= requested_qty`.

### `credit_notes`

GST credit note against an invoice (FR-RET-04). Immutable; reversals are explicit documents.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-RET-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| credit_note_number | text | no |  |  | unique |
| sales_return_id | uuid | no |  | FK sales_returns.id | unique |
| invoice_id | uuid | no |  | FK invoices.id |  |
| shop_id | uuid | no |  | FK shops.id |  |
| issue_date | date | no |  |  |  |
| is_interstate | boolean | no |  |  |  |
| currency | char(3) | no | 'INR' |  |  |
| taxable_total | numeric(14,2) | no |  |  | taxable_total >=0 |
| cgst_total | numeric(14,2) | no | 0 |  | cgst_total >=0 |
| sgst_total | numeric(14,2) | no | 0 |  | sgst_total >=0 |
| igst_total | numeric(14,2) | no | 0 |  | igst_total >=0 |
| round_off | numeric(14,2) | no | 0 |  |  |
| grand_total | numeric(14,2) | no |  |  | grand_total >=0 |
| reason | text | yes |  |  |  |
| issued_by | uuid | no |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: check total: `grand_total = taxable_total + cgst_total + sgst_total + igst_total + round_off`; check tax_split: `(is_interstate AND cgst_total = 0 AND sgst_total = 0) OR (NOT is_interstate AND igst_total = 0)`; index (shop_id, issue_date desc); index (invoice_id).

### `credit_note_lines`

Credit note lines with split tax, tied to the original invoice line.

*Kind:* append-only. *Scope:* shop+warehouse. *Requirements:* FR-RET-04. *Source names collapsed here:* credit_note_items.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| credit_note_id | uuid | no |  | FK credit_notes.id |  |
| invoice_line_id | uuid | no |  | FK invoice_lines.id |  |
| product_id | uuid | no |  | FK products.id |  |
| batch_id | uuid | yes |  | FK stock_batches.id |  |
| hsn_code | text | no |  |  |  |
| quantity | integer | no |  |  | quantity >0 |
| unit_price | numeric(14,2) | no |  |  | unit_price >=0 |
| taxable_value | numeric(14,2) | no |  |  | taxable_value >=0 |
| cgst_amount | numeric(14,2) | no | 0 |  | cgst_amount >=0 |
| sgst_amount | numeric(14,2) | no | 0 |  | sgst_amount >=0 |
| igst_amount | numeric(14,2) | no | 0 |  | igst_amount >=0 |
| line_total | numeric(14,2) | no |  |  | line_total >=0 |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: unique (credit_note_id, invoice_line_id); check total: `line_total = taxable_value + cgst_amount + sgst_amount + igst_amount`.

## Module comms

### `notifications`

In-app inbox item for one user (FR-COM-01). Visible only to its owner.

*Kind:* mutable. *Scope:* user. *Requirements:* FR-COM-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id |  |
| category | text | no |  |  | one of ORDER, DELIVERY, KYC, CREDIT, PAYMENT, STOCK, SYSTEM, ANNOUNCEMENT, SUPPORT |
| title | text | no |  |  |  |
| body | text | no |  |  |  |
| entity_type | text | yes |  |  |  |
| entity_id | uuid | yes |  |  |  |
| data | jsonb | yes |  |  |  |
| read_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (user_id, created_at desc); index (user_id where read_at IS NULL).

### `notification_preferences`

Per user, category and channel opt-in.

*Kind:* mutable. *Scope:* user. *Requirements:* FR-COM-01, FR-COM-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id |  |
| category | text | no |  |  | one of ORDER, DELIVERY, KYC, CREDIT, PAYMENT, STOCK, SYSTEM, ANNOUNCEMENT, SUPPORT |
| channel | text | no |  |  | one of IN_APP, PUSH, SMS, EMAIL |
| enabled | boolean | no | true |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (user_id, category, channel).

### `notification_deliveries`

Delivery attempts per channel for a notification (FR-COM-02). SMS and email stay disabled until providers exist (OQ-03).

*Kind:* mutable. *Scope:* user. *Requirements:* FR-COM-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| notification_id | uuid | no |  | FK notifications.id |  |
| channel | text | no |  |  | one of IN_APP, PUSH, SMS, EMAIL |
| status | text | no | 'PENDING' |  | one of PENDING, SENT, FAILED, SUPPRESSED |
| provider_ref | text | yes |  |  |  |
| attempts | integer | no | 0 |  | attempts >=0 |
| last_error | text | yes |  |  |  |
| sent_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (status, created_at).

### `push_devices`

Registered devices for push delivery.

*Kind:* mutable. *Scope:* user. *Requirements:* FR-COM-02.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | no |  | FK users.id |  |
| platform | text | no |  |  | one of ANDROID, IOS, WEB |
| token | text | no |  |  | unique; hidden |
| is_active | boolean | no | true |  |  |
| last_seen_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (user_id).

### `support_tickets`

Support ticket raised by a user (FR-COM-03).

*Kind:* mutable. *Scope:* user+shop. *Requirements:* FR-COM-03. *Source names collapsed here:* support_enquiries.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| ticket_number | text | no |  |  | unique |
| requester_user_id | uuid | no |  | FK users.id |  |
| shop_id | uuid | yes |  | FK shops.id |  |
| category | text | no |  |  | one of ORDER, DELIVERY, PAYMENT, KYC, ACCOUNT, TECHNICAL, OTHER |
| subject | text | no |  |  |  |
| status | text | no | 'OPEN' |  | one of OPEN, IN_PROGRESS, WAITING_ON_CUSTOMER, RESOLVED, CLOSED |
| priority | text | no | 'NORMAL' |  | one of LOW, NORMAL, HIGH, URGENT |
| assigned_to | uuid | yes |  | FK users.id |  |
| related_entity_type | text | yes |  |  |  |
| related_entity_id | uuid | yes |  |  |  |
| resolved_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (requester_user_id, created_at desc); index (status, priority); index (assigned_to, status).

### `support_ticket_messages`

Thread of a ticket; internal notes are hidden from the requester.

*Kind:* append-only. *Scope:* user+shop. *Requirements:* FR-COM-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| ticket_id | uuid | no |  | FK support_tickets.id |  |
| author_user_id | uuid | no |  | FK users.id |  |
| body | text | no |  |  |  |
| is_internal | boolean | no | false |  |  |
| file_id | uuid | yes |  | FK files.id |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (ticket_id, created_at).

### `partner_enquiries`

Public partner and contact submissions (FR-PUB-03). Rate limited and spam checked before insert.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-PUB-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| enquiry_type | text | no |  |  | one of PARTNER, CONTACT, OTHER |
| name | text | no |  |  | PII |
| business_name | text | yes |  |  |  |
| email | text | yes |  |  | PII |
| phone | text | yes |  |  | PII |
| message | text | no |  |  |  |
| status | text | no | 'NEW' |  | one of NEW, CONTACTED, CLOSED |
| client_ip_hash | text | yes |  |  |  |
| handled_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check contact: `email IS NOT NULL OR phone IS NOT NULL`; index (status, created_at).

### `announcements`

Announcements by audience role and optional scope (FR-COM-04).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-COM-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| title | text | no |  |  |  |
| body | text | no |  |  |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, PUBLISHED, EXPIRED |
| starts_at | timestamptz | yes |  |  |  |
| ends_at | timestamptz | yes |  |  |  |
| branch_id | uuid | yes |  | FK branches.id |  |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| created_by | uuid | no |  | FK users.id |  |
| published_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: check window: `ends_at IS NULL OR starts_at IS NULL OR ends_at > starts_at`; index (status, starts_at).

### `announcement_audiences`

Roles an announcement is shown to.

*Kind:* link. *Scope:* global. *Requirements:* FR-COM-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| announcement_id | uuid | no |  | PK FK announcements.id |  |
| role_id | uuid | no |  | PK FK roles.id |  |
| created_at | timestamptz | no | now() |  |  |

### `legal_documents`

Versioned terms, privacy, refund policy and FAQ content (FR-PUB-05). One published version per type.

*Kind:* mutable. *Scope:* global. *Requirements:* FR-PUB-05.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| doc_type | text | no |  |  | one of TERMS, PRIVACY, REFUND_POLICY, FAQ |
| doc_version | text | no |  |  |  |
| title | text | no |  |  |  |
| content | text | no |  |  |  |
| effective_from | date | yes |  |  |  |
| status | text | no | 'DRAFT' |  | one of DRAFT, PUBLISHED, ARCHIVED |
| published_by | uuid | yes |  | FK users.id |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: unique (doc_type, doc_version); unique (doc_type where status='PUBLISHED').

### `tracking_tokens`

Unguessable expiring tokens for public status-only delivery tracking (OQ-10 default).

*Kind:* mutable. *Scope:* shop. *Requirements:* FR-PUB-04.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| order_id | uuid | no |  | FK orders.id |  |
| token_hash | text | no |  |  | unique; hidden |
| expires_at | timestamptz | no |  |  |  |
| revoked_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (order_id).

## Module governance

### `audit_logs`

Append-only audit trail written in the same transaction as the change (FR-GOV-01). PII in values is masked before insert.

*Kind:* append-only. *Scope:* warehouse+shop. *Requirements:* FR-GOV-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| actor_user_id | uuid | yes |  | FK users.id |  |
| actor_role | text | yes |  |  | one of SUPER_ADMIN, ADMIN, WAREHOUSE, DELIVERY, SHOPKEEPER |
| action | text | no |  |  |  |
| entity_type | text | no |  |  |  |
| entity_id | uuid | yes |  |  |  |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| shop_id | uuid | yes |  | FK shops.id |  |
| outcome | text | no | 'SUCCESS' |  | one of SUCCESS, DENIED, FAILED |
| before_data | jsonb | yes |  |  |  |
| after_data | jsonb | yes |  |  |  |
| reason | text | yes |  |  |  |
| correlation_id | uuid | yes |  |  |  |
| ip_address | inet | yes |  |  | PII |
| user_agent | text | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (entity_type, entity_id, created_at); index (actor_user_id, created_at); index (warehouse_id, created_at); index (shop_id, created_at); index (action, created_at).

### `security_events`

Authentication and privilege events for the security view (FR-GOV-06).

*Kind:* append-only. *Scope:* global. *Requirements:* FR-GOV-06, FR-IAM-01.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| user_id | uuid | yes |  | FK users.id |  |
| event_type | text | no |  |  | one of LOGIN_SUCCESS, LOGIN_FAILURE, LOCKOUT, TOKEN_REUSE, PASSWORD_CHANGE, PASSWORD_RESET, ROLE_CHANGE, SCOPE_CHANGE, SESSION_REVOKED, OTP_FAILURE |
| ip_address | inet | yes |  |  | PII |
| user_agent | text | yes |  |  |  |
| detail | jsonb | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |

Constraints and indexes: index (user_id, created_at); index (event_type, created_at).

### `export_jobs`

Asynchronous report exports with row limits and expiring files (FR-GOV-03).

*Kind:* mutable. *Scope:* warehouse. *Requirements:* FR-GOV-03.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| requested_by | uuid | no |  | FK users.id |  |
| report_type | text | no |  |  |  |
| parameters | jsonb | no |  |  |  |
| status | text | no | 'QUEUED' |  | one of QUEUED, RUNNING, COMPLETED, FAILED, EXPIRED |
| file_id | uuid | yes |  | FK files.id |  |
| row_count | integer | yes |  |  | row_count >=0 |
| error | text | yes |  |  |  |
| warehouse_id | uuid | yes |  | FK warehouses.id |  |
| expires_at | timestamptz | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (requested_by, created_at desc); index (status).

### `job_runs`

Background job execution log for the health view (FR-GOV-06).

*Kind:* mutable. *Scope:* global. *Requirements:* FR-GOV-06.

| Column | Type | Null | Default | Key | Rules |
|---|---|---|---|---|---|
| id | uuid | no | gen_random_uuid() | PK |  |
| job_name | text | no |  |  |  |
| status | text | no |  |  | one of QUEUED, RUNNING, COMPLETED, FAILED, EXPIRED |
| started_at | timestamptz | no | now() |  |  |
| finished_at | timestamptz | yes |  |  |  |
| detail | jsonb | yes |  |  |  |
| created_at | timestamptz | no | now() |  |  |
| updated_at | timestamptz | no | now() |  |  |
| version | integer | no | 1 |  |  |

Constraints and indexes: index (job_name, started_at desc).
