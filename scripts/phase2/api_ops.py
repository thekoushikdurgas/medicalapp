"""Operation catalogue source (Phase 2). One row per GraphQL operation.

OP(name, kind, module, frs, args, out, ...)
  kind   Q query, M mutation, S subscription
  args   GraphQL argument list without parentheses ("" for none). `idem='REQUIRED'` appends `idempotencyKey: String!`.
  out    GraphQL return type. For `lst=True` give the element type name; a Connection type with pagination is generated.
  roles  override of the roles derived from the Phase 1 capability matrix (FR -> capability -> role cells)
  public allow-list operation without authentication
  idem   REQUIRED (client key), NATURAL (natural unique key makes retry safe), NA
  origin API00 (name exists in API-00), P1 (a NEW: operation named in the Phase 1 requirements), P2 (added in Phase 2 to close a requirement gap)
"""
from __future__ import annotations

OPS: list[dict] = []


def OP(name, kind, module, frs, args, out, *, lst=False, roles=None, public=False, idem="NA", writes="", errors="", desc="",
       filters="", order="", audit=None, origin="P1", tx="", scope="", events=""):
    OPS.append(dict(name=name, kind=kind, module=module, frs=frs, args=args, out=out, lst=lst, roles=roles, public=public, idem=idem,
                    writes=writes, errors=errors, desc=desc, filters=filters, order=order, audit=audit, origin=origin, tx=tx, scope=scope,
                    events=events))


# ======================================================================= identity
OP("loginWithCredentials", "M", "identity", "FR-IAM-01", "identifier: String!, password: String!, deviceLabel: String", "AuthPayload!", idem="SAFE_REPEAT", public=True, origin="API00",
   writes="user_sessions,users,security_events", errors="INVALID_CREDENTIALS,ACCOUNT_LOCKED,ACCOUNT_SUSPENDED,RATE_LIMITED",
   desc="Password sign-in. Generic error for unknown identifier or wrong password; counts failures and locks per settings.", tx="Verify, update counters, create session, write security event")
OP("verifyOtp", "M", "identity", "FR-IAM-02", "challengeId: ID!, code: String!", "AuthPayload!", idem="NATURAL", public=True, origin="API00",
   writes="otp_challenges,users,user_sessions,security_events", errors="OTP_INVALID,OTP_EXPIRED,OTP_RATE_LIMITED,ACCOUNT_LOCKED",
   desc="Completes an OTP challenge (registration, login second factor). Single use.", tx="Lock challenge row, count attempt, consume, create session if purpose requires")
OP("refreshAccessToken", "M", "identity", "FR-IAM-01", "refreshToken: String!", "AuthPayload!", idem="PROTOCOL", public=True, origin="API00",
   writes="user_sessions,security_events", errors="TOKEN_REUSED,SESSION_REVOKED,UNAUTHENTICATED",
   desc="Rotates the refresh token. Presenting a rotated token revokes the whole session family.", tx="Lock session row, rotate, revoke family on reuse", events="TokenReuseDetected")
OP("requestPasswordReset", "M", "identity", "FR-IAM-03", "identifier: String!", "Boolean!", public=True, idem="NATURAL", writes="otp_challenges,security_events",
   errors="RATE_LIMITED", desc="Always returns true so identifiers cannot be enumerated. Sends a single-use token valid for 30 minutes.")
OP("completePasswordReset", "M", "identity", "FR-IAM-03", "token: String!, newPassword: String!", "Boolean!", public=True, idem="NATURAL",
   writes="users,otp_challenges,user_sessions,security_events", errors="OTP_INVALID,OTP_EXPIRED,PASSWORD_POLICY_VIOLATION",
   desc="Sets a new password, revokes all sessions of the user.")
OP("activeSessions", "Q", "identity", "FR-IAM-04", "", "[Session!]!", origin="API00", scope="own sessions", desc="Sessions of the caller (SUPER_ADMIN may read any user's via userId).")
OP("revokeSession", "M", "identity", "FR-IAM-04", "sessionId: ID!", "Boolean!", origin="API00", idem="NATURAL", writes="user_sessions,security_events",
   errors="NOT_FOUND", desc="Revokes a session; refresh token stops working immediately.", events="")
OP("users", "Q", "identity", "FR-IAM-05", "", "User", lst=True, origin="API00", filters="ids,search,statuses,warehouseId", order="displayName asc",
   desc="Staff user list within the caller's scope.")
OP("createUser", "M", "identity", "FR-IAM-05", "input: CreateUserInput!", "User!", idem="REQUIRED", origin="API00", writes="users,user_scope_assignments,user_permission_groups,audit_logs,outbox_events,idempotency_keys",
   errors="DUPLICATE,SEPARATION_OF_DUTIES,SCOPE_VIOLATION", desc="ADMIN may create WAREHOUSE and DELIVERY users only; SUPER_ADMIN any role.", events="UserCreated")
OP("updateUser", "M", "identity", "FR-IAM-05", "id: ID!, input: UpdateUserInput!", "User!", idem="VERSIONED", writes="users,audit_logs", errors="VERSION_CONFLICT,SELF_ACTION_FORBIDDEN,SCOPE_VIOLATION",
   desc="Optimistic concurrency via input.expectedVersion. Role changes need SUPER_ADMIN and are never self-applied.")
OP("deactivateUser", "M", "identity", "FR-IAM-05", "id: ID!, reason: String!", "User!", idem="NATURAL", writes="users,user_sessions,audit_logs,outbox_events",
   errors="SELF_ACTION_FORBIDDEN,SCOPE_VIOLATION", desc="Deactivates and revokes all sessions.", events="UserDeactivated")
OP("rolesWithPermissions", "Q", "identity", "FR-IAM-06", "", "[RoleWithPermissions!]!", origin="API00", desc="Roles, groups and granted permissions.")
OP("updateRolePermissions", "M", "identity", "FR-IAM-06", "roleId: ID!, grants: [PermissionGrantInput!]!, reason: String!", "RoleWithPermissions!", idem="NATURAL", origin="API00",
   writes="role_permissions,audit_logs,outbox_events", errors="FORBIDDEN,SELF_ACTION_FORBIDDEN", desc="Replaces the grants of a role. SUPER_ADMIN cannot remove own SUPER_ADMIN capabilities (AZ-07).",
   events="RolePermissionsChanged")
OP("assignUserScope", "M", "identity", "FR-IAM-07", "userId: ID!, scopes: [ScopeAssignmentInput!]!", "[UserScopeAssignment!]!", idem="NATURAL", writes="user_scope_assignments,audit_logs,outbox_events",
   errors="SCOPE_VIOLATION,SELF_ACTION_FORBIDDEN", desc="Sets warehouse and branch scope of a staff user. ADMIN can only assign scope inside their own.", events="UserScopeChanged")
OP("warehouses", "Q", "identity", "FR-IAM-07,FR-INV-01", "", "Warehouse", lst=True, origin="API00", filters="ids,search,statuses", order="name asc", scope="assigned warehouses",
   desc="Warehouses visible to the caller.")
OP("updateMyProfile", "M", "identity", "FR-IAM-08", "input: UpdateMyProfileInput!", "User!", idem="VERSIONED", writes="users,audit_logs", errors="VERSION_CONFLICT,DUPLICATE", desc="Name, phone, email, locale of the caller.")
OP("changeMyPassword", "M", "identity", "FR-IAM-08", "currentPassword: String!, newPassword: String!", "Boolean!", idem="NATURAL", writes="users,user_sessions,security_events",
   errors="INVALID_CREDENTIALS,PASSWORD_POLICY_VIOLATION", desc="Revokes other sessions on success.")
OP("updateMyPreferences", "M", "identity", "FR-IAM-08", "theme: Theme, settings: JSON", "UserPreferences!", idem="NATURAL", writes="user_preferences", desc="Display preferences.")
OP("shopTeamMembers", "Q", "identity", "FR-IAM-09", "", "[ShopMember!]!", origin="API00", scope="own shop", desc="Members of the caller's shop.")
OP("inviteShopMember", "M", "identity", "FR-IAM-09", "input: InviteShopMemberInput!", "ShopMember!", idem="REQUIRED", writes="users,shop_members,otp_challenges,audit_logs,outbox_events,idempotency_keys",
   errors="DUPLICATE,FORBIDDEN", desc="Only the shop OWNER may invite staff. Staff cannot edit KYC or credit data (AZ-03).", events="UserCreated")
