"""Schema spec part A: reference, identity, platform, onboarding, credit."""
from ddl_dsl import T, enum, module

enum("role_code", "SUPER_ADMIN ADMIN WAREHOUSE DELIVERY SHOPKEEPER")
enum("active_status", "ACTIVE INACTIVE")
enum("user_status", "INVITED ACTIVE SUSPENDED DEACTIVATED")
enum("scope_rule", "ALL ASSIGNED_SCOPE OWN_SHOP SELF ASSIGNED_ONLY PUBLIC_SUBSET")
enum("kyc_status", "DRAFT SUBMITTED UNDER_REVIEW VERIFIED REJECTED ON_HOLD")
enum("doc_review", "PENDING ACCEPTED REJECTED")
enum("address_type", "REGISTERED BILLING DELIVERY")

# ---------------------------------------------------------------------------------------------- reference / organisation
module("organisation")
T("tax_rates", "mut", "Effective-dated GST rate slabs (FR-FIN-10). A product points at a slab; history is kept by effective dates.", [
    "code:text! u", "name:text!", "rate:rate! >=0 #Total GST percent, e.g. 12.00", "effective_from:date!", "effective_to:date",
], fr="FR-FIN-10", alias="gst_tax_slabs,tax_slabs", checks=["dates|effective_to IS NULL OR effective_to > effective_from",
                                                              "rate_max|rate <= 100"], gql="TaxRate")
T("organizations", "mut", "The single company profile (OQ-11 default: one organisation). Public fields feed the marketing pages.", [
    "legal_name:text!", "trade_name:text", "pan:text pii", "drug_licence_no:text", "email:text", "phone:text", "website:text",
    "address_line1:text", "address_line2:text", "city:text", "state_code:text", "pincode:text", "logo_storage_key:text",
], fr="FR-GOV-05,FR-PUB-01", raw=["CREATE UNIQUE INDEX uq_organizations_single_row ON organizations ((true));"], alias="organization_profile",
  gql="Organization")
T("branches", "mut", "Operating branches of the organisation. Governance scope level above warehouses (DEC-004: no districts).", [
    "organization_id:uuid! ->organizations", "code:text! u", "name:text!", "status:text!='ACTIVE' @active_status", "phone:text",
    "address_line1:text", "city:text", "state_code:text", "pincode:text",
], fr="FR-GOV-05,FR-INV-01", alias="organization_branches", scope="branch", gql="Branch")
T("gst_registrations", "mut", "Seller GST registrations (one per state of operation). Warehouses issue invoices under one of them.", [
    "gstin:text! u", "state_code:text! #2-digit GST state code", "legal_name:text!", "address:json", "is_active:bool!=true",
], fr="FR-FIN-01,FR-FIN-10", checks=["gstin_fmt|gstin ~ '^[0-9]{2}[A-Z0-9]{13}$'", "state_fmt|state_code ~ '^[0-9]{2}$'"], gql="GstRegistration")
T("warehouses", "mut", "Stock-holding locations. Authoritative scope unit for WAREHOUSE users and stock (DEC-004).", [
    "branch_id:uuid! ->branches", "gst_registration_id:uuid! ->gst_registrations", "code:text! u", "name:text!",
    "status:text!='ACTIVE' @wh_status", "state_code:text! #place of supply origin", "pincode:text", "address_line1:text", "city:text",
    "phone:text", "timezone:text!='Asia/Kolkata'",
], fr="FR-INV-01", scope="warehouse", gql="Warehouse", children=[("zones", "warehouse_zones", "warehouse_id")])
T("warehouse_zones", "mut", "Named areas inside a warehouse (ambient, cold, quarantine, dispatch, returns).", [
    "warehouse_id:uuid! ->>warehouses", "code:text!", "name:text!", "zone_type:text! @zone_type",
], fr="FR-INV-01", uniques=["warehouse_id, code"], scope="warehouse", gql="WarehouseZone")
T("warehouse_bins", "mut", "Pick locations. V1 keeps bins as master data only; stock balances are per warehouse and batch (assumption A2).", [
    "warehouse_id:uuid! ->>warehouses", "zone_id:uuid! ->warehouse_zones", "code:text!", "status:text!='ACTIVE' @active_status",
], fr="FR-INV-01", uniques=["warehouse_id, code"], scope="warehouse")
T("warehouse_policies", "mut", "Per-warehouse operating rules read by services (reservation timeout, near-expiry window, dispatch shelf life).", [
    "warehouse_id:uuid! ->>warehouses u", "reservation_timeout_minutes:int!=30 >0 #PROPOSED default; FR-INV-04 names a timeout without a value",
    "near_expiry_days:int!=90 >=0 #FR-INV-06 default 90", "min_receipt_shelf_life_days:int!=90 >=0 #FR-PRC-03 default 90; ADMIN override with reason",
    "allow_partial_fulfilment:bool!=true #PROPOSED",
], fr="FR-INV-01,FR-INV-04,FR-INV-06", scope="warehouse", gql="WarehousePolicy")
T("service_area_pincodes", "link", "Pincodes served by a warehouse; a pincode has one serving warehouse in V1 (assumption A3).", [
    "pincode:text!", "warehouse_id:uuid! ->>warehouses",
], fr="FR-INV-01,FR-ONB-02", pk=("pincode",), checks=["pin_fmt|pincode ~ '^[0-9]{6}$'"], scope="warehouse", alias="service_areas")

