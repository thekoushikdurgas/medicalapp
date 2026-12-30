"""Phase 1 functional requirements (authored). Rendered by p1_03_requirements.py.

Rules used by every requirement unless it says otherwise:
  * Backend is authoritative for authorisation, pricing, stock, credit, financial and warehouse-scope decisions.
  * Money is Decimal (NUMERIC) with explicit currency (INR) and tax metadata; timestamps are timezone-aware (UTC stored, IST displayed).
  * Mutations that move stock, ledger or payments are transactional, audited, and idempotent when retried.
  * Every screen implements loading, empty, error, success and permission-denied states (see NFR-UX-01).
`ops` entries: API-00 operation names, or `NEW:<name>` for an operation Phase 2 must define.
`screens` entries: canonical or alias screen codes from canonical-route-manifest-v1.csv.
Everything here is PROPOSED until the Phase 1 gate is approved.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FR:
    id: str
    wf: str
    title: str
    actors: str
    statement: str
    ac: list[str]
    authz: str
    validation: str
    ops: list[str]
    screens: list[str]
    states: str = ""
    open_q: str = ""


WF_TITLES = {
    "WF0": "Identity, access and account", "WF1": "Chemist and rider onboarding / KYC", "WF2": "Credit", "WF3": "Procurement",
    "WF4": "Inventory, FEFO and warehouse operations", "WF5": "Catalogue and orders", "WF6": "Delivery and proof of delivery",
    "WF7": "Returns and credit notes", "WF8": "Finance, invoices, payments and ledger", "WF9": "Public site",
    "WF10": "Communications, support and system states", "WF11": "Governance, reporting and settings",
}
WF_ORIGIN = {w: ("approved (v1-domain-workflows.md)" if w in {"WF1", "WF2", "WF3", "WF4", "WF5", "WF6", "WF7", "WF8"} else "added by Phase 0, approved 2026-12-23") for w in WF_TITLES}

REQS: list[FR] = []


def add(*a, **k):
    REQS.append(FR(*a, **k))


# ------------------------------------------------------------------ WF0
add("FR-IAM-01", "WF0", "Credential login", "All roles",
    "A user signs in with identifier and password and receives a short-lived access token plus a rotating refresh token that carry role, scopes and session id.",
    ["Given valid credentials and an ACTIVE account, the response contains access and refresh tokens and the user's role and scope list.",
     "Given wrong credentials or an unknown identifier, the response is the same generic error (no account enumeration) and the attempt is audited.",
     "After 5 consecutive failures within 15 minutes the identifier is locked for 15 minutes (thresholds configurable, defaults are PROPOSED).",
     "A SHOPKEEPER whose KYC is not VERIFIED can sign in but receives only the `onboarding` scope (FR-ONB-05)."],
    "PUBLIC (unauthenticated) may call it; tokens never grant more than the role's scopes.", "Identifier format, password presence; no client-side role claims accepted.",
    ["loginWithCredentials", "refreshAccessToken"], ["AUTH-01", "AUTH-02", "AUTH-03", "MOB-02", "DEL-03", "AUTH-09", "AUTH-10"],
    states="locked, expired-session, inactive-account, access-denied")
add("FR-IAM-02", "WF0", "One-time passcode verification", "All roles, guests",
    "OTP verifies phone/email at registration and second-factor steps; OTPs are single-use, expire in 5 minutes and are rate limited.",
    ["A correct unexpired OTP completes the step exactly once; a replay is rejected.",
     "Resend is limited (3 per 15 minutes per identifier) and each send is audited without storing the code in plain text."],
    "PUBLIC for registration OTP; authenticated for step-up.", "6-digit numeric code; attempt counter; constant-time compare.",
    ["verifyOtp"], ["AUTH-05", "MOB-02", "AUTH-11"], open_q="OTP delivery channel and provider (SMS/email) are not specified in the source; needs an owner decision (OQ-03).")
add("FR-IAM-03", "WF0", "Password reset", "All roles",
    "A user can reset a forgotten password by a single-use time-limited link or OTP; completion revokes all existing sessions.",
    ["A reset token works once and expires after 30 minutes; reuse is rejected.", "After reset every refresh token of that user is revoked."],
    "PUBLIC for request; token holder for completion.", "Password policy: min 12 chars, breached-password check optional; no hint of whether the account exists.",
    ["NEW:requestPasswordReset", "NEW:completePasswordReset"], ["AUTH-06", "AUTH-07"])
add("FR-IAM-04", "WF0", "Session management", "All authenticated users",
    "Users see their active sessions and can revoke one or all; admins can revoke any user's sessions in scope.",
    ["Revoking a session makes its refresh token unusable immediately and the access token unusable within its TTL (max 15 minutes).",
     "Revocation is audited with actor, target session and reason."],
    "Self for own sessions; SUPER_ADMIN for any user; ADMIN for users in own scope.", "Session id ownership checked server-side.",
    ["activeSessions", "revokeSession"], ["SA-44", "SHR-NEW-01"])
add("FR-IAM-05", "WF0", "Staff user administration", "SUPER_ADMIN, ADMIN",
    "Staff accounts (ADMIN, WAREHOUSE, DELIVERY) are created, edited, deactivated and reactivated; deactivation revokes sessions.",
    ["SUPER_ADMIN can create any staff role; ADMIN can create only WAREHOUSE and DELIVERY users and only inside own scope.",
     "A deactivated user cannot sign in and all sessions are revoked immediately.", "Every create/edit/deactivate writes an audit event with before/after (secrets and hashes excluded)."],
    "Role-bounded as stated; nobody can edit own role or scope.", "Unique identifier; role in the fixed five-role set; scope required for WAREHOUSE and DELIVERY.",
    ["users", "createUser", "NEW:updateUser", "NEW:deactivateUser"], ["SA-11", "SA-12", "SA-13", "OA-11", "OA-12", "OA-13", "SA-43", "SA-42", "OA-31"])
add("FR-IAM-06", "WF0", "Role and permission management", "SUPER_ADMIN",
    "The five roles are fixed; SUPER_ADMIN manages permission groups and scope assignments (sub-role style groups are permission sets, never new roles).",
    ["The API refuses creation of a sixth role.", "A permission change takes effect on the next token refresh and is audited.", "SUPER_ADMIN cannot remove their own SUPER_ADMIN permissions."],
    "SUPER_ADMIN only.", "Permission codes must exist in the permission catalogue.",
    ["rolesWithPermissions", "updateRolePermissions"], ["SA-14", "SA-15", "SA-41"])
add("FR-IAM-07", "WF0", "Warehouse and branch scope assignment", "SUPER_ADMIN, ADMIN",
    "WAREHOUSE and DELIVERY users, and ADMIN users where applicable, are bound to one or more warehouses/branches; the backend filters every read and rejects every write outside that scope.",
    ["A WAREHOUSE user assigned to warehouse A receives no rows, counts or search hits from warehouse B in any query.",
     "A write that references an out-of-scope warehouse id returns an authorisation error and an audit event; it never partially applies."],
    "SUPER_ADMIN assigns any scope; ADMIN assigns within own scope.", "Scope ids must reference active warehouses.",
    ["NEW:assignUserScope", "warehouses"], ["SA-38", "OA-34", "SA-41", "SA-35", "SA-33"], open_q="District scope is not modelled (DEC-004).")
add("FR-IAM-08", "WF0", "Profile and preferences", "All authenticated users",
    "Users view and edit their profile, change password, choose language (English, Bengali) and theme, and manage device permissions.",
    ["Changing password requires the current password and revokes other sessions.", "Language and theme persist per user and apply on next load."],
    "Self only.", "Language in supported set; theme in {light, dark, system}.",
    ["NEW:updateMyProfile", "NEW:changeMyPassword", "NEW:updateMyPreferences"], ["ACC-01", "ACC-02", "ACC-03", "ACC-04", "ACC-05", "ACC-06", "ACC-07", "ACC-08", "SHR-NEW-02", "SA-80", "RET-ACC-12"])
add("FR-IAM-09", "WF0", "Shop team members", "SHOPKEEPER (owner)",
    "A verified shop owner adds authorised team members who act within the shop with a limited permission set (view, order, pay-view); they never see other shops.",
    ["A team member cannot change shop KYC data, credit data or other members.", "Removing a member revokes that member's sessions."],
    "SHOPKEEPER owner manages; members are SHOPKEEPER-role users with a shop-scoped permission group.", "Unique phone; permission group from a fixed list.",
    ["shopTeamMembers", "NEW:inviteShopMember", "NEW:removeShopMember"], ["RS-NEW-05", "RET-ACC-11"])
add("FR-IAM-10", "WF0", "Audience boundaries and access denied", "Public, Guest, Shared account, Support, System",
    "Public, Guest, Shared Account, Support and System are audiences, not roles; each audience has an explicit allow-list of operations and screens and nothing else.",
    ["An unauthenticated call to any operation outside the PUBLIC allow-list returns an authentication error.", "A signed-in user opening a route of another role sees the Access Denied screen and an audit event is written."],
    "Allow-lists live in the permission catalogue; deny by default.", "-", ["NEW:permissionCatalogue"], ["AUTH-10", "AUTH-09", "SYS-01", "SYS-02", "SYS-03"])

# ------------------------------------------------------------------ WF1
add("FR-ONB-01", "WF1", "Chemist registration", "Guest",
    "A guest registers a shop account with owner identity, phone and email verified by OTP; the account starts in KYC state DRAFT with no trade access.",
    ["Registration creates a SHOPKEEPER user and a shop record in DRAFT and sends OTP verification (FR-IAM-02).", "Duplicate phone, email or GSTIN is rejected with a field-level error.", "The response never contains tokens that grant trade scope."],
    "PUBLIC.", "Phone E.164, email RFC format, GSTIN 15-character format and checksum.", ["NEW:registerChemist"],
    ["AUTH-04", "AUTH-12", "AUTH-08", "AUTH-11", "MOB-01", "RET-OB-01"],
    open_q="Source shows registration both as web (AUTH-04) and in the app (RET-OB-01). Assumption: registration starts on the web or app and onboarding continues in the app (OQ-04).")
add("FR-ONB-02", "WF1", "Shop, licence, GST, address and document capture", "SHOPKEEPER (DRAFT or REJECTED)",
    "The chemist enters business details, drug licences (20B/21B), GSTIN, addresses and uploads supporting documents before submission; data is saved as a draft.",
    ["Each step saves independently and resumes where the user left.", "Uploaded documents are stored in private storage, are not publicly addressable, and accept only PDF/JPEG/PNG up to 10 MB each.", "Licence entries require number, issuing authority, valid-from and valid-to; valid-to must be in the future."],
    "SHOPKEEPER owner of the shop only.", "File type by content sniffing, size, licence dates, GSTIN, PIN code.",
    ["NEW:saveOnboardingStep", "NEW:uploadOnboardingDocument"], ["RET-OB-02", "RET-OB-03", "RET-OB-04", "RET-OB-05", "RET-OB-06"])
add("FR-ONB-03", "WF1", "Submission and resubmission", "SHOPKEEPER",
    "The chemist submits the application; a rejected application can be corrected and resubmitted.",
    ["State machine DRAFT -> SUBMITTED -> UNDER_REVIEW -> VERIFIED | REJECTED; REJECTED -> RESUBMITTED -> UNDER_REVIEW.", "Submit is blocked while any mandatory item is missing; the error lists the missing items.", "A rejected application shows the reviewer's reason and the fields to fix."],
    "SHOPKEEPER owner; transitions after SUBMITTED are made only by reviewers.", "Mandatory-item check server-side.",
    ["NEW:submitOnboarding"], ["RS-NEW-01", "RS-NEW-02", "RET-OB-07", "RET-OB-09", "RET-OB-08", "AUTH-13"])
add("FR-ONB-04", "WF1", "KYC review queue", "ADMIN, SUPER_ADMIN",
    "Reviewers work a queue of submitted applications, view documents, approve or reject with reason, and request changes.",
    ["Only a reviewer in scope can open an application; every document view and decision is audited.", "Approve sets KYC VERIFIED, records reviewer, time and licence expiry dates; reject requires a reason of at least 10 characters.", "KYC decision does not change credit state (FR-CRD-02 is separate)."],
    "ADMIN and SUPER_ADMIN; not WAREHOUSE or DELIVERY.", "Reason required on reject; reviewer cannot review their own shop.",
    ["retailers", "reviewRetailerKyc"], ["OA-05", "OA-06", "OA-07", "OA-08", "OA-26", "OA-29", "OA-NEW-02", "SA-09", "SA-10"])
add("FR-ONB-05", "WF1", "Trade access gate", "System",
    "Until KYC is VERIFIED (and licences are valid) the backend refuses trade price, catalogue-with-price, cart, order and credit operations for that shop, regardless of what the client sends.",
    ["A DRAFT, SUBMITTED, UNDER_REVIEW or REJECTED shop receives an authorisation error on trade operations.", "A shop with an expired primary drug licence is automatically held (PROPOSED) until an ADMIN records a renewed licence."],
    "Backend policy; no UI-only gating.", "Licence validity checked at call time.", ["NEW:tradeAccessPolicy"], ["RET-OB-08", "RS-02"],
    open_q="Hold on licence expiry is a proposed rule and needs owner confirmation (OQ-05).")
add("FR-ONB-06", "WF1", "Rider onboarding and verification", "DELIVERY, ADMIN",
    "Riders submit identity, vehicle and driving-licence details; ADMIN verifies them; only VERIFIED riders can receive assignments.",
    ["An unverified rider cannot be assigned a trip (FR-DLV-01 refuses).", "Verification status and rejection reasons are visible to the rider."],
    "DELIVERY self; ADMIN reviews in scope.", "Licence and RC validity dates, document types.",
    ["NEW:submitRiderOnboarding", "NEW:reviewRiderVerification"], ["DEL-01", "DEL-02", "DB-NEW-01", "DB-NEW-04", "OA-31"])

add("FR-ONB-07", "WF1", "Shop profile maintenance after verification", "SHOPKEEPER, ADMIN",
    "A verified shop views its profile, licences, GST data and delivery addresses; changes to legal name, GSTIN or drug licences return the shop to review for the changed items, while delivery addresses are added without re-review.",
    ["Editing GSTIN or a drug licence creates a pending change; the current verified values stay in force until an ADMIN approves the change.", "A new delivery address is usable only after its first successful use is confirmed by the shop owner or an ADMIN approves it (PROPOSED).", "Every change keeps history with actor and time."],
    "SHOPKEEPER owner edits; ADMIN approves sensitive changes.", "Same validators as FR-ONB-02.",
    ["NEW:requestShopProfileChange", "NEW:upsertDeliveryAddress"], ["RET-09", "RS-28", "RS-29", "RS-30", "RET-ACC-10"],
    open_q="Whether address changes need approval is not in the source (OQ-05).")

# ------------------------------------------------------------------ WF2
add("FR-CRD-01", "WF2", "Credit application", "SHOPKEEPER (VERIFIED)",
    "A verified chemist applies for credit with requested limit and terms; the application is independent of KYC.",
    ["Only VERIFIED shops can apply; one open application per shop.", "The application stores requested limit as Decimal INR and supporting notes."],
    "SHOPKEEPER owner.", "Amount > 0 and <= policy maximum.", ["NEW:submitCreditApplication"], ["RS-12", "RS-25"])
add("FR-CRD-02", "WF2", "Credit review and decision", "ADMIN, SUPER_ADMIN",
    "Reviewers approve, adjust or decline an application, setting limit, payment terms and validity; this is separate from KYC approval.",
    ["Approval creates an effective-dated credit term; the previous term is superseded, not edited.", "A limit above the configured threshold requires SUPER_ADMIN approval (dual control, PROPOSED).", "Every decision is audited with reason."],
    "ADMIN within threshold; SUPER_ADMIN above.", "Limit and terms within credit policy (FR-GOV-04).",
    ["updateRetailerCreditLimit", "NEW:reviewCreditApplication"], ["OA-09", "SA-78"],
    open_q="Threshold value and dual-control are not in the source (OQ-06).")
add("FR-CRD-03", "WF2", "Credit check at order", "System",
    "At order placement the backend computes available credit = approved limit - outstanding invoices - open unbilled orders, and blocks or routes to an exception queue when exceeded or when the account is overdue-held.",
    ["Two concurrent orders cannot together exceed the limit (check and reserve exposure in one transaction).", "The decision and the numbers used are stored on the order for audit."],
    "Backend only; client never sends available credit.", "Decimal arithmetic only.", ["createOrder", "retailerLedger"], ["RS-12", "RET-ORD-06", "RS-24"])
add("FR-CRD-04", "WF2", "Credit visibility", "SHOPKEEPER, ADMIN",
    "The chemist sees limit, utilised, available and overdue amounts; admins see the same per shop in scope.",
    ["Figures reconcile to the ledger (FR-FIN-05) to the paisa.", "Hold status and reason are shown when ordering is blocked."],
    "SHOPKEEPER own shop; ADMIN in scope.", "-", ["retailerLedger"], ["RS-25", "RS-24", "RET-FIN-09", "OA-10"])

# ------------------------------------------------------------------ WF3
add("FR-PRC-01", "WF3", "Internal supplier records", "ADMIN, SUPER_ADMIN, WAREHOUSE (read)",
    "Supplier/distributor/manufacturer records are maintained internally; suppliers have no login or portal in V1.",
    ["Create and edit require name, GSTIN (validated), contact and address; GSTIN is unique among active suppliers.", "Deactivation hides a supplier from new purchase orders but keeps history."],
    "Create/edit: ADMIN, SUPER_ADMIN; read: WAREHOUSE in scope.", "GSTIN, PAN, phone formats.",
    ["suppliers", "NEW:upsertSupplier"], ["SA-51", "SA-52", "SA-53", "SA-54", "SA-NEW-01", "SA-NEW-02", "SA-NEW-03", "OA-35", "OA-36", "OA-37", "OA-38", "OA-39", "OA-NEW-03", "WH-15", "WH-65"])
add("FR-PRC-02", "WF3", "Purchase order lifecycle", "ADMIN, WAREHOUSE",
    "Purchase orders are drafted, approved, sent and tracked to receipt.",
    ["States DRAFT -> APPROVED -> SENT -> PARTIALLY_RECEIVED -> RECEIVED -> CLOSED, plus CANCELLED from DRAFT/APPROVED/SENT.", "Approval needs a different user than the creator (PROPOSED separation of duties).", "Totals use Decimal and snapshot rate, tax and currency."],
    "ADMIN creates/approves; WAREHOUSE views in scope.", "Quantities > 0, rate >= 0, supplier active.",
    ["purchaseOrders", "NEW:createPurchaseOrder", "NEW:approvePurchaseOrder"], ["OA-41", "OA-42", "OA-43", "OA-NEW-04", "WH-16", "WH-17"])
add("FR-PRC-03", "WF3", "Goods receipt and batch capture", "WAREHOUSE",
    "Goods are received against a purchase order or direct purchase; each line records batch number, manufacturing date, expiry, MRP and purchase rate and then posts stock.",
    ["Posting creates batch rows and stock-movement rows in one transaction with the receipt; failure leaves no partial stock.", "The same receipt submitted twice with the same idempotency key creates stock once.", "Expiry earlier than today + minimum shelf life (default 90 days, configurable) is rejected unless an ADMIN override reason is recorded.", "Duplicate (product, batch number, supplier) is blocked."],
    "WAREHOUSE in scope; override by ADMIN.", "Dates ordered; qty > 0; MRP >= rate.",
    ["createSupplierPurchase", "addStockBatch"], ["WH-13", "WH-14", "WH-11", "WH-63", "WH-12", "WH-04"])
add("FR-PRC-04", "WF3", "Supplier invoice import", "WAREHOUSE, ADMIN",
    "A CSV of supplier invoice lines is validated in a dry run before import; import is all-or-nothing per file.",
    ["The dry run reports row-level errors and creates nothing.", "A confirmed import is idempotent by file hash."],
    "WAREHOUSE, ADMIN in scope.", "CSV schema, product and supplier resolution, date and number formats.",
    ["importSupplierPurchases"], ["WH-64", "WH-NEW-03"])
add("FR-PRC-05", "WF3", "Receipt discrepancies", "WAREHOUSE",
    "Short, excess and damaged quantities at receipt are recorded explicitly and never silently netted.",
    ["Damaged quantity posts to quarantine stock, not saleable stock.", "A discrepancy opens an ADMIN-visible exception until resolved."],
    "WAREHOUSE records; ADMIN resolves.", "Quantity balance check.", ["NEW:recordReceiptDiscrepancy"], ["WH-16", "OA-43", "WH-69"])
add("FR-PRC-06", "WF3", "Purchase reporting", "ADMIN, SUPER_ADMIN",
    "Purchase reports show spend by supplier, period and product from posted documents only.",
    ["Totals equal the sum of posted receipts and invoices for the filter.", "Export honours scope and is audited."],
    "ADMIN, SUPER_ADMIN.", "Date range limits.", ["NEW:purchaseReport"], ["OA-22", "SA-04", "SA-NEW-05", "OA-38"])

# ------------------------------------------------------------------ WF4
add("FR-INV-01", "WF4", "Warehouse and branch master", "SUPER_ADMIN, ADMIN",
    "Warehouses (and branches) are registered with address, GSTIN, operating policies and staff assignment.",
    ["A warehouse code is unique and immutable.", "Deactivation is blocked while stock or open orders exist."],
    "Create/policy: SUPER_ADMIN; view and staff assignment: ADMIN in scope.", "Address, GSTIN, code format.",
    ["warehouses", "createWarehouse", "warehousePolicies"], ["SA-21", "SA-36", "SA-37", "SA-NEW-09", "SA-33", "SA-34", "SA-35", "OA-32", "OA-33", "OA-NEW-01", "OA-30", "WH-SELECT"])
add("FR-INV-02", "WF4", "Stock by warehouse, product and batch", "WAREHOUSE, ADMIN, SUPER_ADMIN",
    "Stock is held per warehouse, product and batch with on-hand, reserved, quarantined and available quantities; every change is a stock-movement row.",
    ["available = on_hand - reserved - quarantined and is never negative.", "On-hand equals the sum of that batch's movements (reconciliation check passes)."],
    "Warehouse scope enforced server-side.", "-", ["warehouseInventorySummary", "batchesFefo"], ["WH-08", "WH-09", "WH-10", "WH-21", "WH-61", "OA-18", "OA-44", "SA-05", "SA-39", "SA-47", "SA-55", "SA-NEW-04"])
add("FR-INV-03", "WF4", "FEFO allocation", "System, WAREHOUSE",
    "Allocation chooses eligible batches by First-Expire-First-Out: not expired, not quarantined, with at least the minimum remaining shelf life required for the product; ties broken by earlier receipt then batch id.",
    ["For an order line the allocation lists batch, quantity and expiry, and uses the earliest eligible expiry first.", "Two concurrent orders for the last N units: exactly one allocation succeeds, the other fails cleanly (verified by a concurrency test in Phase 6).", "Allocation never selects an expired or quarantined batch."],
    "System at order confirmation; WAREHOUSE may re-allocate with reason (audited).", "Deterministic ordering; row-level locking.",
    ["allocateFefoAndPackOrder", "batchesFefo"], ["WH-24", "WH-75", "WH-66"])
add("FR-INV-04", "WF4", "Reservation lifecycle", "System",
    "Stock is reserved when an order is confirmed, released on cancel or timeout, and consumed at dispatch.",
    ["Cancel releases the same batches reserved.", "A reservation older than the configured hold (default 24 h unconfirmed) is released by a job and audited."],
    "System.", "-", ["NEW:releaseReservation"], ["WH-72", "WH-74", "OA-47"])
add("FR-INV-05", "WF4", "Stock adjustments with reason codes", "WAREHOUSE, ADMIN",
    "Corrections to stock use reason codes (damage, count variance, theft, expiry write-off) and create immutable movements; large adjustments need approval.",
    ["An adjustment cannot be edited or deleted; reversal is a new adjustment.", "Adjustments above a value threshold need ADMIN approval (threshold PROPOSED)."],
    "WAREHOUSE requests; ADMIN approves above threshold.", "Reason code from list; quantity sign and magnitude checks.",
    ["NEW:createStockAdjustment"], ["WH-62", "WH-70", "SA-57"], open_q="Adjustment approval threshold is not in the source (OQ-06).")
add("FR-INV-06", "WF4", "Expiry and quarantine", "WAREHOUSE, ADMIN",
    "Near-expiry stock is queued for action; expired stock is automatically quarantined and cannot be allocated.",
    ["A daily job moves expired batches to quarantine and writes movements.", "Near-expiry window is configurable per product class (default 90 days)."],
    "WAREHOUSE in scope.", "-", ["NEW:quarantineStock"], ["WH-19", "WH-66", "WH-67", "WH-69", "WH-56", "OA-19", "SA-06"])
add("FR-INV-07", "WF4", "Inter-warehouse transfers", "WAREHOUSE, ADMIN",
    "Stock moves between warehouses through request, dispatch, in-transit and receipt; in-transit stock stays accounted.",
    ["Dispatch decrements source and records in-transit; receipt increments destination; a quantity mismatch creates a discrepancy record, not a silent correction.", "Submitting the same dispatch or receipt twice has no extra effect (idempotent)."],
    "Source warehouse scope for dispatch; destination scope for receipt.", "Quantities within available; same batch identity preserved.",
    ["stockTransfers", "createStockTransfer", "receiveTransferReceipt"], ["WH-47", "WH-59", "WH-48", "WH-49", "WH-58", "WH-NEW-01", "WH-NEW-02", "WH-NEW-04", "OA-45", "SA-58"])
add("FR-INV-08", "WF4", "Physical audit and cycle count", "WAREHOUSE, ADMIN",
    "Counts are scheduled and recorded per location/batch; variances generate adjustments through FR-INV-05.",
    ["A count session freezes the displayed expected quantity at start.", "Variances are not applied until approved."],
    "WAREHOUSE; approval ADMIN.", "-", ["NEW:startStockAudit", "NEW:submitStockCount"], ["WH-18", "WH-71", "SA-59"])
add("FR-INV-09", "WF4", "Low-stock alerts and reorder floors", "WAREHOUSE, ADMIN",
    "Reorder floors per product and warehouse raise alerts and feed purchase suggestions.",
    ["An alert appears when available <= floor and clears when above.", "Floors are editable with audit."],
    "WAREHOUSE view; ADMIN edit.", "Floor >= 0.", ["NEW:reorderFloors"], ["WH-20", "WH-23", "OA-46", "SA-56"])
add("FR-INV-10", "WF4", "Pick, verify and pack", "WAREHOUSE",
    "Pickers work a FEFO-ordered picking list, verify items by scan or manual confirm, and pack into cartons ready for challan/invoice.",
    ["A scanned batch that is not on the allocation is rejected.", "Packing records cartons and weights; discrepancies return the line to allocation.", "Status moves CONFIRMED -> PICKING -> PACKED."],
    "WAREHOUSE in scope.", "Barcode format, quantity <= allocated.", ["allocateFefoAndPackOrder"],
    ["WH-25", "WH-26", "WH-27", "WH-28", "WH-73", "WH-76", "WH-77", "WH-78", "WH-51", "OA-48", "OA-49", "WH-57"])
add("FR-INV-11", "WF4", "Warehouse-scope enforcement", "System",
    "Every query, mutation, export, search and notification filters by the caller's warehouse scope in the backend.",
    ["Automated tests per operation prove a WAREHOUSE user of warehouse A gets zero data of warehouse B.", "Aggregations (counts, totals) are scope-filtered too."],
    "Backend policy layer.", "-", ["NEW:scopePolicy"], ["WH-SELECT", "WH-01"])

# ------------------------------------------------------------------ WF5
add("FR-ORD-01", "WF5", "Product master", "WAREHOUSE, ADMIN, SUPER_ADMIN",
    "Products, categories and manufacturers are maintained with HSN, GST rate, pack size, scheme-eligibility and a source/verification note; no clinical advice fields exist.",
    ["Each product has a source and verified-by/verified-at; unverified products are not orderable.", "No field or screen offers clinical recommendations, dosing or substitution advice."],
    "WAREHOUSE/ADMIN edit; SUPER_ADMIN master data.", "HSN and GST rate valid; pack size > 0.",
    ["products", "upsertProduct", "categoriesAndManufacturers"], ["WH-02", "WH-03", "WH-04", "WH-05", "WH-06", "WH-07", "OA-17", "OA-40", "SA-45", "SA-46", "SA-48", "SA-49", "SA-50"])
add("FR-ORD-02", "WF5", "Catalogue browse and search for chemists", "SHOPKEEPER (VERIFIED)",
    "Verified chemists browse, search and filter the catalogue and see trade price, schemes and availability; unverified users see no price.",
    ["Search returns results scoped to products orderable from the chemist's serving warehouse.", "Trade price is computed by the backend per shop, scheme and date; the client never supplies price.", "Availability is shown as in-stock / low / out, without exposing other warehouses' stock."],
    "SHOPKEEPER VERIFIED only.", "Query length, pagination limit.", ["products", "categoriesAndManufacturers", "favouriteMedicines"],
    ["RS-01", "RS-02", "RS-03", "RS-04", "RS-05", "RS-06", "RS-07", "RS-08", "RET-CAT-04", "RET-CAT-08", "RS-NEW-03"])
add("FR-ORD-03", "WF5", "Cart", "SHOPKEEPER (VERIFIED)",
    "The cart is persisted server-side, validates pack multiples and min/max quantities, and shows indicative prices only.",
    ["Cart survives app restart and device change.", "Quantity not meeting pack multiple is rejected with the allowed values."],
    "SHOPKEEPER own cart.", "Quantity integer > 0.", ["NEW:cartItems", "NEW:setCartItem"], ["RS-09", "RS-10", "RS-11"])
add("FR-ORD-04", "WF5", "Server-side quote at checkout", "SHOPKEEPER",
    "Checkout obtains a quote: final unit prices, scheme effects, GST, delivery charge (if any), serving warehouse and credit/payment feasibility, valid for a limited time.",
    ["Totals are computed in Decimal with explicit GST split (CGST+SGST or IGST by place of supply).", "A quote expires after 10 minutes (PROPOSED); placing against an expired quote re-quotes and asks the user to confirm changed totals."],
    "SHOPKEEPER VERIFIED.", "Delivery address belongs to the shop.", ["NEW:quoteOrder"], ["RS-11", "RS-12", "RET-ORD-03", "RET-ORD-04", "RET-ORD-05", "RET-ORD-06"])
add("FR-ORD-05", "WF5", "Idempotent order placement", "SHOPKEEPER, ADMIN (on behalf)",
    "Placing an order validates KYC gate, price, availability, credit and payment terms, reserves FEFO stock and creates the order in one transaction.",
    ["Repeating the request with the same idempotency key and payload returns the same order and creates nothing new.", "Same key with a different payload is rejected (conflict).", "If any step fails nothing is persisted: no order, reservation or credit exposure.", "The order stores the price, tax, credit decision and warehouse snapshot."],
    "SHOPKEEPER own shop; ADMIN on behalf with reason (audited).", "Required idempotency key (UUID); line quantities; address.",
    ["createOrder"], ["RS-13", "RS-14", "RET-ORD-07"])
add("FR-ORD-06", "WF5", "Order lifecycle", "All order actors",
    "Orders follow PLACED -> CONFIRMED -> PICKING -> PACKED -> INVOICED -> DISPATCHED -> DELIVERED -> CLOSED, with CANCELLED and PARTIALLY_FULFILLED branches; each transition names the allowed actor and writes an audit event.",
    ["An invalid transition (for example DELIVERED -> PICKING) is rejected.", "Only WAREHOUSE can move PICKING/PACKED, only DELIVERY can move to DELIVERED (through POD), ADMIN can intervene with reason."],
    "Transition table in the permission catalogue.", "-", ["orders"], ["RS-15", "RS-16", "RS-17", "RS-18", "RS-19", "RET-ORD-09", "RET-ORD-13", "OA-02", "OA-03", "OA-04", "OA-28", "WH-22", "WH-68", "WH-72", "WH-74", "SA-07", "SA-60", "SA-40"])
add("FR-ORD-07", "WF5", "Cancellation and amendment", "SHOPKEEPER, ADMIN, WAREHOUSE",
    "An order can be cancelled or reduced before picking starts; after that only ADMIN can cancel with reason and the effect on stock is explicit.",
    ["Cancel releases reservations and credit exposure atomically.", "After PACKED, cancel creates a return-to-stock task rather than deleting allocations."],
    "SHOPKEEPER before PICKING; ADMIN afterwards.", "Reason required for ADMIN.", ["NEW:cancelOrder"], ["RS-16", "WH-79", "OA-47"])
add("FR-ORD-08", "WF5", "Order exception and review queue", "ADMIN, WAREHOUSE",
    "Orders blocked by credit, stock shortage, licence hold or address issues land in an exception queue with the reason and allowed actions.",
    ["Each exception shows its cause and the actions available to the viewer's role.", "Resolving an exception is audited."],
    "ADMIN; WAREHOUSE for stock shortages.", "-", ["orders"], ["OA-47", "WH-79", "OA-04"])
add("FR-ORD-09", "WF5", "Reorder and favourites", "SHOPKEEPER",
    "Chemists reorder previous items and keep favourites; reorder re-quotes at current price and availability.",
    ["Reorder never reuses old prices.", "Out-of-stock lines are flagged, not silently dropped."],
    "SHOPKEEPER VERIFIED.", "-", ["favouriteMedicines", "NEW:reorderFromOrder"], ["RS-NEW-03", "RS-NEW-04", "RET-ORD-14", "RET-ORD-12"])
add("FR-ORD-10", "WF5", "Schemes and offers", "ADMIN, SUPER_ADMIN; SHOPKEEPER (view)",
    "Trade schemes (bonus quantity, discount) are defined with validity and eligibility and applied by the backend; offers are visible to eligible chemists.",
    ["A scheme applies only inside its validity window and eligibility.", "Bonus quantity comes from stock like any other line (FEFO) and appears on the invoice."],
    "ADMIN/SUPER_ADMIN define; SHOPKEEPER views.", "Percent 0-100; Decimal; date range.", ["NEW:schemes"], ["RS-07", "RS-06"],
    open_q="Scheme data model is not specified by the source beyond screen titles (OQ-07).")

# ------------------------------------------------------------------ WF6
add("FR-DLV-01", "WF6", "Trip planning and rider assignment", "ADMIN, WAREHOUSE",
    "Packed orders are grouped into trips and assigned to a verified, on-duty rider in the same warehouse scope.",
    ["Assigning an unverified or off-duty rider fails.", "Reassignment keeps the history and notifies both riders.", "A trip lists stops with order, address and COD amount."],
    "ADMIN and WAREHOUSE in scope.", "Rider verified; stops belong to the warehouse.", ["assignDeliveryBoy"],
    ["OA-14", "OA-49", "WH-29", "WH-50", "WH-51", "SA-62", "OA-31"])
add("FR-DLV-02", "WF6", "Rider duty and trip offers", "DELIVERY",
    "Riders set availability and accept or decline trip offers within a time limit.",
    ["Declining or timeout returns the trip to the queue.", "A rider can hold at most the configured number of active trips."],
    "DELIVERY self.", "-", ["riderTripsAndEarnings", "NEW:respondToTripOffer"], ["DEL-05", "DEL-07", "DB-02", "DB-01", "DB-03"])
add("FR-DLV-03", "WF6", "Warehouse handover and pickup verification", "WAREHOUSE, DELIVERY",
    "At handover the rider verifies cartons against the manifest; both parties confirm and the order moves to DISPATCHED.",
    ["Carton count mismatch blocks dispatch until resolved.", "Handover record stores both identities and a timestamp."],
    "WAREHOUSE and the assigned DELIVERY only.", "Carton ids match the trip.", ["NEW:confirmHandover"], ["DB-04", "DB-05", "WH-52", "WH-53"])
add("FR-DLV-04", "WF6", "In-transit milestones", "DELIVERY",
    "The rider records milestones (departed, arrived, delivered, failed) with timestamps and optional location; the chemist and admins see the status.",
    ["Milestone writes are idempotent by (stop, milestone).", "Offline-created milestones sync later with their original capture time and are marked as synced late."],
    "Assigned DELIVERY only.", "Order of milestones validated.", ["NEW:recordMilestone", "deliveryStatusUpdated"], ["DB-06", "DB-07", "DB-08", "DB-09", "DB-10", "RS-17", "RS-19", "OA-15"])
add("FR-DLV-05", "WF6", "Item and recipient verification", "DELIVERY",
    "At the shop the rider confirms items against the challan and verifies the recipient.",
    ["Recipient name and role are mandatory; item shortages are recorded line by line.", "A shortage creates a delivery discrepancy that flows to returns/credit handling."],
    "Assigned DELIVERY.", "Quantities <= ordered.", ["NEW:recordDeliveryVerification"], ["DB-11", "DEL-20"])
add("FR-DLV-06", "WF6", "Proof of delivery and completion", "DELIVERY",
    "A delivery is completed only with a valid POD: recipient name, signature or OTP, photo (shop/stamp) and timestamp; location is recorded when permitted.",
    ["The server rejects completion without a valid POD (missing signature/OTP or photo).", "POD artefacts are stored privately and linked immutably to the stop.", "Resubmitting the same POD for the same stop is idempotent."],
    "Assigned DELIVERY only.", "File type/size, OTP validity, non-empty recipient name.", ["submitDeliveryPod"], ["DB-12", "DB-13", "DB-14", "DEL-08"],
    open_q="Exact POD combination (signature AND photo vs OTP alternative) is PROPOSED (OQ-08).")
add("FR-DLV-07", "WF6", "Failed delivery and return to warehouse", "DELIVERY, ADMIN",
    "A failed attempt records a reason code and evidence; the stop is rescheduled or returned to the warehouse, where stock handling follows returns rules.",
    ["Failure requires a reason code from a list and optional photo.", "Return to warehouse is confirmed by WAREHOUSE before stock is re-entered."],
    "DELIVERY records; WAREHOUSE confirms.", "Reason code list.", ["NEW:recordFailedDelivery"], ["DB-15", "DEL-26", "OA-51"])
add("FR-DLV-08", "WF6", "Collection at delivery and rider settlement", "DELIVERY, WAREHOUSE",
    "Riders record cash/UPI collected against invoices and hand it over; warehouse confirms the handover total.",
    ["Each collection posts a payment with an idempotency key (FR-FIN-03).", "Handover difference is recorded and flagged, never netted."],
    "DELIVERY for own trip; WAREHOUSE confirms.", "Decimal amounts; method list.", ["recordPayment", "NEW:confirmCashHandover"], ["DB-16", "DB-17", "DB-18", "DB-19", "OA-50"])
add("FR-DLV-09", "WF6", "Delivery monitoring and SLA", "ADMIN, SUPER_ADMIN",
    "Admins monitor trips, delays and POD status with SLA settings.",
    ["Delayed trips (past the SLA window) are highlighted with the cause when known.", "POD artefacts are viewable by authorised roles only and each view is audited."],
    "ADMIN, SUPER_ADMIN in scope.", "-", ["orders", "NEW:deliveryMonitor"], ["OA-15", "OA-16", "OA-50", "SA-08", "SA-61", "SA-79", "SA-62"])
add("FR-DLV-10", "WF6", "Rider offline mode", "DELIVERY",
    "The rider app works through connectivity loss: trip data is cached, actions are queued and synced with conflict rules.",
    ["Queued actions replay in order and idempotently on reconnect.", "A conflicting server state (trip reassigned) is shown to the rider and the action is not applied."],
    "DELIVERY.", "-", ["NEW:syncQueue"], ["DEL-12", "SYS-02"])
add("FR-DLV-11", "WF6", "Rider earnings view", "DELIVERY",
    "Riders view trips and earnings summaries; payroll is out of scope.",
    ["Figures derive from completed trips only."], "DELIVERY self.", "-", ["riderTripsAndEarnings"], ["DB-NEW-03", "DB-20", "DB-21"])

# ------------------------------------------------------------------ WF7
add("FR-RET-01", "WF7", "Pre-invoice challan return", "WAREHOUSE, DELIVERY",
    "Goods refused or returned before an invoice exists are processed as a challan return: no GST credit note, stock re-entered by disposition, challan quantities adjusted.",
    ["A challan return cannot reference an invoice.", "It never produces a credit note or ledger credit."],
    "WAREHOUSE in scope.", "Quantities <= challan.", ["createReturnRequest"], ["WH-32", "WH-41", "DEL-26"])
add("FR-RET-02", "WF7", "Post-invoice sales return", "SHOPKEEPER, WAREHOUSE, ADMIN",
    "After an invoice exists, the chemist requests a sales return; the warehouse inspects; approved quantities produce a GST credit note and stock disposition.",
    ["Request is allowed only within the return window (default 7 days, PROPOSED) and for delivered quantities.", "Approved quantity <= invoiced - already returned.", "A credit note is issued only for approved quantities and references the invoice and batch."],
    "SHOPKEEPER requests own invoices; WAREHOUSE inspects; ADMIN approves.", "Reason code; window; quantity bounds.",
    ["createReturnRequest", "returnRequests"], ["RET-FIN-11", "RET-FIN-12", "RET-FIN-13", "WH-36", "WH-42", "SA-65", "OA-54"],
    open_q="Return window and eligibility by product class are not in the source (OQ-09).")
add("FR-RET-03", "WF7", "Return disposition", "WAREHOUSE",
    "Returned goods are restocked, quarantined or destroyed by explicit disposition; expired or temperature-breached goods are never restocked.",
    ["Restock posts to the original batch only if it remains eligible.", "Destruction records witness and quantity."],
    "WAREHOUSE in scope.", "Disposition list.", ["NEW:dispositionReturn"], ["WH-36", "WH-69", "WH-67"])
add("FR-RET-04", "WF7", "Credit note lifecycle", "ADMIN, SUPER_ADMIN, WAREHOUSE (view)",
    "GST credit notes are numbered in sequence, immutable once issued, and post a ledger credit.",
    ["Issuing creates the credit note and ledger entry in one transaction.", "A mistake is corrected by a new document, not an edit."],
    "ADMIN/SUPER_ADMIN issue; WAREHOUSE views.", "GST split mirrors the invoice.", ["issueCreditNote"], ["WH-37", "WH-43", "SA-66", "SA-NEW-06", "OA-54"])
add("FR-RET-05", "WF7", "Transfer and receipt discrepancy reporting", "WAREHOUSE, ADMIN",
    "Discrepancies from transfers and receipts are reported and tracked to closure.",
    ["Each discrepancy has owner, status and resolution reason."], "WAREHOUSE, ADMIN in scope.", "-", ["NEW:discrepancyReport"], ["WH-58", "OA-43"])

# ------------------------------------------------------------------ WF8
add("FR-FIN-01", "WF8", "GST invoice generation", "WAREHOUSE, ADMIN",
    "An invoice is generated from packed, batch-allocated order lines with HSN, GST rate, CGST+SGST or IGST by place of supply, and a unique sequential number per series and financial year.",
    ["Invoice lines list batch and expiry.", "Numbers are unique and sequential within a series; generation is idempotent per order.", "An issued invoice is immutable; cancellation uses a credit note.", "Rounding follows a documented rule and totals equal the sum of lines."],
    "WAREHOUSE, ADMIN in scope.", "Order is PACKED; GSTIN present when required.", ["generateGstInvoice"],
    ["WH-33", "WH-34", "WH-35", "WH-83", "WH-84", "WH-85", "OA-52", "SA-63"])
add("FR-FIN-02", "WF8", "Delivery challan", "WAREHOUSE, ADMIN",
    "A delivery challan accompanies the goods when delivery precedes invoicing.",
    ["Challan is sequentially numbered and immutable once issued.", "Challan lines reference batches."], "WAREHOUSE, ADMIN in scope.", "Order is PACKED.", ["generateDeliveryChallan"],
    ["WH-30", "WH-31", "WH-80", "WH-81", "WH-82", "OA-53", "SA-64", "RET-FIN-03"])
add("FR-FIN-03", "WF8", "Payment recording and allocation", "SHOPKEEPER, DELIVERY, ADMIN, WAREHOUSE",
    "Payments (cash, UPI, bank transfer with UTR, cheque) are recorded with an idempotency key and allocated to invoices; overpayment becomes an advance.",
    ["Retrying a payment with the same key records it once.", "Allocation cannot exceed an invoice's outstanding amount; the remainder is an advance, never lost.", "All amounts are Decimal INR."],
    "Role-bounded: DELIVERY for collections on own trip; SHOPKEEPER initiates; ADMIN/WAREHOUSE record offline payments.", "Amount > 0; UTR format; method list.",
    ["recordPayment"], ["RET-FIN-05", "RET-FIN-06", "WH-39", "WH-44", "OA-20", "OA-55"])
add("FR-FIN-04", "WF8", "Bank and UTR reconciliation", "ADMIN, SUPER_ADMIN, WAREHOUSE",
    "Bank credits are matched to recorded payments by UTR and amount; mismatches enter a queue.",
    ["A matched payment becomes RECONCILED and cannot be edited.", "Mismatch resolution is audited."], "ADMIN, SUPER_ADMIN, WAREHOUSE.", "UTR uniqueness.",
    ["reconcilePaymentUtr"], ["WH-60", "OA-62", "SA-67", "SA-NEW-07"])
add("FR-FIN-05", "WF8", "Immutable ledger", "System",
    "Invoices, payments, credit notes and adjustments post ledger entries that are never updated or deleted; corrections are reversing entries; balances are derived.",
    ["The database rejects UPDATE/DELETE on ledger rows for the application role.", "Sum of entries per shop equals outstanding shown in every screen and report."],
    "System; read by role scope.", "Debit/credit balance per posting.", ["retailerLedger"], ["RS-26", "RS-27", "OA-27", "OA-57", "WH-40", "WH-46", "SA-17"])
add("FR-FIN-06", "WF8", "Outstanding, ageing and collections", "ADMIN, SUPER_ADMIN",
    "Outstanding and ageing reports by shop and bucket drive collections follow-up.",
    ["Totals reconcile to the ledger.", "Reports are scope-filtered and exportable with audit."], "ADMIN, SUPER_ADMIN.", "-", ["paymentCollectionReports"],
    ["OA-10", "OA-59", "SA-73", "SA-68", "OA-56", "RS-24"])
add("FR-FIN-07", "WF8", "Advance payments", "ADMIN, WAREHOUSE, SHOPKEEPER",
    "Advances are recorded, shown as credit and applied to later invoices.",
    ["Advance application creates ledger entries and is auditable."], "ADMIN, WAREHOUSE record; SHOPKEEPER views.", "Decimal.", ["recordPayment"],
    ["WH-38", "WH-45", "RET-FIN-10"])
add("FR-FIN-08", "WF8", "Chemist invoices, statements and receipts", "SHOPKEEPER",
    "Chemists list, view and download their invoices, challans, payments and statements; documents match the issued originals.",
    ["PDF output is rendered from the stored invoice record and is byte-stable for the same record.", "A chemist sees only their own shop's documents."],
    "SHOPKEEPER own shop.", "-", ["orders", "retailerLedger"], ["RS-20", "RS-21", "RS-23", "RS-26", "RS-27", "RET-FIN-02", "RET-FIN-03", "RET-FIN-06", "RET-FIN-08"])
add("FR-FIN-09", "WF8", "GST reporting", "ADMIN, SUPER_ADMIN",
    "GST summary reports aggregate issued invoices and credit notes by period and rate and reconcile to the ledger.",
    ["Report totals equal sums of posted documents.", "Filing portals and e-way bill integrations are out of scope for V1."], "ADMIN, SUPER_ADMIN.", "Period.", ["gstSummaryReport"],
    ["OA-24", "SA-18"])
add("FR-FIN-10", "WF8", "Tax settings", "SUPER_ADMIN",
    "GST rates, HSN mappings and numbering series are configured with effective dates; changes never alter issued documents.",
    ["A rate change applies only to documents dated on or after its effective date.", "Changes are audited."], "SUPER_ADMIN.", "Rate 0-100 with two decimals.",
    ["updateTaxAndSystemSettings"], ["SA-22"])

# ------------------------------------------------------------------ WF9
add("FR-PUB-01", "WF9", "Public marketing pages", "Public",
    "Public pages describe the business, ordering process and audiences without authentication, prices or personal data.",
    ["Pages are served without a session and are cacheable.", "No trade price, stock level or customer data appears."], "PUBLIC.", "-", ["organizationProfile"],
    ["PUB-01", "PUB-02", "PUB-03", "PUB-12", "PUB-13", "PUB-GUEST"])
add("FR-PUB-02", "WF9", "Public product and brand information", "Public",
    "Public catalogue pages show governed product, brand and manufacturer information only (no price, no clinical advice).",
    ["Only fields flagged public and verified in the product master are exposed."], "PUBLIC.", "-", ["NEW:publicCatalogue"],
    ["PUB-04", "PUB-05", "PUB-06", "PUB-07", "PUB-08", "PUB-09", "PUB-10", "PUB-11"])
add("FR-PUB-03", "WF9", "Partner enquiry and contact", "Public",
    "Visitors submit partnership or contact enquiries that reach admins.",
    ["Submissions are validated, rate-limited per IP and stored; an ADMIN is notified.", "No automatic reply promises delivery or pricing."], "PUBLIC.", "Name, phone/email, message length; honeypot/captcha.",
    ["submitPartnerEnquiry"], ["PUB-15", "PUB-16"])
add("FR-PUB-04", "WF9", "Public delivery tracking", "Public",
    "A recipient can track a delivery with a tokenised link and reference without signing in.",
    ["The token is unguessable and expires; the page shows status only, no personal or financial data."], "PUBLIC with token.", "Token validity.", ["NEW:trackDeliveryPublic"], ["PUB-14"],
    open_q="Whether public tracking is wanted in V1 is not stated in the source (OQ-10).")
add("FR-PUB-05", "WF9", "Legal and FAQ pages", "Public",
    "Terms, privacy, refund and shipping policies and FAQ are available publicly and from the app.",
    ["Version and effective date are shown.", "Content is maintained by SUPER_ADMIN and changes are audited."], "PUBLIC read.", "-", ["NEW:legalDocuments"],
    ["PUB-17", "PUB-18", "PUB-19", "PUB-20", "PUB-21", "PUB-22", "PUB-23", "PUB-24"])

# ------------------------------------------------------------------ WF10
add("FR-COM-01", "WF10", "In-app notifications", "All authenticated users",
    "Users receive notifications for relevant events with detail, read state and per-category preferences.",
    ["A notification is created in the same transaction as the event that causes it (outbox pattern).", "Users can mark read/unread and set preferences; critical security notices cannot be disabled."],
    "Self only; scope-filtered.", "-", ["notificationsInbox", "NEW:updateNotificationPreferences"],
    ["COM-01", "COM-02", "COM-03", "COM-04", "COM-05", "COM-06", "SA-23", "SA-75", "OA-25", "RET-ACC-01", "DEL-10", "OA-NEW-05"])
add("FR-COM-02", "WF10", "Push and external channels", "System",
    "Push notifications go to the Expo app; email/SMS channels are optional and disabled until a provider is approved.",
    ["Delivery attempts and failures are recorded.", "No message contains secrets or full financial detail."], "System.", "-", ["NEW:notificationDelivery"], ["COM-04"],
    open_q="Providers and templates are not in the source (OQ-03).")
add("FR-COM-03", "WF10", "Support tickets and help", "All authenticated users, ADMIN",
    "Users raise and follow support tickets and read help articles; admins triage tickets.",
    ["A ticket has category, priority, owner and status with timeline.", "Users see only their own tickets; admins see tickets in scope."], "Self; ADMIN in scope.", "Message length, attachment limits.",
    ["helpAndSupportTickets"], ["SUP-00", "SUP-01", "SUP-02", "SUP-03", "SUP-04", "SUP-05", "RS-31", "RET-ACC-03", "RET-ACC-04", "RET-ACC-05", "RET-ACC-13", "SHR-NEW-03", "SHR-NEW-04", "SHR-NEW-05", "SA-81", "DEL-13"])
add("FR-COM-04", "WF10", "Announcements", "ADMIN, SUPER_ADMIN",
    "Admins publish announcements to audiences (role, warehouse) with start and end dates.",
    ["Audience targeting is enforced server-side.", "Expired announcements disappear."], "ADMIN in scope; SUPER_ADMIN global.", "Audience non-empty.", ["NEW:announcements"], ["OA-61", "SA-76"])
add("FR-COM-05", "WF10", "System states", "All clients",
    "Clients show maintenance, offline and update-required states driven by backend flags and connectivity.",
    ["Update-required blocks the app until updated when the server marks the version unsupported.", "Offline state keeps read-only cached data and explains what is queued."], "All.", "-", ["NEW:clientConfig"], ["SYS-01", "SYS-02", "SYS-03", "RET-10"])

# ------------------------------------------------------------------ WF11
add("FR-GOV-01", "WF11", "Audit log", "SUPER_ADMIN, ADMIN",
    "An append-only audit log records who did what to which record, when, from where, with before/after values and correlation id.",
    ["The application database role cannot update or delete audit rows.", "Secrets, password hashes and full document contents are never stored in audit values.", "Every stock, ledger, payment, credit, KYC and permission mutation produces an audit event in the same transaction."],
    "SUPER_ADMIN all; ADMIN in scope.", "-", ["auditLogs"], ["SA-19"])
add("FR-GOV-02", "WF11", "Dashboards with real data", "All staff roles",
    "Dashboards show KPIs computed from the database; when there is no data they show an explicit empty state.",
    ["No KPI value is hard-coded or randomly generated.", "Each KPI states its definition and as-of time."], "Role- and scope-filtered.", "-", ["NEW:dashboardMetrics"],
    ["OA-01", "OA-63", "SA-01", "SA-02", "SA-16", "SA-28", "SA-29", "SA-03", "WH-01", "SA-69"])
add("FR-GOV-03", "WF11", "Reports and exports", "ADMIN, SUPER_ADMIN, WAREHOUSE",
    "Reports can be filtered and exported (CSV/PDF) asynchronously within scope.",
    ["Exports run as jobs with status; files expire after 24 h.", "Each export is audited with filter and row count."], "Role- and scope-filtered.", "Date range limits; row cap.",
    ["NEW:createExport"], ["OA-58", "SA-70", "OA-21", "SA-71", "SA-72", "SA-74", "OA-23", "OA-60", "WH-54", "WH-55", "WH-56", "WH-57", "WH-NEW-04"])
add("FR-GOV-04", "WF11", "System settings", "SUPER_ADMIN",
    "System, credit-policy, delivery/SLA and notification settings are validated, versioned and audited.",
    ["Each setting has type, range and default; invalid values are rejected.", "A change records previous value, new value, actor and time."], "SUPER_ADMIN.", "Per-setting schema.",
    ["updateTaxAndSystemSettings"], ["SA-20", "SA-78", "SA-79", "SA-23"])
add("FR-GOV-05", "WF11", "Organisation, branch and company profile", "SUPER_ADMIN",
    "Company legal profile, branches and organisation records are maintained.",
    ["Legal identifiers are validated; changes are audited."], "SUPER_ADMIN.", "GSTIN, PAN, address.", ["organizationProfile", "NEW:upsertOrganization"],
    ["SA-30", "SA-31", "SA-32", "SA-77"], open_q="Single organisation vs several in V1 is unresolved: API-00 has one profile operation, SA-30 is a directory (OQ-11).")
add("FR-GOV-06", "WF11", "Operational health and security views", "SUPER_ADMIN",
    "Health, integrations, backup status and security settings are shown read-only; recovery actions are performed outside the product in V1.",
    ["Health reflects real checks (database, cache, queue).", "No screen triggers a restore."], "SUPER_ADMIN.", "-", ["NEW:systemHealth"], ["SA-24", "SA-25", "SA-26", "SA-27"])
add("FR-GOV-07", "WF11", "Seed and bulk import (non-production)", "Engineering",
    "Bulk seed import exists only for non-production environments and is disabled in production.",
    ["The operation returns a configuration error in production.", "It writes only to the isolated test database in Phase 6."], "SUPER_ADMIN in non-production only.", "-", ["bulkSeedImport"], [])