OP("removeShopMember", "M", "identity", "FR-IAM-09", "userId: ID!", "Boolean!", idem="NATURAL", writes="shop_members,user_sessions,audit_logs",
   errors="FORBIDDEN,SELF_ACTION_FORBIDDEN", desc="Owner removes a staff member and revokes their sessions.")
OP("permissionCatalogue", "Q", "identity", "FR-IAM-10", "", "PermissionCatalogue!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER"],
   desc="The caller's role, effective permissions, scopes and shop. Clients use it to hide unavailable actions; the backend still enforces every call.")

# ======================================================================= onboarding
OP("registerChemist", "M", "onboarding", "FR-ONB-01", "input: RegisterChemistInput!", "RegistrationPayload!", public=True, idem="NATURAL",
   writes="users,shops,shop_members,kyc_cases,otp_challenges,audit_logs,outbox_events", errors="DUPLICATE,RATE_LIMITED,VALIDATION_FAILED",
   desc="Creates owner user and DRAFT shop, sends OTP. Does not grant trade access. Public, so there is no actor for an idempotency key: a retry with the same phone and the same request returns the existing unverified registration and re-sends the OTP (within OTP rate limits); a different request for a taken phone returns DUPLICATE.", events="ShopRegistered")
OP("saveOnboardingStep", "M", "onboarding", "FR-ONB-02", "input: OnboardingStepInput!", "KycCase!", idem="NATURAL", writes="shops,shop_licences,shop_addresses,kyc_cases",
   errors="VALIDATION_FAILED,INVALID_STATE_TRANSITION,VERSION_CONFLICT", desc="Saves a wizard step while the case is DRAFT or RESUBMISSION.")
OP("uploadOnboardingDocument", "M", "onboarding", "FR-ONB-02", "kycCaseId: ID!, documentType: LicenceType!, contentType: String!, sizeBytes: Int!, sha256: String!", "UploadTarget!", idem="REQUIRED",
   writes="files,kyc_case_documents,idempotency_keys,audit_logs", errors="FILE_REJECTED,FILE_TOO_LARGE,INVALID_STATE_TRANSITION",
   desc="Creates a file record in PENDING_SCAN and returns a short-lived REST upload target (ADR-0111). The document is reviewable only after the scan is CLEAN.")
OP("submitOnboarding", "M", "onboarding", "FR-ONB-03", "kycCaseId: ID!", "KycCase!", idem="NATURAL", writes="kyc_cases,kyc_case_events,shops,audit_logs,outbox_events",
   errors="VALIDATION_FAILED,INVALID_STATE_TRANSITION,FILE_NOT_CLEAN", desc="Checks required fields and clean documents, then SUBMITTED.", events="KycSubmitted")
OP("retailers", "Q", "onboarding", "FR-ONB-04", "", "Shop", roles=["SUPER_ADMIN", "ADMIN"], lst=True, origin="API00", filters="ids,search,statuses (kyc_status),warehouseId", order="submitted/created ascending for queue",
   desc="KYC queue and shop directory within the caller's scope.")
OP("reviewRetailerKyc", "M", "onboarding", "FR-ONB-04", "input: ReviewKycInput!", "KycCase!", origin="API00", idem="NATURAL",
   writes="kyc_cases,kyc_case_documents,kyc_case_events,shops,audit_logs,outbox_events", errors="SEPARATION_OF_DUTIES,INVALID_STATE_TRANSITION,VALIDATION_FAILED",
   desc="Approve, reject or hold with a reason. A reviewer cannot review their own shop (AZ-10). Does not touch credit.", events="KycDecided,TradeHoldReleased")
OP("tradeAccessPolicy", "Q", "onboarding", "FR-ONB-05", "", "TradeAccessPolicy!", scope="own shop",
   desc="Whether the caller's shop may see prices, use the cart and order, and why not. Informational; enforcement is server side on each operation.")
OP("submitRiderOnboarding", "M", "onboarding", "FR-ONB-06", "input: RiderOnboardingInput!", "RiderProfile!", roles=["DELIVERY"], idem="NATURAL", writes="rider_profiles,rider_documents,files,audit_logs",
   errors="VALIDATION_FAILED,FILE_NOT_CLEAN", desc="Rider submits vehicle and documents.")
OP("reviewRiderVerification", "M", "onboarding", "FR-ONB-06", "riderProfileId: ID!, decision: ReviewDecision!, reason: String", "RiderProfile!", roles=["SUPER_ADMIN", "ADMIN"], idem="NATURAL",
   writes="rider_profiles,rider_documents,audit_logs,outbox_events", errors="SCOPE_VIOLATION,INVALID_STATE_TRANSITION", desc="Verification gate for trip assignment (AZ-09).", events="RiderVerificationDecided")
OP("requestShopProfileChange", "M", "onboarding", "FR-ONB-07", "input: ShopProfileChangeInput!", "ShopProfileChangeRequest!", idem="REQUIRED",
   writes="shop_profile_change_requests,idempotency_keys,audit_logs,outbox_events", errors="FORBIDDEN,VALIDATION_FAILED", desc="Licence, GST, legal name or address change after verification.", events="ShopProfileChangeRequested")
OP("reviewShopProfileChange", "M", "onboarding", "FR-ONB-07", "requestId: ID!, decision: ReviewDecision!, reason: String", "ShopProfileChangeRequest!", roles=["SUPER_ADMIN", "ADMIN"], origin="P2", idem="NATURAL",
   writes="shop_profile_change_requests,shops,shop_licences,shop_addresses,audit_logs,outbox_events", errors="SEPARATION_OF_DUTIES,INVALID_STATE_TRANSITION",
   desc="ADMIN decision on a profile change; approval of a renewed licence releases the licence hold.", events="ShopProfileChangeDecided,TradeHoldReleased")
OP("upsertDeliveryAddress", "M", "onboarding", "FR-ONB-07", "input: DeliveryAddressInput!", "ShopAddress!", idem="REQUIRED", writes="shop_addresses,audit_logs,idempotency_keys",
   errors="VALIDATION_FAILED,FORBIDDEN", desc="New addresses start PENDING_CONFIRMATION (OQ-05 default); first successful use confirms.")

# ======================================================================= credit
OP("submitCreditApplication", "M", "credit", "FR-CRD-01", "requestedLimit: Decimal!, requestedTermsDays: Int!, note: String", "CreditApplication!", idem="REQUIRED",
   writes="credit_applications,idempotency_keys,audit_logs,outbox_events", errors="VALIDATION_FAILED,DUPLICATE", desc="Independent of KYC status; one open application per shop.", events="CreditApplicationSubmitted")
OP("reviewCreditApplication", "M", "credit", "FR-CRD-02", "applicationId: ID!, decision: ReviewDecision!, approvedLimit: Decimal, approvedTermsDays: Int, note: String", "CreditApplication!", idem="NATURAL",
   writes="credit_applications,credit_terms,credit_accounts,audit_logs,outbox_events", errors="APPROVAL_REQUIRED,SEPARATION_OF_DUTIES,INVALID_STATE_TRANSITION",
   desc="Approval above credit.dual_control_threshold needs SUPER_ADMIN (second approver). Creates an effective-dated credit_terms row.", events="CreditTermsChanged")
OP("updateRetailerCreditLimit", "M", "credit", "FR-CRD-02", "shopId: ID!, creditLimit: Decimal!, paymentTermsDays: Int!, reason: String!", "CreditTerms!", roles=["SUPER_ADMIN", "ADMIN"], origin="API00", idem="REQUIRED",
   writes="credit_terms,credit_applications,idempotency_keys,audit_logs,outbox_events", errors="APPROVAL_REQUIRED,VALIDATION_FAILED",
   desc="API-00 direct limit update, kept but wrapped: it records an application + decision pair and a new credit_terms row (ADR-0107). Never edits terms in place.", events="CreditTermsChanged")
OP("placeCreditHold", "M", "credit", "FR-CRD-03", "shopId: ID!, holdType: HoldType!, reason: String!", "CreditHold!", roles=["SUPER_ADMIN", "ADMIN"], origin="P2", idem="NATURAL", writes="credit_holds,audit_logs,outbox_events",
   errors="DUPLICATE,SCOPE_VIOLATION", desc="Manual hold that blocks credit purchases.", events="CreditHoldPlaced")