# ---------------------------------------------------------------------------------------------- identity
module("identity")
enum("wh_status", "ACTIVE INACTIVE CLOSED")
enum("zone_type", "AMBIENT COLD CONTROLLED QUARANTINE DISPATCH RETURNS")
T("roles", "mut", "The five fixed roles (DEC-003). Sub-roles are permission_groups.", [
    "code:text! u @role_code", "name:text!", "description:text",
], fr="FR-IAM-06", gql="Role")
T("permissions", "mut", "Permission catalogue generated from the Phase 1 capability matrix (read and write per capability).", [
    "code:text! u", "capability_id:text! #CAP-nn from role-permission-matrix.csv", "access:text! @perm_access", "description:text",
], fr="FR-IAM-06,FR-IAM-10", gql="Permission")
enum("perm_access", "READ WRITE")
T("role_permissions", "link", "Permissions granted to a role with the scope rule the policy layer must apply.", [
    "role_id:uuid! ->>roles", "permission_id:uuid! ->>permissions", "scope_rule:text! @scope_rule",
], fr="FR-IAM-06", pk=("role_id", "permission_id"), indexes=["permission_id"])
T("permission_groups", "mut", "Sub-roles: named bundles of permissions that narrow or extend inside one role (OQ-13 pending names).", [
    "role_id:uuid! ->roles", "code:text!", "name:text!", "description:text",
], fr="FR-IAM-06", uniques=["role_id, code"], gql="PermissionGroup")
T("permission_group_permissions", "link", "Permissions inside a permission group.", [
    "group_id:uuid! ->>permission_groups", "permission_id:uuid! ->>permissions", "scope_rule:text! @scope_rule",
], fr="FR-IAM-06", pk=("group_id", "permission_id"), indexes=["permission_id"])
T("users", "mut", "People who sign in: staff, chemist users and riders. Exactly one role each.", [
    "role_id:uuid! ->roles", "email:text pii", "phone:text pii", "password_hash:text secret #Argon2id", "display_name:text! pii",
    "status:text!='INVITED' @user_status", "failed_login_count:int!=0 >=0", "locked_until:ts", "last_login_at:ts",
    "locale:text!='en' @locale", "must_change_password:bool!=false",
], fr="FR-IAM-01,FR-IAM-05,FR-IAM-08", checks=["contact|email IS NOT NULL OR phone IS NOT NULL"],
  uniques=["lower(email) where email IS NOT NULL", "phone where phone IS NOT NULL"], indexes=["role_id, status"], alias="shopkeeper_profiles(identity part),warehouse_users",
  gql="User")