OP("releaseCreditHold", "M", "credit", "FR-CRD-03", "holdId: ID!, reason: String!", "CreditHold!", roles=["SUPER_ADMIN", "ADMIN"], origin="P2", idem="NATURAL", writes="credit_holds,audit_logs,outbox_events",
   errors="NOT_FOUND,INVALID_STATE_TRANSITION", desc="Releases a hold.", events="CreditHoldReleased")
OP("retailerLedger", "Q", "credit", "FR-CRD-03,FR-CRD-04,FR-FIN-05,FR-FIN-08", "shopId: ID, dateFrom: Date, dateTo: Date, first: Int = 25, after: String", "LedgerPage!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"], origin="API00", scope="own shop or admin scope",
   desc="Ledger lines (append-only), running balance, current credit terms and available credit.", order="created_at desc")

# ======================================================================= catalogue
OP("products", "Q", "catalogue", "FR-ORD-01,FR-ORD-02", "", "Product", lst=True, origin="API00", filters="ids,search,statuses,categoryId,manufacturerId",
   order="name asc", scope="price fields only for SHOPKEEPER with trade access and for staff with price permission",
   desc="Catalogue. Trade price is returned only when the caller is allowed (KYC VERIFIED and no hold); never to WAREHOUSE (AZ-02, AZ-17).")
OP("upsertProduct", "M", "catalogue", "FR-ORD-01", "input: ProductInput!", "Product!", idem="VERSIONED", origin="API00", writes="products,audit_logs", errors="DUPLICATE,VERSION_CONFLICT,VALIDATION_FAILED",
   desc="Create or update product master data. No price here; see setProductPrice.")
OP("setProductPrice", "M", "catalogue", "FR-ORD-01,FR-ORD-04", "productId: ID!, tradePrice: Decimal!, effectiveFrom: DateTime!", "ProductPrice!", origin="P2", idem="REQUIRED",
   roles=["SUPER_ADMIN", "ADMIN"], writes="product_prices,idempotency_keys,audit_logs", errors="VALIDATION_FAILED,DUPLICATE", desc="Closes the open price row and opens a new effective-dated row; overlap is rejected by an exclusion constraint.")
OP("categoriesAndManufacturers", "Q", "catalogue", "FR-ORD-01,FR-ORD-02", "", "CatalogueReference!", origin="API00", desc="Categories, manufacturers and brands for filters.")
OP("upsertCategory", "M", "catalogue", "FR-ORD-01", "input: CategoryInput!", "Category!", idem="NATURAL", origin="P2", writes="categories,audit_logs", errors="DUPLICATE", desc="Create or update a category.")
OP("upsertManufacturer", "M", "catalogue", "FR-ORD-01", "input: ManufacturerInput!", "Manufacturer!", idem="NATURAL", origin="P2", writes="manufacturers,brands,audit_logs", errors="DUPLICATE", desc="Create or update a manufacturer and its brands.")
OP("favouriteMedicines", "Q", "catalogue", "FR-ORD-02,FR-ORD-09", "", "Product", roles=["SHOPKEEPER"], lst=True, origin="API00", scope="own shop", order="name asc", desc="Favourite products of the caller's shop.")
OP("setFavouriteProduct", "M", "catalogue", "FR-ORD-09", "productId: ID!, favourite: Boolean!", "Boolean!", roles=["SHOPKEEPER"], origin="P2", idem="NATURAL", writes="favourite_products", desc="Adds or removes a favourite.")
OP("schemes", "Q", "catalogue", "FR-ORD-10", "", "TradeScheme", lst=True, filters="ids,productId,statuses", order="valid_from desc", desc="Offers visible to the caller (active ones for SHOPKEEPER).")
OP("upsertScheme", "M", "catalogue", "FR-ORD-10", "input: SchemeInput!", "TradeScheme!", idem="NATURAL", origin="P2", writes="trade_schemes,audit_logs", errors="VALIDATION_FAILED,DUPLICATE",
   desc="Percent discount or bonus quantity; no stacking (OQ-07).")
OP("publicCatalogue", "Q", "catalogue", "FR-PUB-02", "search: String, first: Int = 25, after: String", "PublicProductConnection!", public=True,
   desc="Public product and brand information. No prices, no stock, no clinical advice.")

# ======================================================================= procurement
OP("suppliers", "Q", "procurement", "FR-PRC-01", "", "Supplier", lst=True, origin="API00", filters="ids,search,statuses", order="name asc", desc="Supplier records.")
OP("upsertSupplier", "M", "procurement", "FR-PRC-01", "input: SupplierInput!", "Supplier!", idem="VERSIONED", writes="suppliers,audit_logs", errors="DUPLICATE,VERSION_CONFLICT", desc="Create or update a supplier.")
OP("purchaseOrders", "Q", "procurement", "FR-PRC-02", "", "PurchaseOrder", lst=True, origin="API00", filters="ids,search,statuses,warehouseId,dateFrom,dateTo", order="order_date desc", desc="Purchase orders in scope.")
OP("createPurchaseOrder", "M", "procurement", "FR-PRC-02", "input: PurchaseOrderInput!", "PurchaseOrder!", idem="REQUIRED", writes="purchase_orders,purchase_order_items,number_series,idempotency_keys,audit_logs",
   errors="VALIDATION_FAILED,SCOPE_VIOLATION", desc="Creates a DRAFT or PENDING_APPROVAL purchase order with a gapless number.")
OP("approvePurchaseOrder", "M", "procurement", "FR-PRC-02", "purchaseOrderId: ID!, decision: ReviewDecision!, reason: String", "PurchaseOrder!", idem="NATURAL",
   writes="purchase_orders,audit_logs,outbox_events", errors="SEPARATION_OF_DUTIES,INVALID_STATE_TRANSITION", desc="Approver must differ from creator (AZ-10; also a CHECK constraint).", events="PurchaseOrderApproved")
OP("createSupplierPurchase", "M", "procurement", "FR-PRC-03", "input: SupplierPurchaseInput!", "GoodsReceipt!", origin="API00", idem="REQUIRED",
   writes="goods_receipts,goods_receipt_items,stock_batches,stock_balances,stock_movements,purchase_orders,purchase_order_items,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="SHELF_LIFE_TOO_SHORT,DUPLICATE,VALIDATION_FAILED,SCOPE_VIOLATION", desc="Creates and posts a goods receipt: batches, RECEIPT movements and balances in one transaction. Same supplier invoice cannot be posted twice.",
   tx="Number allocation, batch upsert, movement + balance in lock order, outbox", events="GoodsReceiptPosted")
OP("addStockBatch", "M", "procurement", "FR-PRC-03", "goodsReceiptId: ID!, line: GoodsReceiptLineInput!", "GoodsReceipt!", origin="API00", idem="NATURAL",
   writes="goods_receipt_items,stock_batches", errors="SHELF_LIFE_TOO_SHORT,INVALID_STATE_TRANSITION,DOCUMENT_IMMUTABLE",
   desc="Changed semantics: adds a batch line to a DRAFT goods receipt. Stock changes only when the receipt is posted (no direct movement, ADR-0110).")
OP("importSupplierPurchases", "M", "procurement", "FR-PRC-04", "fileId: ID!, warehouseId: ID!", "ImportJob!", origin="API00", idem="REQUIRED",
   writes="import_jobs,goods_receipts,goods_receipt_items,stock_batches,stock_balances,stock_movements,idempotency_keys,audit_logs", errors="FILE_NOT_CLEAN,VALIDATION_FAILED,DUPLICATE",
   desc="Queues an import; rows are validated and posted per receipt; errors are returned per row.", events="GoodsReceiptPosted")
OP("recordReceiptDiscrepancy", "M", "procurement", "FR-PRC-05", "input: ReceiptDiscrepancyInput!", "ReceiptDiscrepancy!", idem="REQUIRED", writes="receipt_discrepancies,audit_logs,outbox_events,idempotency_keys",
   errors="VALIDATION_FAILED", desc="Short, excess, damaged, wrong item or near expiry.", events="ReceiptDiscrepancyRecorded")
OP("purchaseReport", "Q", "procurement", "FR-PRC-06", "dateFrom: Date!, dateTo: Date!, warehouseId: ID, supplierId: ID", "ReportTable!", desc="Purchases by supplier, product and period.", scope="assigned warehouses")