enum("locale", "en bn")
T("user_permission_groups", "link", "Permission groups assigned to a user (must belong to the user's role; enforced by service).", [
    "user_id:uuid! ->>users", "group_id:uuid! ->>permission_groups",
], fr="FR-IAM-06", pk=("user_id", "group_id"), indexes=["group_id"])
T("user_scope_assignments", "mut", "Warehouse and branch scope per staff user (FR-IAM-07). Backend filters every query by these rows.", [
    "user_id:uuid! ->>users", "scope_type:text! @scope_type", "branch_id:uuid ->branches", "warehouse_id:uuid ->warehouses",
    "is_active:bool!=true", "assigned_by:uuid ->users",
], fr="FR-IAM-07,FR-INV-11", checks=["one_target|(scope_type='BRANCH' AND branch_id IS NOT NULL AND warehouse_id IS NULL) OR "
                                    "(scope_type='WAREHOUSE' AND warehouse_id IS NOT NULL AND branch_id IS NULL)"],
  uniques=["user_id, scope_type, coalesce(branch_id, warehouse_id) where is_active"], scope="user",
  alias="warehouse_staff,warehouse_staff_assignments", gql="UserScopeAssignment")
enum("scope_type", "BRANCH WAREHOUSE")
T("user_sessions", "mut", "One row per refresh token. A rotated token that is presented again revokes the whole family (ADR-0112).", [
    "user_id:uuid! ->users", "family_id:uuid! ix", "refresh_token_hash:text! u secret", "status:text!='ACTIVE' @session_status",
    "device_label:text", "ip_address:inet pii", "user_agent:text", "issued_at:ts!=now()", "expires_at:ts!", "rotated_from_id:uuid ->user_sessions",
    "revoked_at:ts", "revoked_reason:text",
], fr="FR-IAM-01,FR-IAM-04", checks=["expiry|expires_at > issued_at"], indexes=["user_id, status"], scope="user", alias="refresh_sessions", gql="Session")
enum("session_status", "ACTIVE ROTATED REVOKED EXPIRED")
T("otp_challenges", "mut", "Single-use one-time passcodes, stored hashed and rate limited (FR-IAM-02, FR-IAM-03).", [
    "user_id:uuid ->users", "purpose:text! @otp_purpose", "destination_hash:text! secret", "code_hash:text! secret", "attempts:int!=0 >=0",
    "max_attempts:int!=5 >0", "expires_at:ts!", "consumed_at:ts", "ip_address:inet pii",
], fr="FR-IAM-02,FR-IAM-03", indexes=["destination_hash, purpose, created_at"], alias="otp_tokens,otp_verifications")
enum("otp_purpose", "LOGIN REGISTER PASSWORD_RESET DELIVERY_VERIFICATION")
T("user_preferences", "mut", "Per-user display and notification preferences.", [
    "user_id:uuid! ->>users", "theme:text!='system' @theme", "settings:json!='{}'::jsonb",
], fr="FR-IAM-08", pk=("user_id",), scope="user", gql="UserPreferences")
enum("theme", "light dark system")

# ---------------------------------------------------------------------------------------------- platform
module("platform")
enum("file_purpose", "KYC_DOCUMENT RIDER_DOCUMENT POD_PHOTO POD_SIGNATURE SUPPLIER_INVOICE IMPORT EXPORT ATTACHMENT")
enum("scan_status", "PENDING_SCAN CLEAN QUARANTINED REJECTED")
T("files", "mut", "Metadata for private object storage (ADR-0111). Bytes never live in PostgreSQL; access is by signed URL after a policy check.", [
    "storage_key:text! u secret", "display_name:text", "content_type:text!", "size_bytes:bigint! >0", "sha256:sha!",
    "purpose:text! @file_purpose", "scan_status:text!='PENDING_SCAN' @scan_status", "uploaded_by:uuid ->users", "owner_shop_id:uuid",
], fr="FR-ONB-02,FR-DLV-06,FR-PRC-04", alias="document_files", indexes=["purpose, scan_status", "sha256"], gql="FileRef")
T("idempotency_keys", "mut", "Replay protection for retried mutations (ADR-0106, NFR-DAT-05). Response is stored for at least 24 hours.", [
    "actor_user_id:uuid! ->users", "operation:text!", "idempotency_key:text!", "request_hash:text!", "status:text!='IN_PROGRESS' @idem_status",
    "response:json", "expires_at:ts!",
], fr="FR-ORD-05,FR-FIN-03", checks=["key_len|char_length(idempotency_key) BETWEEN 8 AND 128"],
  uniques=["actor_user_id, operation, idempotency_key"], indexes=["expires_at"])