# ======================================================================= inventory
OP("createWarehouse", "M", "inventory", "FR-INV-01", "input: WarehouseInput!", "Warehouse!", origin="API00", idem="REQUIRED", roles=["SUPER_ADMIN"],
   writes="warehouses,warehouse_policies,warehouse_zones,idempotency_keys,audit_logs", errors="DUPLICATE,VALIDATION_FAILED", desc="Creates a warehouse with default policy.")
OP("updateWarehouse", "M", "inventory", "FR-INV-01", "id: ID!, input: WarehouseInput!", "Warehouse!", idem="VERSIONED", origin="P2", writes="warehouses,warehouse_zones,warehouse_bins,audit_logs",
   errors="VERSION_CONFLICT,SCOPE_VIOLATION", desc="Edits master data, zones and bins.")
OP("warehousePolicies", "Q", "inventory", "FR-INV-01", "warehouseId: ID", "[WarehousePolicy!]!", origin="API00", scope="assigned warehouses", desc="Operating rules per warehouse.")
OP("updateWarehousePolicy", "M", "inventory", "FR-INV-01,FR-INV-04,FR-INV-06", "warehouseId: ID!, input: WarehousePolicyInput!", "WarehousePolicy!", roles=["SUPER_ADMIN", "ADMIN"], idem="VERSIONED", origin="P2",
   writes="warehouse_policies,audit_logs", errors="VERSION_CONFLICT,VALIDATION_FAILED", desc="Reservation timeout, near-expiry window, receipt shelf-life rule.")
OP("warehouseInventorySummary", "Q", "inventory", "FR-INV-02", "warehouseId: ID!, search: String, first: Int = 25, after: String", "InventorySummaryConnection!", origin="API00", scope="assigned warehouses",
   desc="On hand, reserved, quarantined and available per product (sum over batches).", order="product name asc")
OP("batchesFefo", "Q", "inventory", "FR-INV-02,FR-INV-03", "warehouseId: ID!, productId: ID!", "[StockBalance!]!", origin="API00", scope="assigned warehouses",
   desc="Eligible batches in FEFO order (expiry, first received date, batch id).", order="expiry_date, first_received_on, batch id")
OP("releaseReservation", "M", "inventory", "FR-INV-04", "reservationId: ID!, reason: String!", "StockReservation!", idem="NATURAL", writes="stock_reservations,stock_balances,stock_movements,audit_logs",
   errors="STOCK_CONFLICT,INVALID_STATE_TRANSITION", desc="Manual release; automatic release uses the same service on cancel and timeout.", tx="Lock balance rows in batch id order")
OP("createStockAdjustment", "M", "inventory", "FR-INV-05", "input: StockAdjustmentInput!", "StockAdjustment!", idem="REQUIRED",
   writes="stock_adjustments,number_series,stock_balances,stock_movements,idempotency_keys,audit_logs,outbox_events", errors="APPROVAL_REQUIRED,INSUFFICIENT_STOCK,VALIDATION_FAILED,SCOPE_VIOLATION",
   desc="Reason code is mandatory. At or below the threshold it posts at once; above it stays PENDING_APPROVAL.", events="StockAdjusted")
OP("approveStockAdjustment", "M", "inventory", "FR-INV-05", "adjustmentId: ID!, decision: ReviewDecision!, reason: String", "StockAdjustment!", origin="P2", idem="NATURAL",
   writes="stock_adjustments,stock_balances,stock_movements,audit_logs,outbox_events", errors="SEPARATION_OF_DUTIES,INSUFFICIENT_STOCK,INVALID_STATE_TRANSITION",
   desc="Approver differs from requester (CHECK constraint).", events="StockAdjusted")
OP("quarantineStock", "M", "inventory", "FR-INV-06", "input: QuarantineInput!", "QuarantineHold!", idem="REQUIRED", writes="quarantine_holds,stock_balances,stock_movements,idempotency_keys,audit_logs,outbox_events",
   errors="INSUFFICIENT_STOCK,SCOPE_VIOLATION", desc="Moves available units into quarantine (reason EXPIRY, DAMAGE, RECALL, INSPECTION).", events="StockQuarantined")
OP("releaseQuarantine", "M", "inventory", "FR-INV-06", "holdId: ID!, outcome: QuarantineOutcome!, note: String", "QuarantineHold!", origin="P2", idem="NATURAL",
   writes="quarantine_holds,stock_balances,stock_movements,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION", desc="Release to stock, destroy or return to supplier.", events="StockQuarantineReleased")
OP("stockTransfers", "Q", "inventory", "FR-INV-07", "", "StockTransfer", lst=True, origin="API00", filters="ids,statuses,warehouseId,dateFrom,dateTo", order="created_at desc", scope="source or destination warehouse in scope", desc="Transfers.")
OP("createStockTransfer", "M", "inventory", "FR-INV-07", "input: StockTransferInput!", "StockTransfer!", origin="API00", idem="REQUIRED", writes="stock_transfers,stock_transfer_items,number_series,idempotency_keys,audit_logs",
   errors="VALIDATION_FAILED,SCOPE_VIOLATION", desc="Creates a DRAFT transfer. Dispatch is separate.")
OP("dispatchStockTransfer", "M", "inventory", "FR-INV-07", "transferId: ID!", "StockTransfer!", origin="P2", idem="NATURAL", writes="stock_transfers,stock_balances,stock_movements,audit_logs,outbox_events",
   errors="INSUFFICIENT_STOCK,INVALID_STATE_TRANSITION,SCOPE_VIOLATION", desc="Source warehouse issues TRANSFER_OUT movements.", events="StockTransferDispatched")
OP("receiveTransferReceipt", "M", "inventory", "FR-INV-07,FR-RET-05", "transferId: ID!, lines: [TransferReceiptLineInput!]!", "StockTransfer!", roles=["WAREHOUSE"], origin="API00", idem="REQUIRED",
   writes="stock_transfers,stock_transfer_items,stock_balances,stock_movements,idempotency_keys,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,SCOPE_VIOLATION,VALIDATION_FAILED",
   desc="Destination warehouse receives; differences set RECEIVED_WITH_DISCREPANCY.", events="StockTransferReceived")
OP("startStockAudit", "M", "inventory", "FR-INV-08", "warehouseId: ID!, auditType: AuditType!, zoneId: ID", "StockAudit!", roles=["WAREHOUSE"], idem="REQUIRED", writes="stock_audits,stock_audit_lines,number_series,audit_logs,idempotency_keys",
   errors="SCOPE_VIOLATION,DUPLICATE", desc="Snapshots expected quantities.")
OP("submitStockCount", "M", "inventory", "FR-INV-08", "auditId: ID!, counts: [StockCountInput!]!", "StockAudit!", roles=["WAREHOUSE"], idem="NATURAL", writes="stock_audit_lines,stock_audits,audit_logs", errors="INVALID_STATE_TRANSITION,VALIDATION_FAILED",
   desc="Records counted quantities and submits for approval.")
OP("approveStockAudit", "M", "inventory", "FR-INV-08", "auditId: ID!, decision: ReviewDecision!, reason: String", "StockAudit!", origin="P2", idem="NATURAL",
   writes="stock_audits,stock_adjustments,stock_balances,stock_movements,audit_logs,outbox_events", errors="SEPARATION_OF_DUTIES,INVALID_STATE_TRANSITION", desc="Approved variances post adjustments.", events="StockAdjusted")
OP("reorderFloors", "Q", "inventory", "FR-INV-09", "warehouseId: ID!, onlyBelowFloor: Boolean = false", "[ReorderStatus!]!", scope="assigned warehouses", desc="Floors with current availability.")
OP("setReorderFloor", "M", "inventory", "FR-INV-09", "warehouseId: ID!, productId: ID!, floorQty: Int!, targetQty: Int", "ReorderFloor!", roles=["SUPER_ADMIN", "ADMIN"], origin="P2", idem="NATURAL", writes="reorder_floors,audit_logs",
   errors="VALIDATION_FAILED,SCOPE_VIOLATION", desc="Set or change a floor.")