enum("idem_status", "IN_PROGRESS COMPLETED FAILED")
T("outbox_events", "mut", "Transactional outbox (ADR-0113): events are committed with the business change and published by a worker.", [
    "aggregate_type:text!", "aggregate_id:uuid!", "event_type:text!", "event_version:int!=1 >0", "payload:json!", "correlation_id:uuid",
    "status:text!='PENDING' @outbox_status", "attempts:int!=0 >=0", "next_attempt_at:ts!=now()", "published_at:ts", "last_error:text",
], fr="FR-COM-02", indexes=["status, next_attempt_at", "aggregate_type, aggregate_id"])
enum("outbox_status", "PENDING PUBLISHED FAILED DEAD")
enum("doc_type", "ORDER INVOICE CREDIT_NOTE CHALLAN PURCHASE_ORDER GRN PAYMENT RETURN TRANSFER ADJUSTMENT AUDIT TICKET TRIP SHOP")
T("number_series", "mut", "Gapless document numbering per type, warehouse (optional) and financial year (OQ-15 default). Locked in the issuing transaction.", [
    "document_type:text! @doc_type", "warehouse_id:uuid ->warehouses", "financial_year:text!", "prefix:text!", "last_value:bigint!=0 >=0",
    "padding:int!=6 >0",
], fr="FR-FIN-01,FR-FIN-02", checks=["fy|financial_year ~ '^[0-9]{4}-[0-9]{2}$'"],
  raw=["CREATE UNIQUE INDEX uq_number_series_scope ON number_series (document_type, coalesce(warehouse_id, '00000000-0000-0000-0000-000000000000'::uuid), financial_year);"])
T("system_settings", "mut", "Typed configuration read by services: thresholds (OQ-06), client config flags, SLA values. Changes are audited.", [
    "key:text! u", "value:json!", "value_type:text! @setting_type", "description:text", "is_public:bool!=false #exposed to unauthenticated client config",
    "updated_by:uuid ->users",
], fr="FR-GOV-04,FR-COM-05,FR-FIN-10", gql="SystemSetting")
enum("setting_type", "STRING INT DECIMAL BOOL JSON")
T("import_jobs", "mut", "Bulk import runs (supplier purchases, products, opening stock) with row-level errors (FR-PRC-04).", [
    "import_type:text! @import_type", "file_id:uuid! ->files", "status:text!='QUEUED' @job_status", "total_rows:int!=0 >=0",
    "success_rows:int!=0 >=0", "error_rows:int!=0 >=0", "errors:json", "warehouse_id:uuid ->warehouses", "requested_by:uuid! ->users",
], fr="FR-PRC-04,FR-GOV-07", scope="warehouse", gql="ImportJob")
enum("import_type", "SUPPLIER_PURCHASE PRODUCT OPENING_STOCK")
enum("job_status", "QUEUED RUNNING COMPLETED FAILED EXPIRED")

# ---------------------------------------------------------------------------------------------- onboarding
module("onboarding")
T("shops", "mut", "A chemist business (the tenant of the SHOPKEEPER role). KYC status gates trade access; credit is separate (DEC-012).", [
    "code:text! u", "legal_name:text! pii", "trade_name:text", "owner_user_id:uuid! ->users", "kyc_status:text!='DRAFT' @kyc_status",
    "status:text!='ACTIVE' @shop_status", "gstin:text pii", "pan:text pii", "phone:text pii", "email:text pii", "home_warehouse_id:uuid ->warehouses",
    "trade_hold:bool!=false #licence/KYC hold set by policy job", "trade_hold_reason:text", "verified_at:ts", "verified_by:uuid ->users",
], fr="FR-ONB-01,FR-ONB-02,FR-ONB-05", scope="shop", alias="retailers,retailer_profiles,shopkeeper_profiles", gql="Shop",
  indexes=["kyc_status", "home_warehouse_id"], children=[("licences", "shop_licences", "shop_id"), ("addresses", "shop_addresses", "shop_id")])
enum("shop_status", "ACTIVE SUSPENDED CLOSED")
T("shop_members", "mut", "Users who act for a shop. Exactly one OWNER per shop; staff are managed by the owner (FR-IAM-09).", [
    "shop_id:uuid! ->>shops", "user_id:uuid! ->users", "member_role:text! @member_role", "status:text!='ACTIVE' @member_status",
], fr="FR-IAM-09", pk=("shop_id", "user_id"), uniques=["shop_id where member_role='OWNER' AND status='ACTIVE'"], indexes=["user_id"], scope="shop",
  gql="ShopMember")
enum("member_role", "OWNER STAFF")
enum("member_status", "INVITED ACTIVE REMOVED")
T("shop_licences", "mut", "Licences and registrations with expiry (drives the licence-expiry hold, OQ-05).", [
    "shop_id:uuid! ->shops", "licence_type:text! @licence_type", "licence_no:text! pii", "issued_on:date", "valid_until:date", "file_id:uuid ->files",
    "is_primary:bool!=false", "verification_status:text!='PENDING' @doc_review",
], fr="FR-ONB-02,FR-ONB-05", uniques=["shop_id, licence_type, licence_no"], indexes=["valid_until"], scope="shop", gql="ShopLicence")
enum("licence_type", "DRUG_LICENCE_RETAIL GST_CERTIFICATE PAN OWNER_ID_PROOF SHOP_PHOTO OTHER")
T("shop_addresses", "mut", "Billing and delivery addresses. A new delivery address needs first-use confirmation (OQ-05 default).", [
    "shop_id:uuid! ->shops", "address_type:text! @address_type", "line1:text! pii", "line2:text pii", "landmark:text", "city:text!", "state_code:text!",
    "pincode:text!", "latitude:geo", "longitude:geo", "is_default:bool!=false", "status:text!='PENDING_CONFIRMATION' @addr_status", "confirmed_at:ts",
], fr="FR-ONB-02,FR-ONB-07", checks=["pin|pincode ~ '^[0-9]{6}$'"], uniques=["shop_id, address_type where is_default"], scope="shop",
  alias="shopkeeper_addresses", gql="ShopAddress")
enum("addr_status", "PENDING_CONFIRMATION CONFIRMED INACTIVE")
T("kyc_cases", "mut", "One verification attempt. Resubmission opens a new attempt (FR-ONB-03). Reviewer must not be the shop owner (AZ-10).", [
    "shop_id:uuid! ->shops", "attempt_no:int!=1 >0", "status:text!='DRAFT' @kyc_status", "onboarding_step:int!=1 >0", "draft_data:json",
    "submitted_at:ts", "reviewer_user_id:uuid ->users", "decided_at:ts", "decision_reason:text",
], fr="FR-ONB-03,FR-ONB-04", uniques=["shop_id, attempt_no", "shop_id where status IN ('DRAFT','SUBMITTED','UNDER_REVIEW')"], indexes=["status, submitted_at"],
  scope="shop", alias="shopkeeper_verifications,retailer_kyc", gql="KycCase")
T("kyc_case_documents", "mut", "Documents attached to a KYC attempt with a per-document review.", [
    "kyc_case_id:uuid! ->>kyc_cases", "file_id:uuid! ->files", "document_type:text! @licence_type", "review_status:text!='PENDING' @doc_review", "review_note:text",
], fr="FR-ONB-02,FR-ONB-04", uniques=["kyc_case_id, file_id"], scope="shop", alias="retailer_kyc_documents,shopkeeper_documents", gql="KycDocument")
T("kyc_case_events", "imm", "State transitions of a KYC attempt (who, when, why).", [
    "kyc_case_id:uuid! ->kyc_cases", "from_status:text @kyc_status", "to_status:text! @kyc_status", "actor_user_id:uuid! ->users", "reason:text",
], fr="FR-ONB-04", indexes=["kyc_case_id, created_at"], scope="shop")
T("shop_profile_change_requests", "mut", "Post-verification changes to licence, GST, legal name or address that need approval (FR-ONB-07).", [
    "shop_id:uuid! ->shops", "change_group:text! @change_group", "proposed:json!", "status:text!='PENDING' @decision_status", "requested_by:uuid! ->users",
    "reviewed_by:uuid ->users", "reviewed_at:ts", "decision_reason:text",
], fr="FR-ONB-07", indexes=["status, created_at"], scope="shop", gql="ShopProfileChangeRequest")
enum("change_group", "LICENCE GST ADDRESS LEGAL_NAME")
enum("decision_status", "PENDING APPROVED REJECTED")
T("rider_profiles", "mut", "Delivery rider onboarding data and duty state (FR-ONB-06). Unverified riders cannot be assigned (AZ-09).", [
    "user_id:uuid! ->users u", "home_warehouse_id:uuid ->warehouses", "vehicle_type:text! @vehicle_type", "vehicle_number:text pii", "driving_licence_no:text pii",
    "verification_status:text!='DRAFT' @rider_verification", "is_on_duty:bool!=false", "duty_changed_at:ts", "verified_by:uuid ->users", "verified_at:ts",
    "decision_reason:text",
], fr="FR-ONB-06,FR-DLV-02", scope="warehouse", alias="delivery_profiles", indexes=["home_warehouse_id, verification_status"], gql="RiderProfile")
enum("vehicle_type", "BICYCLE BIKE SCOOTER VAN OTHER")
enum("rider_verification", "DRAFT SUBMITTED VERIFIED REJECTED SUSPENDED")
T("rider_documents", "mut", "Documents for rider verification.", [
    "rider_profile_id:uuid! ->>rider_profiles", "file_id:uuid! ->files", "document_type:text! @rider_doc_type", "review_status:text!='PENDING' @doc_review",
], fr="FR-ONB-06", uniques=["rider_profile_id, file_id"], scope="warehouse")
enum("rider_doc_type", "DRIVING_LICENCE ID_PROOF VEHICLE_REGISTRATION PHOTO OTHER")