OP("scopePolicy", "Q", "inventory", "FR-INV-11", "", "ScopePolicy!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE"], desc="The caller's assigned warehouses and branches, and the active warehouse context.")
OP("allocateFefoAndPackOrder", "M", "inventory", "FR-INV-03,FR-INV-10", "orderId: ID!", "PickList!", origin="API00", idem="REQUIRED",
   writes="stock_reservations,stock_balances,stock_movements,order_items,pick_lists,pick_list_lines,order_exceptions,idempotency_keys,audit_logs,outbox_events",
   errors="INSUFFICIENT_STOCK,BATCH_EXPIRED,STOCK_CONFLICT,INVALID_STATE_TRANSITION,SCOPE_VIOLATION",
   desc="Changed semantics: FEFO-allocates the order (reservations per batch, locked in batch id order) and opens the pick list. Short lines raise an order exception. Packing is verifyAndPackOrder.",
   tx="Lock balances ordered by expiry, first_received_on, batch id; insert reservations and RESERVE movements", events="StockAllocated,OrderExceptionOpened")
OP("recordPick", "M", "inventory", "FR-INV-10", "pickListId: ID!, lines: [PickLineInput!]!", "PickList!", origin="P2", idem="NATURAL", writes="pick_list_lines,pick_lists,audit_logs",
   errors="INVALID_STATE_TRANSITION,VALIDATION_FAILED", desc="Picker records picked quantity per reservation (short pick allowed with reason).")
OP("verifyAndPackOrder", "M", "inventory", "FR-INV-10", "pickListId: ID!, packages: [PackageInput!]!", "PickList!", origin="P2", idem="REQUIRED",
   writes="pick_list_lines,pick_lists,packages,package_items,order_items,orders,order_status_history,idempotency_keys,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,VALIDATION_FAILED,SEPARATION_OF_DUTIES",
   desc="Second-person verification and carton packing; order becomes PACKED.", events="OrderPacked")

# ======================================================================= orders
OP("cartItems", "Q", "orders", "FR-ORD-03", "shopId: ID", "Cart!", roles=["ADMIN", "SHOPKEEPER"], scope="own shop", desc="The open cart of the caller's shop (created on first use). ADMIN passes shopId to order on behalf of a shop (FR-ORD-05).", errors="KYC_NOT_VERIFIED,TRADE_HOLD")
OP("setCartItem", "M", "orders", "FR-ORD-03", "productId: ID!, quantity: Int!, shopId: ID", "Cart!", roles=["ADMIN", "SHOPKEEPER"], idem="NATURAL", writes="carts,cart_items", errors="KYC_NOT_VERIFIED,TRADE_HOLD,PRODUCT_NOT_AVAILABLE,VALIDATION_FAILED",
   desc="Quantity 0 removes the line. Holds no price.")
OP("quoteOrder", "M", "orders", "FR-ORD-04", "paymentMode: PaymentMode!, deliveryAddressId: ID, shopId: ID", "Quote!", roles=["ADMIN", "SHOPKEEPER"], writes="quotes,quote_lines", errors="KYC_NOT_VERIFIED,TRADE_HOLD,PRODUCT_NOT_AVAILABLE,CREDIT_HOLD",
   desc="Server-side price, scheme, tax, totals and credit check for the cart. Valid for the quote TTL setting.", idem="NATURAL")
OP("createOrder", "M", "orders", "FR-ORD-05,FR-CRD-03", "input: CreateOrderInput!", "Order!", origin="API00", idem="REQUIRED",
   writes="orders,order_items,order_status_history,carts,quotes,credit_accounts,stock_reservations,stock_balances,stock_movements,order_exceptions,idempotency_keys,audit_logs,outbox_events",
   errors="KYC_NOT_VERIFIED,TRADE_HOLD,CREDIT_LIMIT_EXCEEDED,CREDIT_HOLD,QUOTE_EXPIRED,PRICE_CHANGED,PRODUCT_NOT_AVAILABLE,INSUFFICIENT_STOCK,IDEMPOTENCY_KEY_REUSED,IDEMPOTENCY_IN_PROGRESS,VALIDATION_FAILED",
   desc="Places an order from a quote. Locks the shop's credit_accounts row, re-prices on the server, reserves FEFO stock, unique on (shop, placement key). ADMIN may place on behalf with a reason.",
   tx="Idempotency check, lock credit account, re-quote, insert order, reserve, outbox", events="OrderPlaced,OrderConfirmed,OrderExceptionOpened")
OP("orders", "Q", "orders", "FR-ORD-06,FR-ORD-08,FR-FIN-08,FR-INV-10", "", "Order", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"], lst=True, origin="API00", filters="ids,search,statuses,warehouseId,shopId,dateFrom,dateTo", order="placed_at desc",
   scope="own shop (SHOPKEEPER), assigned warehouses (staff), assigned stops (DELIVERY)", desc="Orders in scope; the exception queue uses statuses=ON_HOLD.")
OP("cancelOrder", "M", "orders", "FR-ORD-07", "orderId: ID!, reason: String!", "Order!", idem="REQUIRED", writes="orders,order_status_history,stock_reservations,stock_balances,stock_movements,credit_accounts,idempotency_keys,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,FORBIDDEN", desc="Releases reservations and credit exposure. After picking starts only staff may cancel.", events="OrderCancelled")
OP("amendOrder", "M", "orders", "FR-ORD-07", "orderId: ID!, input: AmendOrderInput!", "Order!", origin="P2", idem="REQUIRED",
   writes="orders,order_items,stock_reservations,stock_balances,stock_movements,credit_accounts,order_status_history,idempotency_keys,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,CREDIT_LIMIT_EXCEEDED,INSUFFICIENT_STOCK,VERSION_CONFLICT",
   desc="Reduce quantity or remove shortage lines (reason required); never increases price.", events="OrderAmended")
OP("confirmOrder", "M", "orders", "FR-ORD-08", "orderId: ID!, note: String", "Order!", roles=["ADMIN", "WAREHOUSE"], origin="P2", idem="NATURAL", writes="orders,order_exceptions,order_status_history,stock_reservations,stock_balances,stock_movements,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,INSUFFICIENT_STOCK,CREDIT_LIMIT_EXCEEDED", desc="Staff confirms an ON_HOLD order after resolving its exception.", events="OrderConfirmed")
OP("resolveOrderException", "M", "orders", "FR-ORD-08", "exceptionId: ID!, resolution: String!", "OrderException!", roles=["ADMIN", "WAREHOUSE"], origin="P2", idem="NATURAL", writes="order_exceptions,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION", desc="Closes an exception with a note.", events="OrderExceptionResolved")
OP("reorderFromOrder", "M", "orders", "FR-ORD-09", "orderId: ID!", "Cart!", roles=["SHOPKEEPER"], writes="carts,cart_items", errors="NOT_FOUND,PRODUCT_NOT_AVAILABLE", scope="own shop", idem="NATURAL",
   desc="Copies available lines of a past order into the cart; skipped lines are listed in the response.")

# ======================================================================= finance
OP("generateGstInvoice", "M", "finance", "FR-FIN-01", "orderId: ID!, stopId: ID", "Invoice!", origin="API00", idem="REQUIRED",
   writes="invoices,invoice_lines,invoice_balances,ledger_entries,credit_accounts,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,DOCUMENT_IMMUTABLE,VALIDATION_FAILED", desc="Issues an immutable GST invoice with snapshots and split tax, posts the ledger debit, allocates the number in the same transaction.",
   tx="Allocate number, insert invoice and lines, post ledger under credit_accounts lock", events="InvoiceGenerated")
OP("generateDeliveryChallan", "M", "finance", "FR-FIN-02", "orderId: ID!", "Challan!", origin="API00", idem="REQUIRED", writes="challans,challan_lines,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,DOCUMENT_IMMUTABLE", desc="Issues the delivery challan at dispatch.", events="ChallanGenerated")
OP("recordPayment", "M", "finance", "FR-FIN-03,FR-FIN-07,FR-DLV-08", "input: RecordPaymentInput!", "Payment!", origin="API00", idem="REQUIRED",
   writes="payments,payment_allocations,invoice_balances,ledger_entries,credit_accounts,delivery_collections,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="PAYMENT_DUPLICATE_UTR,ALLOCATION_EXCEEDS_PAYMENT,INVOICE_ALREADY_SETTLED,VALIDATION_FAILED,TRIP_NOT_ASSIGNED",
   desc="Records money: rider collection, shop-submitted (PENDING_CONFIRMATION) or admin entry. Idempotent per (shop, key). Advance when no invoice is targeted.",
   tx="Lock credit_accounts, insert payment, allocations, balances, ledger", events="PaymentRecorded,PaymentAllocated,CollectionRecorded")
OP("confirmPayment", "M", "finance", "FR-FIN-03,FR-FIN-04", "paymentId: ID!, decision: ReviewDecision!, reason: String", "Payment!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE"], origin="P2", idem="NATURAL",
   writes="payments,invoice_balances,ledger_entries,credit_accounts,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,PAYMENT_DUPLICATE_UTR", desc="Confirms or rejects a pending payment; ledger credit is posted on confirm.", events="PaymentConfirmed,PaymentRejected")
OP("allocatePayment", "M", "finance", "FR-FIN-03,FR-FIN-07", "paymentId: ID!, allocations: [AllocationInput!]!", "[PaymentAllocation!]!", roles=["ADMIN", "WAREHOUSE"], origin="P2", idem="REQUIRED",
   writes="payment_allocations,invoice_balances,idempotency_keys,audit_logs,outbox_events", errors="ALLOCATION_EXCEEDS_PAYMENT,INVOICE_ALREADY_SETTLED", desc="Applies a payment or advance to invoices.", events="PaymentAllocated")
OP("reconcilePaymentUtr", "M", "finance", "FR-FIN-04", "fileId: ID!", "UtrReconciliationBatch!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE"], origin="API00", idem="REQUIRED",
   writes="utr_reconciliation_batches,utr_reconciliation_lines,payments,ledger_entries,idempotency_keys,audit_logs,outbox_events", errors="FILE_NOT_CLEAN,VALIDATION_FAILED",
   desc="Matches a bank statement to payments by UTR; unmatched and ambiguous lines are listed.", events="UtrReconciled,PaymentConfirmed")
OP("invoices", "Q", "finance", "FR-FIN-01,FR-FIN-08", "", "Invoice", lst=True, origin="P2", filters="ids,search,shopId,warehouseId,dateFrom,dateTo", order="invoice_date desc", scope="own shop or assigned warehouses",
   desc="Invoices with settlement balance.")
OP("payments", "Q", "finance", "FR-FIN-03,FR-FIN-08", "", "Payment", lst=True, origin="P2", filters="ids,shopId,statuses,dateFrom,dateTo", order="received_on desc", scope="own shop or assigned scope", desc="Payments and receipts.")
OP("paymentCollectionReports", "Q", "finance", "FR-FIN-06", "asOf: Date, shopId: ID, warehouseId: ID", "ReportTable!", roles=["SUPER_ADMIN", "ADMIN"], origin="API00", scope="admin scope", desc="Outstanding, ageing buckets and collections.")
OP("gstSummaryReport", "Q", "finance", "FR-FIN-09", "dateFrom: Date!, dateTo: Date!, warehouseId: ID", "ReportTable!", origin="API00", scope="admin scope", desc="Output tax by rate and HSN, credit notes netted.")
OP("updateTaxAndSystemSettings", "M", "finance", "FR-FIN-10,FR-GOV-04", "input: SettingsUpdateInput!", "SettingsPayload!", origin="API00", idem="REQUIRED", roles=["SUPER_ADMIN"],
   writes="tax_rates,system_settings,audit_logs,idempotency_keys", errors="VALIDATION_FAILED,VERSION_CONFLICT", desc="Tax slabs (effective dated) and system settings; every change audited with before/after.")

# ======================================================================= delivery
OP("assignDeliveryBoy", "M", "delivery", "FR-DLV-01", "input: AssignTripInput!", "DeliveryTrip!", origin="API00", idem="REQUIRED",
   writes="delivery_trips,delivery_stops,delivery_stop_items,trip_offers,number_series,idempotency_keys,audit_logs,outbox_events", errors="RIDER_NOT_VERIFIED,INVALID_STATE_TRANSITION,SCOPE_VIOLATION,VALIDATION_FAILED",
   desc="Plans a trip from PACKED orders and offers it to a verified rider (or assigns directly).", events="TripAssigned,TripOffered")
OP("riderTripsAndEarnings", "Q", "delivery", "FR-DLV-02,FR-DLV-11", "dateFrom: Date, dateTo: Date", "RiderDashboard!", roles=["SUPER_ADMIN", "ADMIN", "DELIVERY"], origin="API00", scope="own trips only", desc="Offers, current trip and earnings records.")
OP("setRiderDuty", "M", "delivery", "FR-DLV-02", "onDuty: Boolean!", "RiderProfile!", roles=["DELIVERY"], origin="P2", idem="NATURAL", writes="rider_profiles,audit_logs", errors="RIDER_NOT_VERIFIED", desc="Duty on/off.")
OP("respondToTripOffer", "M", "delivery", "FR-DLV-02", "offerId: ID!, response: OfferResponse!", "DeliveryTrip!", roles=["DELIVERY"], idem="NATURAL", writes="trip_offers,delivery_trips,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,TRIP_NOT_ASSIGNED", desc="Accept or decline; decline or timeout returns the trip to the queue.", events="TripOfferResponded")
OP("confirmHandover", "M", "delivery", "FR-DLV-03", "tripId: ID!, checklist: JSON, note: String", "DeliveryTrip!", roles=["WAREHOUSE"], idem="REQUIRED",
   writes="delivery_trips,stock_balances,stock_movements,stock_reservations,orders,order_status_history,idempotency_keys,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,SCOPE_VIOLATION,STOCK_CONFLICT",
   desc="Warehouse confirms goods handed to the rider: DISPATCH movements consume reservations, orders become DISPATCHED.", tx="Per line: consume reservation, DISPATCH movement, balance", events="TripHandedOver")
OP("acknowledgeHandover", "M", "delivery", "FR-DLV-03", "tripId: ID!", "DeliveryTrip!", origin="P2", idem="NATURAL", roles=["DELIVERY"], writes="delivery_trips,audit_logs",
   errors="INVALID_STATE_TRANSITION,TRIP_NOT_ASSIGNED", desc="The assigned rider acknowledges receipt of the goods (pickup confirmation screen). Sets rider_acknowledged_at; stock was already dispatched by the warehouse confirmation.")
OP("recordMilestone", "M", "delivery", "FR-DLV-04", "input: MilestoneInput!", "DeliveryMilestone!", roles=["DELIVERY"], idem="NATURAL", writes="delivery_milestones,delivery_stops,delivery_trips,outbox_events",
   errors="TRIP_NOT_ASSIGNED,INVALID_STATE_TRANSITION", desc="clientEventId makes replays safe.", events="DeliveryMilestoneRecorded")
OP("recordDeliveryVerification", "M", "delivery", "FR-DLV-05", "input: DeliveryVerificationInput!", "DeliveryVerification!", roles=["DELIVERY"], idem="NATURAL", writes="delivery_verifications,delivery_stop_items,audit_logs",
   errors="TRIP_NOT_ASSIGNED,VALIDATION_FAILED", desc="Recipient and item check, quantities delivered/rejected per line.")
OP("submitDeliveryPod", "M", "delivery", "FR-DLV-06", "input: PodInput!", "ProofOfDelivery!", roles=["DELIVERY"], origin="API00", idem="REQUIRED",
   writes="proof_of_delivery,delivery_stops,delivery_stop_items,delivery_trips,orders,order_status_history,order_items,idempotency_keys,audit_logs,outbox_events",
   errors="POD_REQUIRED,TRIP_NOT_ASSIGNED,FILE_NOT_CLEAN,INVALID_STATE_TRANSITION", desc="Stop cannot complete without proof (AZ-09). clientEventId replays safely.", events="DeliveryCompleted")
OP("recordFailedDelivery", "M", "delivery", "FR-DLV-07", "stopId: ID!, reason: String!, clientEventId: ID!", "DeliveryStop!", roles=["DELIVERY"], idem="NATURAL", writes="delivery_stops,delivery_milestones,orders,order_status_history,audit_logs,outbox_events",
   errors="TRIP_NOT_ASSIGNED,INVALID_STATE_TRANSITION", desc="Marks the stop failed with a reason; goods return to the warehouse.", events="DeliveryFailed")
OP("confirmCashHandover", "M", "delivery", "FR-DLV-08", "riderUserId: ID!, collectionIds: [ID!]!, receivedAmount: Decimal!, note: String", "CashHandover!", roles=["WAREHOUSE"], idem="REQUIRED",
   writes="cash_handovers,cash_handover_collections,delivery_collections,idempotency_keys,audit_logs,outbox_events", errors="VALIDATION_FAILED,SCOPE_VIOLATION", desc="Shortage is recorded as SHORT and visible to ADMIN.", events="CashHandoverConfirmed")