# ---------------------------------------------------------------------------------------------- credit
module("credit")
enum("credit_app_status", "SUBMITTED UNDER_REVIEW APPROVED REJECTED WITHDRAWN")
T("credit_applications", "mut", "Request for a credit limit (FR-CRD-01). Independent from KYC.", [
    "shop_id:uuid! ->shops", "requested_limit:money! >0", "requested_terms_days:int! >=0", "status:text!='SUBMITTED' @credit_app_status", "submitted_by:uuid! ->users",
    "decided_by:uuid ->users", "second_approver_id:uuid ->users #dual control above the threshold setting (OQ-06)", "approved_limit:money >=0",
    "approved_terms_days:int >=0", "decided_at:ts", "decision_note:text",
], fr="FR-CRD-01,FR-CRD-02", checks=["dual|second_approver_id IS NULL OR (second_approver_id <> decided_by AND second_approver_id <> submitted_by)",
                                    "decided|status NOT IN ('APPROVED','REJECTED') OR decided_by IS NOT NULL",
                                    "approved|status <> 'APPROVED' OR approved_limit IS NOT NULL"],
  indexes=["shop_id, status", "status, created_at"], scope="shop", alias="credit_requests,shopkeeper_credit_reviews", gql="CreditApplication")
T("credit_terms", "imm", "Effective-dated approved credit terms. A change is a new row; current terms are the latest effective_from not in the future.", [
    "shop_id:uuid! ->shops", "application_id:uuid ->credit_applications", "credit_limit:money! >=0", "payment_terms_days:int! >=0", "effective_from:ts!=now()",
    "approved_by:uuid! ->users", "second_approved_by:uuid ->users", "reason:text",
], fr="FR-CRD-02,FR-CRD-04", indexes=["shop_id, effective_from desc"], scope="shop", alias="credit_limits", gql="CreditTerms")
T("credit_holds", "mut", "Manual or automatic blocks on credit purchases (overdue, licence, manual).", [
    "shop_id:uuid! ->shops", "hold_type:text! @hold_type", "reason:text!", "placed_by:uuid ->users", "placed_at:ts!=now()", "released_by:uuid ->users", "released_at:ts",
], fr="FR-CRD-03", uniques=["shop_id, hold_type where released_at IS NULL"], scope="shop", gql="CreditHold")
enum("hold_type", "MANUAL OVERDUE LICENCE KYC")
T("credit_accounts", "mut", "Lock target and running exposure per shop. Orders lock this row so parallel orders cannot exceed the limit (ADR-0110).", [
    "shop_id:uuid! ->shops", "outstanding_balance:money!=0 #sum of ledger (invoices minus payments and credit notes)",
    "reserved_amount:money!=0 >=0 #value of open orders not yet invoiced",
], fr="FR-CRD-03,FR-CRD-04", pk=("shop_id",), scope="shop", alias="advance_balances", gql="CreditAccount")