OP("deliveryMonitor", "Q", "delivery", "FR-DLV-07,FR-DLV-09", "warehouseId: ID, dateFrom: Date, dateTo: Date", "DeliveryMonitor!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE"], scope="assigned warehouses", desc="Live trips, late stops (SLA from settings) and failures.")
OP("syncQueue", "M", "delivery", "FR-DLV-10", "events: [SyncEventInput!]!", "[SyncResult!]!", roles=["DELIVERY"], idem="NATURAL", writes="delivery_milestones,delivery_collections,proof_of_delivery,delivery_stops",
   errors="TRIP_NOT_ASSIGNED,VALIDATION_FAILED", desc="Replays queued offline events in order; each result is APPLIED, DUPLICATE or REJECTED (with code) so the client can reconcile.",
   events="DeliveryMilestoneRecorded")
OP("deliveryStatusUpdated", "S", "delivery", "FR-DLV-04", "orderId: ID!", "DeliveryStatusEvent!", roles=["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"], origin="API00", desc="Optional in V1 (ADR-0104). Polling plus push is the default.")

# ======================================================================= returns
OP("createChallanReturn", "M", "returns", "FR-RET-01", "input: ChallanReturnInput!", "ChallanReturn!", origin="P2", idem="REQUIRED", writes="challan_returns,challan_return_items,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="RETURN_QUANTITY_EXCEEDED,VALIDATION_FAILED", desc="Pre-invoice return against a challan. No GST credit note (ADR-0107).", events="ChallanReturnRequested")
OP("createSalesReturn", "M", "returns", "FR-RET-02", "input: SalesReturnInput!", "SalesReturn!", roles=["SHOPKEEPER"], origin="P2", idem="REQUIRED", writes="sales_returns,sales_return_items,number_series,idempotency_keys,audit_logs,outbox_events",
   errors="RETURN_WINDOW_CLOSED,RETURN_QUANTITY_EXCEEDED,VALIDATION_FAILED", desc="Post-invoice return within the window (default 7 days from delivery) and delivered quantities.", events="SalesReturnRequested")
OP("createReturnRequest", "M", "returns", "FR-RET-01,FR-RET-02", "input: LegacyReturnInput!", "SalesReturn!", origin="API00", idem="REQUIRED", roles=["SHOPKEEPER", "ADMIN"],
   writes="sales_returns,challan_returns,idempotency_keys", errors="VALIDATION_FAILED", desc="API-00 operation kept as a thin alias that routes to createChallanReturn or createSalesReturn by input.kind (ADR-0107). New clients use the typed operations.")
OP("returnRequests", "Q", "returns", "FR-RET-02", "", "SalesReturn", lst=True, origin="API00", filters="ids,statuses,shopId,warehouseId,dateFrom,dateTo", order="created_at desc", scope="own shop or assigned warehouses", desc="Sales returns.")
OP("challanReturns", "Q", "returns", "FR-RET-01", "", "ChallanReturn", lst=True, origin="P2", filters="ids,statuses,shopId,warehouseId", order="created_at desc", scope="own shop or assigned warehouses", desc="Challan returns.")
OP("reviewSalesReturn", "M", "returns", "FR-RET-02", "salesReturnId: ID!, decision: ReviewDecision!, reason: String, approvedItems: [ApprovedReturnItemInput!]", "SalesReturn!", origin="P2", idem="NATURAL",
   writes="sales_returns,sales_return_items,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,RETURN_QUANTITY_EXCEEDED", desc="ADMIN approves or rejects (reason required on reject).", events="SalesReturnDecided")
OP("dispositionReturn", "M", "returns", "FR-RET-03", "input: DispositionInput!", "ReturnInspectionResult!", idem="REQUIRED",
   writes="sales_return_items,challan_return_items,sales_returns,challan_returns,quarantine_holds,stock_balances,stock_movements,idempotency_keys,audit_logs,outbox_events",
   errors="INVALID_STATE_TRANSITION,VALIDATION_FAILED", desc="Inspection result per item: restock, quarantine, write off or return to supplier.", events="ReturnInspected")
OP("issueCreditNote", "M", "returns", "FR-RET-04", "salesReturnId: ID!", "CreditNote!", roles=["SUPER_ADMIN", "ADMIN"], origin="API00", idem="REQUIRED",
   writes="credit_notes,credit_note_lines,invoice_balances,ledger_entries,credit_accounts,number_series,idempotency_keys,audit_logs,outbox_events", errors="INVALID_STATE_TRANSITION,DOCUMENT_IMMUTABLE,RETURN_QUANTITY_EXCEEDED",
   desc="Issues an immutable GST credit note for accepted quantities and posts the ledger credit.", events="CreditNoteIssued")
OP("creditNotes", "Q", "returns", "FR-RET-04,FR-FIN-08", "", "CreditNote", lst=True, origin="P2", filters="ids,shopId,dateFrom,dateTo", order="issue_date desc", scope="own shop or assigned warehouses", desc="Credit notes.")
OP("discrepancyReport", "Q", "returns", "FR-RET-05", "warehouseId: ID, dateFrom: Date, dateTo: Date", "ReportTable!", scope="assigned warehouses", desc="Transfer and receipt discrepancies.")

# ======================================================================= comms
OP("notificationsInbox", "Q", "comms", "FR-COM-01", "unreadOnly: Boolean = false, first: Int = 25, after: String", "NotificationConnection!", origin="API00", scope="own notifications", order="created_at desc",
   desc="In-app inbox of the caller only.")
OP("markNotificationsRead", "M", "comms", "FR-COM-01", "ids: [ID!], all: Boolean = false", "Int!", origin="P2", idem="NATURAL", writes="notifications", scope="own notifications", desc="Marks read; returns the count changed.")
OP("updateNotificationPreferences", "M", "comms", "FR-COM-01,FR-COM-02", "preferences: [NotificationPreferenceInput!]!", "[NotificationPreference!]!", idem="NATURAL", writes="notification_preferences",
   desc="Per category and channel opt-in. SMS and email channels remain disabled until providers exist (OQ-03).")
OP("registerPushDevice", "M", "comms", "FR-COM-02", "platform: PushPlatform!, token: String!", "Boolean!", origin="P2", idem="NATURAL", writes="push_devices", desc="Registers or refreshes a push token for the caller.")
OP("notificationDelivery", "Q", "comms", "FR-COM-02", "notificationId: ID!", "[NotificationDelivery!]!", roles=["SUPER_ADMIN", "ADMIN"], desc="Delivery attempts per channel (operations view).")
OP("helpAndSupportTickets", "Q", "comms", "FR-COM-03", "", "SupportTicket", lst=True, origin="API00", filters="ids,statuses,search", order="updated_at desc", scope="own tickets or admin scope", desc="Tickets with messages.")
OP("createSupportTicket", "M", "comms", "FR-COM-03", "input: SupportTicketInput!", "SupportTicket!", origin="P2", idem="REQUIRED", writes="support_tickets,support_ticket_messages,number_series,idempotency_keys,outbox_events",
   errors="VALIDATION_FAILED,RATE_LIMITED", desc="Creates a ticket, optionally linked to an order, invoice or delivery.", events="TicketCreated")
OP("replyToTicket", "M", "comms", "FR-COM-03", "ticketId: ID!, body: String!, isInternal: Boolean = false, fileId: ID", "SupportTicketMessage!", origin="P2", idem="REQUIRED", writes="support_ticket_messages,support_tickets,idempotency_keys,outbox_events",
   errors="FORBIDDEN,INVALID_STATE_TRANSITION", desc="Internal notes are allowed for staff only.", events="TicketReplied")
OP("updateSupportTicket", "M", "comms", "FR-COM-03", "ticketId: ID!, status: TicketStatus, priority: Priority, assignedTo: ID", "SupportTicket!", roles=["ADMIN"], origin="P2", idem="NATURAL", writes="support_tickets,audit_logs",
   errors="INVALID_STATE_TRANSITION,SCOPE_VIOLATION", desc="Staff triage.")
OP("announcements", "Q", "comms", "FR-COM-04", "", "Announcement", lst=True, filters="ids,statuses", order="starts_at desc", scope="audience role and scope", desc="Announcements visible to the caller's role.")
OP("upsertAnnouncement", "M", "comms", "FR-COM-04", "input: AnnouncementInput!", "Announcement!", origin="P2", idem="NATURAL", writes="announcements,announcement_audiences,audit_logs,outbox_events",
   errors="VALIDATION_FAILED,SCOPE_VIOLATION", desc="Draft, publish or expire.", events="AnnouncementPublished")
OP("clientConfig", "Q", "comms", "FR-COM-05", "", "ClientConfig!", public=True, desc="Public client settings (maintenance mode, minimum app version) from system_settings where is_public.")

# ======================================================================= public
OP("organizationProfile", "Q", "governance", "FR-GOV-05,FR-PUB-01", "", "Organization!", origin="API00", public=True, desc="Company profile; public fields only for unauthenticated callers.")
OP("submitPartnerEnquiry", "M", "governance", "FR-PUB-03", "input: PartnerEnquiryInput!", "Boolean!", origin="API00", public=True, idem="NATURAL", writes="partner_enquiries",
   errors="RATE_LIMITED,VALIDATION_FAILED", desc="Public form. Rate limited and spam checked.")
OP("trackDeliveryPublic", "Q", "governance", "FR-PUB-04", "token: String!", "TrackingStatus!", public=True, writes="", errors="NOT_FOUND,RATE_LIMITED",
   desc="Status-only tracking by unguessable token (OQ-10 default). No names, addresses or items.")
OP("legalDocuments", "Q", "governance", "FR-PUB-05", "docType: LegalType", "[LegalDocument!]!", public=True, desc="Published terms, privacy, refund policy and FAQ.")
OP("upsertLegalDocument", "M", "governance", "FR-PUB-05", "input: LegalDocumentInput!", "LegalDocument!", origin="P2", roles=["SUPER_ADMIN", "ADMIN"], idem="NATURAL", writes="legal_documents,audit_logs",
   errors="DUPLICATE,VALIDATION_FAILED", desc="Draft and publish versions; one published version per type.")

# ======================================================================= governance
OP("auditLogs", "Q", "governance", "FR-GOV-01", "", "AuditLog", lst=True, origin="API00", filters="search,userId,dateFrom,dateTo,warehouseId,shopId", order="created_at desc", scope="assigned scope",
   desc="Append-only audit trail. Reads are themselves audited.", audit=True)
OP("dashboardMetrics", "Q", "governance", "FR-GOV-02", "dashboard: DashboardKind!, warehouseId: ID, dateFrom: Date, dateTo: Date", "DashboardMetrics!", scope="role and scope", desc="Real counts and sums from transactional data; no mock values.")
OP("createExport", "M", "governance", "FR-GOV-03", "reportType: String!, parameters: JSON!", "ExportJob!", idem="REQUIRED", writes="export_jobs,idempotency_keys,audit_logs,outbox_events",
   errors="VALIDATION_FAILED,RATE_LIMITED,FORBIDDEN", desc="Queues an export with a row cap; download is a REST endpoint with a signed URL.", events="ExportCompleted")
OP("exportJobs", "Q", "governance", "FR-GOV-03", "", "ExportJob", lst=True, origin="P2", filters="statuses", order="created_at desc", scope="own jobs", desc="Export jobs of the caller.")
OP("upsertOrganization", "M", "governance", "FR-GOV-05", "input: OrganizationInput!", "Organization!", idem="NATURAL", roles=["SUPER_ADMIN"], writes="organizations,audit_logs", errors="VERSION_CONFLICT,VALIDATION_FAILED",
   desc="The single organisation profile (OQ-11).")
OP("upsertBranch", "M", "governance", "FR-GOV-05", "input: BranchInput!", "Branch!", origin="P2", idem="NATURAL", roles=["SUPER_ADMIN"], writes="branches,audit_logs", errors="DUPLICATE,VERSION_CONFLICT", desc="Create or update a branch.")
OP("upsertGstRegistration", "M", "governance", "FR-GOV-05,FR-FIN-10", "input: GstRegistrationInput!", "GstRegistration!", origin="P2", idem="NATURAL", roles=["SUPER_ADMIN"], writes="gst_registrations,audit_logs",
   errors="DUPLICATE,VALIDATION_FAILED", desc="Seller GST registration used on invoices.")
OP("systemHealth", "Q", "governance", "FR-GOV-06", "", "SystemHealth!", roles=["SUPER_ADMIN"], desc="Database, cache, storage, jobs, outbox lag, backup status and security event summary.")
OP("bulkSeedImport", "M", "governance", "FR-GOV-07", "fileId: ID!", "ImportJob!", origin="API00", idem="REQUIRED", roles=["SUPER_ADMIN"], writes="import_jobs,audit_logs,idempotency_keys",
   errors="NOT_AVAILABLE_IN_ENVIRONMENT", desc="Non-production only (AZ-16). Rejected with NOT_AVAILABLE_IN_ENVIRONMENT when the environment is production.")


# ======================================================================= list queries added while mapping screen operations to the catalogue (Phase 2)
# Detail views use the same list operation with `filter: { ids: [..] }`; the record types carry their child collections (ADR-0115).
OP("branches", "Q", "governance", "FR-GOV-05", "", "Branch", lst=True, origin="P2", filters="ids,search,statuses", order="name asc", scope="assigned branches", desc="Branches visible to the caller.")
OP("creditApplications", "Q", "credit", "FR-CRD-02", "", "CreditApplication", lst=True, origin="P2", filters="ids,statuses,shopId", order="created_at asc", scope="assigned scope or own shop",
   desc="Credit review queue (staff) or own applications (shop).")
OP("riderProfiles", "Q", "onboarding", "FR-ONB-06", "", "RiderProfile", lst=True, origin="P2", filters="ids,statuses,warehouseId", order="created_at asc", scope="assigned scope",
   desc="Rider verification queue and rider directory.")
OP("deliveryTrips", "Q", "delivery", "FR-DLV-01", "", "DeliveryTrip", lst=True, origin="P2", filters="ids,statuses,warehouseId,userId,dateFrom,dateTo", order="planned_date desc", scope="assigned warehouses",
   desc="Trips with their stops, items, milestones and proof of delivery.")
OP("challans", "Q", "finance", "FR-FIN-02", "", "Challan", lst=True, origin="P2", filters="ids,statuses,warehouseId,shopId,dateFrom,dateTo", order="issued_at desc", scope="assigned scope or own shop",
   desc="Delivery challans with lines.")
OP("stockMovements", "Q", "inventory", "FR-INV-02", "", "StockMovement", lst=True, origin="P2", filters="warehouseId,productId,dateFrom,dateTo", order="created_at desc", scope="assigned warehouses",
   desc="Append-only stock ledger for a warehouse, product or batch.")
OP("stockAudits", "Q", "inventory", "FR-INV-08", "", "StockAudit", lst=True, origin="P2", filters="ids,statuses,warehouseId", order="created_at desc", scope="assigned warehouses",
   desc="Physical audit and cycle count sessions with lines.")
OP("quarantineHolds", "Q", "inventory", "FR-INV-06", "", "QuarantineHold", lst=True, origin="P2", filters="ids,statuses,warehouseId,productId", order="created_at desc", scope="assigned warehouses",
   desc="Open and closed quarantine holds (damaged, expired, recalled).")


# Non-public mutations that deliberately do not write audit_logs. Each has a reason; every other mutation must write audit_logs or security_events.
AUDIT_EXEMPT = {
    "updateMyPreferences": "Own display preferences; no business or security effect.",
    "saveOnboardingStep": "Draft data before submission; submitOnboarding and the KYC case events are the audited record.",
    "setFavouriteProduct": "Own shortcut list.",
    "addStockBatch": "Adds a line to a DRAFT goods receipt; posting the receipt is audited and writes the stock ledger.",
    "setCartItem": "Own cart; no price or stock commitment.",
    "quoteOrder": "Read-like pricing snapshot; createOrder is audited.",
    "reorderFromOrder": "Builds the caller's cart only.",
    "recordMilestone": "delivery_milestones is itself an append-only event log with actor and time.",
    "syncQueue": "Replays append-only milestones, collections and proof of delivery, each with actor and client event id.",
    "createReturnRequest": "Alias; the delegated createChallanReturn / createSalesReturn write the audit record.",
    "markNotificationsRead": "Own inbox state.",
    "updateNotificationPreferences": "Own preferences.",
    "registerPushDevice": "Own device token.",
    "createSupportTicket": "The ticket and its append-only messages are the record.",
    "replyToTicket": "support_ticket_messages is append-only with author and time.",
    "revokeSession": "Writes security_events.",
    "changeMyPassword": "Writes security_events.",
}
