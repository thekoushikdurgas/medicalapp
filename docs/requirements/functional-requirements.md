# Functional requirements (Phase 1)

Status of every requirement: `APPROVED` (owner approval 2026-12-23; thresholds marked PROPOSED were approved as configurable defaults). Nothing here is implemented (`DOCUMENTED_ONLY`).
Data: `functional-requirements.csv`; authored in `scripts/phase1/requirements_data.py`; checked by `p1_03_requirements.py` against the frozen manifest and API-00.

## Common rules (apply to every requirement)

1. The backend decides authorisation, pricing, stock, credit, financial and warehouse-scope outcomes; clients display only.
2. Money is Decimal with explicit currency (INR) and tax metadata; timestamps are timezone-aware.
3. Mutations of stock, ledger or payments are transactional, audited and idempotent when retried.
4. Every screen implements loading, empty, error, success and permission-denied states, and offline where the app supports it (NFR-UX-01).
5. No operation, table, screen or integration listed here is claimed to exist. `NEW:` operations must be defined in Phase 2; operations without `NEW:` are named in API-00 (itself `DOCUMENTED_ONLY`).
6. Numeric thresholds marked PROPOSED come from nowhere in the source; they are defaults for you to confirm or change.

## Index

| Workflow | Title | Origin | Requirements |
|---|---|---|---|
| WF0 | Identity, access and account | added by Phase 0, approved 2026-12-23 | 10 |
| WF1 | Chemist and rider onboarding / KYC | approved (v1-domain-workflows.md) | 7 |
| WF2 | Credit | approved (v1-domain-workflows.md) | 4 |
| WF3 | Procurement | approved (v1-domain-workflows.md) | 6 |
| WF4 | Inventory, FEFO and warehouse operations | approved (v1-domain-workflows.md) | 11 |
| WF5 | Catalogue and orders | approved (v1-domain-workflows.md) | 10 |
| WF6 | Delivery and proof of delivery | approved (v1-domain-workflows.md) | 11 |
| WF7 | Returns and credit notes | approved (v1-domain-workflows.md) | 5 |
| WF8 | Finance, invoices, payments and ledger | approved (v1-domain-workflows.md) | 10 |
| WF9 | Public site | added by Phase 0, approved 2026-12-23 | 5 |
| WF10 | Communications, support and system states | added by Phase 0, approved 2026-12-23 | 5 |
| WF11 | Governance, reporting and settings | added by Phase 0, approved 2026-12-23 | 7 |
| | **Total** | | **91** |

## WF0 Identity, access and account

### FR-IAM-01 Credential login

- **Actors:** All roles
- **Requirement:** A user signs in with identifier and password and receives a short-lived access token plus a rotating refresh token that carry role, scopes and session id.
- **Acceptance criteria:**
  1. Given valid credentials and an ACTIVE account, the response contains access and refresh tokens and the user's role and scope list.
  2. Given wrong credentials or an unknown identifier, the response is the same generic error (no account enumeration) and the attempt is audited.
  3. After 5 consecutive failures within 15 minutes the identifier is locked for 15 minutes (thresholds configurable, defaults are PROPOSED).
  4. A SHOPKEEPER whose KYC is not VERIFIED can sign in but receives only the `onboarding` scope (FR-ONB-05).
- **Authorisation:** PUBLIC (unauthenticated) may call it; tokens never grant more than the role's scopes.
- **Validation:** Identifier format, password presence; no client-side role claims accepted.
- **Special states:** locked, expired-session, inactive-account, access-denied
- **API:** `loginWithCredentials`, `refreshAccessToken`
- **Screens:** `AUTH-01`, `AUTH-02`, `AUTH-03`, `MOB-02`, `DEL-03`, `AUTH-09`, `AUTH-10`

### FR-IAM-02 One-time passcode verification

- **Actors:** All roles, guests
- **Requirement:** OTP verifies phone/email at registration and second-factor steps; OTPs are single-use, expire in 5 minutes and are rate limited.
- **Acceptance criteria:**
  1. A correct unexpired OTP completes the step exactly once; a replay is rejected.
  2. Resend is limited (3 per 15 minutes per identifier) and each send is audited without storing the code in plain text.
- **Authorisation:** PUBLIC for registration OTP; authenticated for step-up.
- **Validation:** 6-digit numeric code; attempt counter; constant-time compare.
- **API:** `verifyOtp`
- **Screens:** `AUTH-05`, `MOB-02`, `AUTH-11`
- **Open question:** OTP delivery channel and provider (SMS/email) are not specified in the source; needs an owner decision (OQ-03).

### FR-IAM-03 Password reset

- **Actors:** All roles
- **Requirement:** A user can reset a forgotten password by a single-use time-limited link or OTP; completion revokes all existing sessions.
- **Acceptance criteria:**
  1. A reset token works once and expires after 30 minutes; reuse is rejected.
  2. After reset every refresh token of that user is revoked.
- **Authorisation:** PUBLIC for request; token holder for completion.
- **Validation:** Password policy: min 12 chars, breached-password check optional; no hint of whether the account exists.
- **API:** `NEW:requestPasswordReset`, `NEW:completePasswordReset`
- **Screens:** `AUTH-06`, `AUTH-07`

### FR-IAM-04 Session management

- **Actors:** All authenticated users
- **Requirement:** Users see their active sessions and can revoke one or all; admins can revoke any user's sessions in scope.
- **Acceptance criteria:**
  1. Revoking a session makes its refresh token unusable immediately and the access token unusable within its TTL (max 15 minutes).
  2. Revocation is audited with actor, target session and reason.
- **Authorisation:** Self for own sessions; SUPER_ADMIN for any user; ADMIN for users in own scope.
- **Validation:** Session id ownership checked server-side.
- **API:** `activeSessions`, `revokeSession`
- **Screens:** `SA-44`, `SHR-NEW-01`

### FR-IAM-05 Staff user administration

- **Actors:** SUPER_ADMIN, ADMIN
- **Requirement:** Staff accounts (ADMIN, WAREHOUSE, DELIVERY) are created, edited, deactivated and reactivated; deactivation revokes sessions.
- **Acceptance criteria:**
  1. SUPER_ADMIN can create any staff role; ADMIN can create only WAREHOUSE and DELIVERY users and only inside own scope.
  2. A deactivated user cannot sign in and all sessions are revoked immediately.
  3. Every create/edit/deactivate writes an audit event with before/after (secrets and hashes excluded).
- **Authorisation:** Role-bounded as stated; nobody can edit own role or scope.
- **Validation:** Unique identifier; role in the fixed five-role set; scope required for WAREHOUSE and DELIVERY.
- **API:** `users`, `createUser`, `NEW:updateUser`, `NEW:deactivateUser`
- **Screens:** `SA-11`, `SA-12`, `SA-13`, `OA-11`, `OA-12`, `OA-13`, `SA-43`, `SA-42`, `OA-31`

### FR-IAM-06 Role and permission management

- **Actors:** SUPER_ADMIN
- **Requirement:** The five roles are fixed; SUPER_ADMIN manages permission groups and scope assignments (sub-role style groups are permission sets, never new roles).
- **Acceptance criteria:**
  1. The API refuses creation of a sixth role.
  2. A permission change takes effect on the next token refresh and is audited.
  3. SUPER_ADMIN cannot remove their own SUPER_ADMIN permissions.
- **Authorisation:** SUPER_ADMIN only.
- **Validation:** Permission codes must exist in the permission catalogue.
- **API:** `rolesWithPermissions`, `updateRolePermissions`
- **Screens:** `SA-14`, `SA-15`, `SA-41`

### FR-IAM-07 Warehouse and branch scope assignment

- **Actors:** SUPER_ADMIN, ADMIN
- **Requirement:** WAREHOUSE and DELIVERY users, and ADMIN users where applicable, are bound to one or more warehouses/branches; the backend filters every read and rejects every write outside that scope.
- **Acceptance criteria:**
  1. A WAREHOUSE user assigned to warehouse A receives no rows, counts or search hits from warehouse B in any query.
  2. A write that references an out-of-scope warehouse id returns an authorisation error and an audit event; it never partially applies.
- **Authorisation:** SUPER_ADMIN assigns any scope; ADMIN assigns within own scope.
- **Validation:** Scope ids must reference active warehouses.
- **API:** `NEW:assignUserScope`, `warehouses`
- **Screens:** `SA-38`, `OA-34`, `SA-41`, `SA-35`, `SA-33`
- **Open question:** District scope is not modelled (DEC-004).

### FR-IAM-08 Profile and preferences

- **Actors:** All authenticated users
- **Requirement:** Users view and edit their profile, change password, choose language (English, Bengali) and theme, and manage device permissions.
- **Acceptance criteria:**
  1. Changing password requires the current password and revokes other sessions.
  2. Language and theme persist per user and apply on next load.
- **Authorisation:** Self only.
- **Validation:** Language in supported set; theme in {light, dark, system}.
- **API:** `NEW:updateMyProfile`, `NEW:changeMyPassword`, `NEW:updateMyPreferences`
- **Screens:** `ACC-01`, `ACC-02`, `ACC-03`, `ACC-04`, `ACC-05`, `ACC-06`, `ACC-07`, `ACC-08`, `SHR-NEW-02`, `SA-80`, `RET-ACC-12`

### FR-IAM-09 Shop team members

- **Actors:** SHOPKEEPER (owner)
- **Requirement:** A verified shop owner adds authorised team members who act within the shop with a limited permission set (view, order, pay-view); they never see other shops.
- **Acceptance criteria:**
  1. A team member cannot change shop KYC data, credit data or other members.
  2. Removing a member revokes that member's sessions.
- **Authorisation:** SHOPKEEPER owner manages; members are SHOPKEEPER-role users with a shop-scoped permission group.
- **Validation:** Unique phone; permission group from a fixed list.
- **API:** `shopTeamMembers`, `NEW:inviteShopMember`, `NEW:removeShopMember`
- **Screens:** `RS-NEW-05`, `RET-ACC-11`

### FR-IAM-10 Audience boundaries and access denied

- **Actors:** Public, Guest, Shared account, Support, System
- **Requirement:** Public, Guest, Shared Account, Support and System are audiences, not roles; each audience has an explicit allow-list of operations and screens and nothing else.
- **Acceptance criteria:**
  1. An unauthenticated call to any operation outside the PUBLIC allow-list returns an authentication error.
  2. A signed-in user opening a route of another role sees the Access Denied screen and an audit event is written.
- **Authorisation:** Allow-lists live in the permission catalogue; deny by default.
- **Validation:** -
- **API:** `NEW:permissionCatalogue`
- **Screens:** `AUTH-10`, `AUTH-09`, `SYS-01`, `SYS-02`, `SYS-03`

## WF1 Chemist and rider onboarding / KYC

### FR-ONB-01 Chemist registration

- **Actors:** Guest
- **Requirement:** A guest registers a shop account with owner identity, phone and email verified by OTP; the account starts in KYC state DRAFT with no trade access.
- **Acceptance criteria:**
  1. Registration creates a SHOPKEEPER user and a shop record in DRAFT and sends OTP verification (FR-IAM-02).
  2. Duplicate phone, email or GSTIN is rejected with a field-level error.
  3. The response never contains tokens that grant trade scope.
- **Authorisation:** PUBLIC.
- **Validation:** Phone E.164, email RFC format, GSTIN 15-character format and checksum.
- **API:** `NEW:registerChemist`
- **Screens:** `AUTH-04`, `AUTH-12`, `AUTH-08`, `AUTH-11`, `MOB-01`, `RET-OB-01`
- **Open question:** Source shows registration both as web (AUTH-04) and in the app (RET-OB-01). Assumption: registration starts on the web or app and onboarding continues in the app (OQ-04).

### FR-ONB-02 Shop, licence, GST, address and document capture

- **Actors:** SHOPKEEPER (DRAFT or REJECTED)
- **Requirement:** The chemist enters business details, drug licences (20B/21B), GSTIN, addresses and uploads supporting documents before submission; data is saved as a draft.
- **Acceptance criteria:**
  1. Each step saves independently and resumes where the user left.
  2. Uploaded documents are stored in private storage, are not publicly addressable, and accept only PDF/JPEG/PNG up to 10 MB each.
  3. Licence entries require number, issuing authority, valid-from and valid-to; valid-to must be in the future.
- **Authorisation:** SHOPKEEPER owner of the shop only.
- **Validation:** File type by content sniffing, size, licence dates, GSTIN, PIN code.
- **API:** `NEW:saveOnboardingStep`, `NEW:uploadOnboardingDocument`
- **Screens:** `RET-OB-02`, `RET-OB-03`, `RET-OB-04`, `RET-OB-05`, `RET-OB-06`

### FR-ONB-03 Submission and resubmission

- **Actors:** SHOPKEEPER
- **Requirement:** The chemist submits the application; a rejected application can be corrected and resubmitted.
- **Acceptance criteria:**
  1. State machine DRAFT -> SUBMITTED -> UNDER_REVIEW -> VERIFIED | REJECTED; REJECTED -> RESUBMITTED -> UNDER_REVIEW.
  2. Submit is blocked while any mandatory item is missing; the error lists the missing items.
  3. A rejected application shows the reviewer's reason and the fields to fix.
- **Authorisation:** SHOPKEEPER owner; transitions after SUBMITTED are made only by reviewers.
- **Validation:** Mandatory-item check server-side.
- **API:** `NEW:submitOnboarding`
- **Screens:** `RS-NEW-01`, `RS-NEW-02`, `RET-OB-07`, `RET-OB-09`, `RET-OB-08`, `AUTH-13`

### FR-ONB-04 KYC review queue

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Reviewers work a queue of submitted applications, view documents, approve or reject with reason, and request changes.
- **Acceptance criteria:**
  1. Only a reviewer in scope can open an application; every document view and decision is audited.
  2. Approve sets KYC VERIFIED, records reviewer, time and licence expiry dates; reject requires a reason of at least 10 characters.
  3. KYC decision does not change credit state (FR-CRD-02 is separate).
- **Authorisation:** ADMIN and SUPER_ADMIN; not WAREHOUSE or DELIVERY.
- **Validation:** Reason required on reject; reviewer cannot review their own shop.
- **API:** `retailers`, `reviewRetailerKyc`
- **Screens:** `OA-05`, `OA-06`, `OA-07`, `OA-08`, `OA-26`, `OA-29`, `OA-NEW-02`, `SA-09`, `SA-10`

### FR-ONB-05 Trade access gate

- **Actors:** System
- **Requirement:** Until KYC is VERIFIED (and licences are valid) the backend refuses trade price, catalogue-with-price, cart, order and credit operations for that shop, regardless of what the client sends.
- **Acceptance criteria:**
  1. A DRAFT, SUBMITTED, UNDER_REVIEW or REJECTED shop receives an authorisation error on trade operations.
  2. A shop with an expired primary drug licence is automatically held (PROPOSED) until an ADMIN records a renewed licence.
- **Authorisation:** Backend policy; no UI-only gating.
- **Validation:** Licence validity checked at call time.
- **API:** `NEW:tradeAccessPolicy`
- **Screens:** `RET-OB-08`, `RS-02`
- **Open question:** Hold on licence expiry is a proposed rule and needs owner confirmation (OQ-05).

### FR-ONB-06 Rider onboarding and verification

- **Actors:** DELIVERY, ADMIN
- **Requirement:** Riders submit identity, vehicle and driving-licence details; ADMIN verifies them; only VERIFIED riders can receive assignments.
- **Acceptance criteria:**
  1. An unverified rider cannot be assigned a trip (FR-DLV-01 refuses).
  2. Verification status and rejection reasons are visible to the rider.
- **Authorisation:** DELIVERY self; ADMIN reviews in scope.
- **Validation:** Licence and RC validity dates, document types.
- **API:** `NEW:submitRiderOnboarding`, `NEW:reviewRiderVerification`
- **Screens:** `DEL-01`, `DEL-02`, `DB-NEW-01`, `DB-NEW-04`, `OA-31`

### FR-ONB-07 Shop profile maintenance after verification

- **Actors:** SHOPKEEPER, ADMIN
- **Requirement:** A verified shop views its profile, licences, GST data and delivery addresses; changes to legal name, GSTIN or drug licences return the shop to review for the changed items, while delivery addresses are added without re-review.
- **Acceptance criteria:**
  1. Editing GSTIN or a drug licence creates a pending change; the current verified values stay in force until an ADMIN approves the change.
  2. A new delivery address is usable only after its first successful use is confirmed by the shop owner or an ADMIN approves it (PROPOSED).
  3. Every change keeps history with actor and time.
- **Authorisation:** SHOPKEEPER owner edits; ADMIN approves sensitive changes.
- **Validation:** Same validators as FR-ONB-02.
- **API:** `NEW:requestShopProfileChange`, `NEW:upsertDeliveryAddress`
- **Screens:** `RET-09`, `RS-28`, `RS-29`, `RS-30`, `RET-ACC-10`
- **Open question:** Whether address changes need approval is not in the source (OQ-05).

## WF2 Credit

### FR-CRD-01 Credit application

- **Actors:** SHOPKEEPER (VERIFIED)
- **Requirement:** A verified chemist applies for credit with requested limit and terms; the application is independent of KYC.
- **Acceptance criteria:**
  1. Only VERIFIED shops can apply; one open application per shop.
  2. The application stores requested limit as Decimal INR and supporting notes.
- **Authorisation:** SHOPKEEPER owner.
- **Validation:** Amount > 0 and <= policy maximum.
- **API:** `NEW:submitCreditApplication`
- **Screens:** `RS-12`, `RS-25`

### FR-CRD-02 Credit review and decision

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Reviewers approve, adjust or decline an application, setting limit, payment terms and validity; this is separate from KYC approval.
- **Acceptance criteria:**
  1. Approval creates an effective-dated credit term; the previous term is superseded, not edited.
  2. A limit above the configured threshold requires SUPER_ADMIN approval (dual control, PROPOSED).
  3. Every decision is audited with reason.
- **Authorisation:** ADMIN within threshold; SUPER_ADMIN above.
- **Validation:** Limit and terms within credit policy (FR-GOV-04).
- **API:** `updateRetailerCreditLimit`, `NEW:reviewCreditApplication`
- **Screens:** `OA-09`, `SA-78`
- **Open question:** Threshold value and dual-control are not in the source (OQ-06).

### FR-CRD-03 Credit check at order

- **Actors:** System
- **Requirement:** At order placement the backend computes available credit = approved limit - outstanding invoices - open unbilled orders, and blocks or routes to an exception queue when exceeded or when the account is overdue-held.
- **Acceptance criteria:**
  1. Two concurrent orders cannot together exceed the limit (check and reserve exposure in one transaction).
  2. The decision and the numbers used are stored on the order for audit.
- **Authorisation:** Backend only; client never sends available credit.
- **Validation:** Decimal arithmetic only.
- **API:** `createOrder`, `retailerLedger`
- **Screens:** `RS-12`, `RET-ORD-06`, `RS-24`

### FR-CRD-04 Credit visibility

- **Actors:** SHOPKEEPER, ADMIN
- **Requirement:** The chemist sees limit, utilised, available and overdue amounts; admins see the same per shop in scope.
- **Acceptance criteria:**
  1. Figures reconcile to the ledger (FR-FIN-05) to the paisa.
  2. Hold status and reason are shown when ordering is blocked.
- **Authorisation:** SHOPKEEPER own shop; ADMIN in scope.
- **Validation:** -
- **API:** `retailerLedger`
- **Screens:** `RS-25`, `RS-24`, `RET-FIN-09`, `OA-10`

## WF3 Procurement

### FR-PRC-01 Internal supplier records

- **Actors:** ADMIN, SUPER_ADMIN, WAREHOUSE (read)
- **Requirement:** Supplier/distributor/manufacturer records are maintained internally; suppliers have no login or portal in V1.
- **Acceptance criteria:**
  1. Create and edit require name, GSTIN (validated), contact and address; GSTIN is unique among active suppliers.
  2. Deactivation hides a supplier from new purchase orders but keeps history.
- **Authorisation:** Create/edit: ADMIN, SUPER_ADMIN; read: WAREHOUSE in scope.
- **Validation:** GSTIN, PAN, phone formats.
- **API:** `suppliers`, `NEW:upsertSupplier`
- **Screens:** `SA-51`, `SA-52`, `SA-53`, `SA-54`, `SA-NEW-01`, `SA-NEW-02`, `SA-NEW-03`, `OA-35`, `OA-36`, `OA-37`, `OA-38`, `OA-39`, `OA-NEW-03`, `WH-15`, `WH-65`

### FR-PRC-02 Purchase order lifecycle

- **Actors:** ADMIN, WAREHOUSE
- **Requirement:** Purchase orders are drafted, approved, sent and tracked to receipt.
- **Acceptance criteria:**
  1. States DRAFT -> APPROVED -> SENT -> PARTIALLY_RECEIVED -> RECEIVED -> CLOSED, plus CANCELLED from DRAFT/APPROVED/SENT.
  2. Approval needs a different user than the creator (PROPOSED separation of duties).
  3. Totals use Decimal and snapshot rate, tax and currency.
- **Authorisation:** ADMIN creates/approves; WAREHOUSE views in scope.
- **Validation:** Quantities > 0, rate >= 0, supplier active.
- **API:** `purchaseOrders`, `NEW:createPurchaseOrder`, `NEW:approvePurchaseOrder`
- **Screens:** `OA-41`, `OA-42`, `OA-43`, `OA-NEW-04`, `WH-16`, `WH-17`

### FR-PRC-03 Goods receipt and batch capture

- **Actors:** WAREHOUSE
- **Requirement:** Goods are received against a purchase order or direct purchase; each line records batch number, manufacturing date, expiry, MRP and purchase rate and then posts stock.
- **Acceptance criteria:**
  1. Posting creates batch rows and stock-movement rows in one transaction with the receipt; failure leaves no partial stock.
  2. The same receipt submitted twice with the same idempotency key creates stock once.
  3. Expiry earlier than today + minimum shelf life (default 90 days, configurable) is rejected unless an ADMIN override reason is recorded.
  4. Duplicate (product, batch number, supplier) is blocked.
- **Authorisation:** WAREHOUSE in scope; override by ADMIN.
- **Validation:** Dates ordered; qty > 0; MRP >= rate.
- **API:** `createSupplierPurchase`, `addStockBatch`
- **Screens:** `WH-13`, `WH-14`, `WH-11`, `WH-63`, `WH-12`, `WH-04`

### FR-PRC-04 Supplier invoice import

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** A CSV of supplier invoice lines is validated in a dry run before import; import is all-or-nothing per file.
- **Acceptance criteria:**
  1. The dry run reports row-level errors and creates nothing.
  2. A confirmed import is idempotent by file hash.
- **Authorisation:** WAREHOUSE, ADMIN in scope.
- **Validation:** CSV schema, product and supplier resolution, date and number formats.
- **API:** `importSupplierPurchases`
- **Screens:** `WH-64`, `WH-NEW-03`

### FR-PRC-05 Receipt discrepancies

- **Actors:** WAREHOUSE
- **Requirement:** Short, excess and damaged quantities at receipt are recorded explicitly and never silently netted.
- **Acceptance criteria:**
  1. Damaged quantity posts to quarantine stock, not saleable stock.
  2. A discrepancy opens an ADMIN-visible exception until resolved.
- **Authorisation:** WAREHOUSE records; ADMIN resolves.
- **Validation:** Quantity balance check.
- **API:** `NEW:recordReceiptDiscrepancy`
- **Screens:** `WH-16`, `OA-43`, `WH-69`

### FR-PRC-06 Purchase reporting

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Purchase reports show spend by supplier, period and product from posted documents only.
- **Acceptance criteria:**
  1. Totals equal the sum of posted receipts and invoices for the filter.
  2. Export honours scope and is audited.
- **Authorisation:** ADMIN, SUPER_ADMIN.
- **Validation:** Date range limits.
- **API:** `NEW:purchaseReport`
- **Screens:** `OA-22`, `SA-04`, `SA-NEW-05`, `OA-38`

## WF4 Inventory, FEFO and warehouse operations

### FR-INV-01 Warehouse and branch master

- **Actors:** SUPER_ADMIN, ADMIN
- **Requirement:** Warehouses (and branches) are registered with address, GSTIN, operating policies and staff assignment.
- **Acceptance criteria:**
  1. A warehouse code is unique and immutable.
  2. Deactivation is blocked while stock or open orders exist.
- **Authorisation:** Create/policy: SUPER_ADMIN; view and staff assignment: ADMIN in scope.
- **Validation:** Address, GSTIN, code format.
- **API:** `warehouses`, `createWarehouse`, `warehousePolicies`
- **Screens:** `SA-21`, `SA-36`, `SA-37`, `SA-NEW-09`, `SA-33`, `SA-34`, `SA-35`, `OA-32`, `OA-33`, `OA-NEW-01`, `OA-30`, `WH-SELECT`

### FR-INV-02 Stock by warehouse, product and batch

- **Actors:** WAREHOUSE, ADMIN, SUPER_ADMIN
- **Requirement:** Stock is held per warehouse, product and batch with on-hand, reserved, quarantined and available quantities; every change is a stock-movement row.
- **Acceptance criteria:**
  1. available = on_hand - reserved - quarantined and is never negative.
  2. On-hand equals the sum of that batch's movements (reconciliation check passes).
- **Authorisation:** Warehouse scope enforced server-side.
- **Validation:** -
- **API:** `warehouseInventorySummary`, `batchesFefo`
- **Screens:** `WH-08`, `WH-09`, `WH-10`, `WH-21`, `WH-61`, `OA-18`, `OA-44`, `SA-05`, `SA-39`, `SA-47`, `SA-55`, `SA-NEW-04`

### FR-INV-03 FEFO allocation

- **Actors:** System, WAREHOUSE
- **Requirement:** Allocation chooses eligible batches by First-Expire-First-Out: not expired, not quarantined, with at least the minimum remaining shelf life required for the product; ties broken by earlier receipt then batch id.
- **Acceptance criteria:**
  1. For an order line the allocation lists batch, quantity and expiry, and uses the earliest eligible expiry first.
  2. Two concurrent orders for the last N units: exactly one allocation succeeds, the other fails cleanly (verified by a concurrency test in Phase 6).
  3. Allocation never selects an expired or quarantined batch.
- **Authorisation:** System at order confirmation; WAREHOUSE may re-allocate with reason (audited).
- **Validation:** Deterministic ordering; row-level locking.
- **API:** `allocateFefoAndPackOrder`, `batchesFefo`
- **Screens:** `WH-24`, `WH-75`, `WH-66`

### FR-INV-04 Reservation lifecycle

- **Actors:** System
- **Requirement:** Stock is reserved when an order is confirmed, released on cancel or timeout, and consumed at dispatch.
- **Acceptance criteria:**
  1. Cancel releases the same batches reserved.
  2. A reservation older than the configured hold (default 24 h unconfirmed) is released by a job and audited.
- **Authorisation:** System.
- **Validation:** -
- **API:** `NEW:releaseReservation`
- **Screens:** `WH-72`, `WH-74`, `OA-47`

### FR-INV-05 Stock adjustments with reason codes

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Corrections to stock use reason codes (damage, count variance, theft, expiry write-off) and create immutable movements; large adjustments need approval.
- **Acceptance criteria:**
  1. An adjustment cannot be edited or deleted; reversal is a new adjustment.
  2. Adjustments above a value threshold need ADMIN approval (threshold PROPOSED).
- **Authorisation:** WAREHOUSE requests; ADMIN approves above threshold.
- **Validation:** Reason code from list; quantity sign and magnitude checks.
- **API:** `NEW:createStockAdjustment`
- **Screens:** `WH-62`, `WH-70`, `SA-57`
- **Open question:** Adjustment approval threshold is not in the source (OQ-06).

### FR-INV-06 Expiry and quarantine

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Near-expiry stock is queued for action; expired stock is automatically quarantined and cannot be allocated.
- **Acceptance criteria:**
  1. A daily job moves expired batches to quarantine and writes movements.
  2. Near-expiry window is configurable per product class (default 90 days).
- **Authorisation:** WAREHOUSE in scope.
- **Validation:** -
- **API:** `NEW:quarantineStock`
- **Screens:** `WH-19`, `WH-66`, `WH-67`, `WH-69`, `WH-56`, `OA-19`, `SA-06`

### FR-INV-07 Inter-warehouse transfers

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Stock moves between warehouses through request, dispatch, in-transit and receipt; in-transit stock stays accounted.
- **Acceptance criteria:**
  1. Dispatch decrements source and records in-transit; receipt increments destination; a quantity mismatch creates a discrepancy record, not a silent correction.
  2. Submitting the same dispatch or receipt twice has no extra effect (idempotent).
- **Authorisation:** Source warehouse scope for dispatch; destination scope for receipt.
- **Validation:** Quantities within available; same batch identity preserved.
- **API:** `stockTransfers`, `createStockTransfer`, `receiveTransferReceipt`
- **Screens:** `WH-47`, `WH-59`, `WH-48`, `WH-49`, `WH-58`, `WH-NEW-01`, `WH-NEW-02`, `WH-NEW-04`, `OA-45`, `SA-58`

### FR-INV-08 Physical audit and cycle count

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Counts are scheduled and recorded per location/batch; variances generate adjustments through FR-INV-05.
- **Acceptance criteria:**
  1. A count session freezes the displayed expected quantity at start.
  2. Variances are not applied until approved.
- **Authorisation:** WAREHOUSE; approval ADMIN.
- **Validation:** -
- **API:** `NEW:startStockAudit`, `NEW:submitStockCount`
- **Screens:** `WH-18`, `WH-71`, `SA-59`

### FR-INV-09 Low-stock alerts and reorder floors

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Reorder floors per product and warehouse raise alerts and feed purchase suggestions.
- **Acceptance criteria:**
  1. An alert appears when available <= floor and clears when above.
  2. Floors are editable with audit.
- **Authorisation:** WAREHOUSE view; ADMIN edit.
- **Validation:** Floor >= 0.
- **API:** `NEW:reorderFloors`
- **Screens:** `WH-20`, `WH-23`, `OA-46`, `SA-56`

### FR-INV-10 Pick, verify and pack

- **Actors:** WAREHOUSE
- **Requirement:** Pickers work a FEFO-ordered picking list, verify items by scan or manual confirm, and pack into cartons ready for challan/invoice.
- **Acceptance criteria:**
  1. A scanned batch that is not on the allocation is rejected.
  2. Packing records cartons and weights; discrepancies return the line to allocation.
  3. Status moves CONFIRMED -> PICKING -> PACKED.
- **Authorisation:** WAREHOUSE in scope.
- **Validation:** Barcode format, quantity <= allocated.
- **API:** `allocateFefoAndPackOrder`
- **Screens:** `WH-25`, `WH-26`, `WH-27`, `WH-28`, `WH-73`, `WH-76`, `WH-77`, `WH-78`, `WH-51`, `OA-48`, `OA-49`, `WH-57`

### FR-INV-11 Warehouse-scope enforcement

- **Actors:** System
- **Requirement:** Every query, mutation, export, search and notification filters by the caller's warehouse scope in the backend.
- **Acceptance criteria:**
  1. Automated tests per operation prove a WAREHOUSE user of warehouse A gets zero data of warehouse B.
  2. Aggregations (counts, totals) are scope-filtered too.
- **Authorisation:** Backend policy layer.
- **Validation:** -
- **API:** `NEW:scopePolicy`
- **Screens:** `WH-SELECT`, `WH-01`

## WF5 Catalogue and orders

### FR-ORD-01 Product master

- **Actors:** WAREHOUSE, ADMIN, SUPER_ADMIN
- **Requirement:** Products, categories and manufacturers are maintained with HSN, GST rate, pack size, scheme-eligibility and a source/verification note; no clinical advice fields exist.
- **Acceptance criteria:**
  1. Each product has a source and verified-by/verified-at; unverified products are not orderable.
  2. No field or screen offers clinical recommendations, dosing or substitution advice.
- **Authorisation:** WAREHOUSE/ADMIN edit; SUPER_ADMIN master data.
- **Validation:** HSN and GST rate valid; pack size > 0.
- **API:** `products`, `upsertProduct`, `categoriesAndManufacturers`
- **Screens:** `WH-02`, `WH-03`, `WH-04`, `WH-05`, `WH-06`, `WH-07`, `OA-17`, `OA-40`, `SA-45`, `SA-46`, `SA-48`, `SA-49`, `SA-50`

### FR-ORD-02 Catalogue browse and search for chemists

- **Actors:** SHOPKEEPER (VERIFIED)
- **Requirement:** Verified chemists browse, search and filter the catalogue and see trade price, schemes and availability; unverified users see no price.
- **Acceptance criteria:**
  1. Search returns results scoped to products orderable from the chemist's serving warehouse.
  2. Trade price is computed by the backend per shop, scheme and date; the client never supplies price.
  3. Availability is shown as in-stock / low / out, without exposing other warehouses' stock.
- **Authorisation:** SHOPKEEPER VERIFIED only.
- **Validation:** Query length, pagination limit.
- **API:** `products`, `categoriesAndManufacturers`, `favouriteMedicines`
- **Screens:** `RS-01`, `RS-02`, `RS-03`, `RS-04`, `RS-05`, `RS-06`, `RS-07`, `RS-08`, `RET-CAT-04`, `RET-CAT-08`, `RS-NEW-03`

### FR-ORD-03 Cart

- **Actors:** SHOPKEEPER (VERIFIED)
- **Requirement:** The cart is persisted server-side, validates pack multiples and min/max quantities, and shows indicative prices only.
- **Acceptance criteria:**
  1. Cart survives app restart and device change.
  2. Quantity not meeting pack multiple is rejected with the allowed values.
- **Authorisation:** SHOPKEEPER own cart.
- **Validation:** Quantity integer > 0.
- **API:** `NEW:cartItems`, `NEW:setCartItem`
- **Screens:** `RS-09`, `RS-10`, `RS-11`

### FR-ORD-04 Server-side quote at checkout

- **Actors:** SHOPKEEPER
- **Requirement:** Checkout obtains a quote: final unit prices, scheme effects, GST, delivery charge (if any), serving warehouse and credit/payment feasibility, valid for a limited time.
- **Acceptance criteria:**
  1. Totals are computed in Decimal with explicit GST split (CGST+SGST or IGST by place of supply).
  2. A quote expires after 10 minutes (PROPOSED); placing against an expired quote re-quotes and asks the user to confirm changed totals.
- **Authorisation:** SHOPKEEPER VERIFIED.
- **Validation:** Delivery address belongs to the shop.
- **API:** `NEW:quoteOrder`
- **Screens:** `RS-11`, `RS-12`, `RET-ORD-03`, `RET-ORD-04`, `RET-ORD-05`, `RET-ORD-06`

### FR-ORD-05 Idempotent order placement

- **Actors:** SHOPKEEPER, ADMIN (on behalf)
- **Requirement:** Placing an order validates KYC gate, price, availability, credit and payment terms, reserves FEFO stock and creates the order in one transaction.
- **Acceptance criteria:**
  1. Repeating the request with the same idempotency key and payload returns the same order and creates nothing new.
  2. Same key with a different payload is rejected (conflict).
  3. If any step fails nothing is persisted: no order, reservation or credit exposure.
  4. The order stores the price, tax, credit decision and warehouse snapshot.
- **Authorisation:** SHOPKEEPER own shop; ADMIN on behalf with reason (audited).
- **Validation:** Required idempotency key (UUID); line quantities; address.
- **API:** `createOrder`
- **Screens:** `RS-13`, `RS-14`, `RET-ORD-07`

### FR-ORD-06 Order lifecycle

- **Actors:** All order actors
- **Requirement:** Orders follow PLACED -> CONFIRMED -> PICKING -> PACKED -> INVOICED -> DISPATCHED -> DELIVERED -> CLOSED, with CANCELLED and PARTIALLY_FULFILLED branches; each transition names the allowed actor and writes an audit event.
- **Acceptance criteria:**
  1. An invalid transition (for example DELIVERED -> PICKING) is rejected.
  2. Only WAREHOUSE can move PICKING/PACKED, only DELIVERY can move to DELIVERED (through POD), ADMIN can intervene with reason.
- **Authorisation:** Transition table in the permission catalogue.
- **Validation:** -
- **API:** `orders`
- **Screens:** `RS-15`, `RS-16`, `RS-17`, `RS-18`, `RS-19`, `RET-ORD-09`, `RET-ORD-13`, `OA-02`, `OA-03`, `OA-04`, `OA-28`, `WH-22`, `WH-68`, `WH-72`, `WH-74`, `SA-07`, `SA-60`, `SA-40`

### FR-ORD-07 Cancellation and amendment

- **Actors:** SHOPKEEPER, ADMIN, WAREHOUSE
- **Requirement:** An order can be cancelled or reduced before picking starts; after that only ADMIN can cancel with reason and the effect on stock is explicit.
- **Acceptance criteria:**
  1. Cancel releases reservations and credit exposure atomically.
  2. After PACKED, cancel creates a return-to-stock task rather than deleting allocations.
- **Authorisation:** SHOPKEEPER before PICKING; ADMIN afterwards.
- **Validation:** Reason required for ADMIN.
- **API:** `NEW:cancelOrder`
- **Screens:** `RS-16`, `WH-79`, `OA-47`

### FR-ORD-08 Order exception and review queue

- **Actors:** ADMIN, WAREHOUSE
- **Requirement:** Orders blocked by credit, stock shortage, licence hold or address issues land in an exception queue with the reason and allowed actions.
- **Acceptance criteria:**
  1. Each exception shows its cause and the actions available to the viewer's role.
  2. Resolving an exception is audited.
- **Authorisation:** ADMIN; WAREHOUSE for stock shortages.
- **Validation:** -
- **API:** `orders`
- **Screens:** `OA-47`, `WH-79`, `OA-04`

### FR-ORD-09 Reorder and favourites

- **Actors:** SHOPKEEPER
- **Requirement:** Chemists reorder previous items and keep favourites; reorder re-quotes at current price and availability.
- **Acceptance criteria:**
  1. Reorder never reuses old prices.
  2. Out-of-stock lines are flagged, not silently dropped.
- **Authorisation:** SHOPKEEPER VERIFIED.
- **Validation:** -
- **API:** `favouriteMedicines`, `NEW:reorderFromOrder`
- **Screens:** `RS-NEW-03`, `RS-NEW-04`, `RET-ORD-14`, `RET-ORD-12`

### FR-ORD-10 Schemes and offers

- **Actors:** ADMIN, SUPER_ADMIN; SHOPKEEPER (view)
- **Requirement:** Trade schemes (bonus quantity, discount) are defined with validity and eligibility and applied by the backend; offers are visible to eligible chemists.
- **Acceptance criteria:**
  1. A scheme applies only inside its validity window and eligibility.
  2. Bonus quantity comes from stock like any other line (FEFO) and appears on the invoice.
- **Authorisation:** ADMIN/SUPER_ADMIN define; SHOPKEEPER views.
- **Validation:** Percent 0-100; Decimal; date range.
- **API:** `NEW:schemes`
- **Screens:** `RS-07`, `RS-06`
- **Open question:** Scheme data model is not specified by the source beyond screen titles (OQ-07).

## WF6 Delivery and proof of delivery

### FR-DLV-01 Trip planning and rider assignment

- **Actors:** ADMIN, WAREHOUSE
- **Requirement:** Packed orders are grouped into trips and assigned to a verified, on-duty rider in the same warehouse scope.
- **Acceptance criteria:**
  1. Assigning an unverified or off-duty rider fails.
  2. Reassignment keeps the history and notifies both riders.
  3. A trip lists stops with order, address and COD amount.
- **Authorisation:** ADMIN and WAREHOUSE in scope.
- **Validation:** Rider verified; stops belong to the warehouse.
- **API:** `assignDeliveryBoy`
- **Screens:** `OA-14`, `OA-49`, `WH-29`, `WH-50`, `WH-51`, `SA-62`, `OA-31`

### FR-DLV-02 Rider duty and trip offers

- **Actors:** DELIVERY
- **Requirement:** Riders set availability and accept or decline trip offers within a time limit.
- **Acceptance criteria:**
  1. Declining or timeout returns the trip to the queue.
  2. A rider can hold at most the configured number of active trips.
- **Authorisation:** DELIVERY self.
- **Validation:** -
- **API:** `riderTripsAndEarnings`, `NEW:respondToTripOffer`
- **Screens:** `DEL-05`, `DEL-07`, `DB-02`, `DB-01`, `DB-03`

### FR-DLV-03 Warehouse handover and pickup verification

- **Actors:** WAREHOUSE, DELIVERY
- **Requirement:** At handover the rider verifies cartons against the manifest; both parties confirm and the order moves to DISPATCHED.
- **Acceptance criteria:**
  1. Carton count mismatch blocks dispatch until resolved.
  2. Handover record stores both identities and a timestamp.
- **Authorisation:** WAREHOUSE and the assigned DELIVERY only.
- **Validation:** Carton ids match the trip.
- **API:** `NEW:confirmHandover`
- **Screens:** `DB-04`, `DB-05`, `WH-52`, `WH-53`

### FR-DLV-04 In-transit milestones

- **Actors:** DELIVERY
- **Requirement:** The rider records milestones (departed, arrived, delivered, failed) with timestamps and optional location; the chemist and admins see the status.
- **Acceptance criteria:**
  1. Milestone writes are idempotent by (stop, milestone).
  2. Offline-created milestones sync later with their original capture time and are marked as synced late.
- **Authorisation:** Assigned DELIVERY only.
- **Validation:** Order of milestones validated.
- **API:** `NEW:recordMilestone`, `deliveryStatusUpdated`
- **Screens:** `DB-06`, `DB-07`, `DB-08`, `DB-09`, `DB-10`, `RS-17`, `RS-19`, `OA-15`

### FR-DLV-05 Item and recipient verification

- **Actors:** DELIVERY
- **Requirement:** At the shop the rider confirms items against the challan and verifies the recipient.
- **Acceptance criteria:**
  1. Recipient name and role are mandatory; item shortages are recorded line by line.
  2. A shortage creates a delivery discrepancy that flows to returns/credit handling.
- **Authorisation:** Assigned DELIVERY.
- **Validation:** Quantities <= ordered.
- **API:** `NEW:recordDeliveryVerification`
- **Screens:** `DB-11`, `DEL-20`

### FR-DLV-06 Proof of delivery and completion

- **Actors:** DELIVERY
- **Requirement:** A delivery is completed only with a valid POD: recipient name, signature or OTP, photo (shop/stamp) and timestamp; location is recorded when permitted.
- **Acceptance criteria:**
  1. The server rejects completion without a valid POD (missing signature/OTP or photo).
  2. POD artefacts are stored privately and linked immutably to the stop.
  3. Resubmitting the same POD for the same stop is idempotent.
- **Authorisation:** Assigned DELIVERY only.
- **Validation:** File type/size, OTP validity, non-empty recipient name.
- **API:** `submitDeliveryPod`
- **Screens:** `DB-12`, `DB-13`, `DB-14`, `DEL-08`
- **Open question:** Exact POD combination (signature AND photo vs OTP alternative) is PROPOSED (OQ-08).

### FR-DLV-07 Failed delivery and return to warehouse

- **Actors:** DELIVERY, ADMIN
- **Requirement:** A failed attempt records a reason code and evidence; the stop is rescheduled or returned to the warehouse, where stock handling follows returns rules.
- **Acceptance criteria:**
  1. Failure requires a reason code from a list and optional photo.
  2. Return to warehouse is confirmed by WAREHOUSE before stock is re-entered.
- **Authorisation:** DELIVERY records; WAREHOUSE confirms.
- **Validation:** Reason code list.
- **API:** `NEW:recordFailedDelivery`
- **Screens:** `DB-15`, `DEL-26`, `OA-51`

### FR-DLV-08 Collection at delivery and rider settlement

- **Actors:** DELIVERY, WAREHOUSE
- **Requirement:** Riders record cash/UPI collected against invoices and hand it over; warehouse confirms the handover total.
- **Acceptance criteria:**
  1. Each collection posts a payment with an idempotency key (FR-FIN-03).
  2. Handover difference is recorded and flagged, never netted.
- **Authorisation:** DELIVERY for own trip; WAREHOUSE confirms.
- **Validation:** Decimal amounts; method list.
- **API:** `recordPayment`, `NEW:confirmCashHandover`
- **Screens:** `DB-16`, `DB-17`, `DB-18`, `DB-19`, `OA-50`

### FR-DLV-09 Delivery monitoring and SLA

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Admins monitor trips, delays and POD status with SLA settings.
- **Acceptance criteria:**
  1. Delayed trips (past the SLA window) are highlighted with the cause when known.
  2. POD artefacts are viewable by authorised roles only and each view is audited.
- **Authorisation:** ADMIN, SUPER_ADMIN in scope.
- **Validation:** -
- **API:** `orders`, `NEW:deliveryMonitor`
- **Screens:** `OA-15`, `OA-16`, `OA-50`, `SA-08`, `SA-61`, `SA-79`, `SA-62`

### FR-DLV-10 Rider offline mode

- **Actors:** DELIVERY
- **Requirement:** The rider app works through connectivity loss: trip data is cached, actions are queued and synced with conflict rules.
- **Acceptance criteria:**
  1. Queued actions replay in order and idempotently on reconnect.
  2. A conflicting server state (trip reassigned) is shown to the rider and the action is not applied.
- **Authorisation:** DELIVERY.
- **Validation:** -
- **API:** `NEW:syncQueue`
- **Screens:** `DEL-12`, `SYS-02`

### FR-DLV-11 Rider earnings view

- **Actors:** DELIVERY
- **Requirement:** Riders view trips and earnings summaries; payroll is out of scope.
- **Acceptance criteria:**
  1. Figures derive from completed trips only.
- **Authorisation:** DELIVERY self.
- **Validation:** -
- **API:** `riderTripsAndEarnings`
- **Screens:** `DB-NEW-03`, `DB-20`, `DB-21`

## WF7 Returns and credit notes

### FR-RET-01 Pre-invoice challan return

- **Actors:** WAREHOUSE, DELIVERY
- **Requirement:** Goods refused or returned before an invoice exists are processed as a challan return: no GST credit note, stock re-entered by disposition, challan quantities adjusted.
- **Acceptance criteria:**
  1. A challan return cannot reference an invoice.
  2. It never produces a credit note or ledger credit.
- **Authorisation:** WAREHOUSE in scope.
- **Validation:** Quantities <= challan.
- **API:** `createReturnRequest`
- **Screens:** `WH-32`, `WH-41`, `DEL-26`

### FR-RET-02 Post-invoice sales return

- **Actors:** SHOPKEEPER, WAREHOUSE, ADMIN
- **Requirement:** After an invoice exists, the chemist requests a sales return; the warehouse inspects; approved quantities produce a GST credit note and stock disposition.
- **Acceptance criteria:**
  1. Request is allowed only within the return window (default 7 days, PROPOSED) and for delivered quantities.
  2. Approved quantity <= invoiced - already returned.
  3. A credit note is issued only for approved quantities and references the invoice and batch.
- **Authorisation:** SHOPKEEPER requests own invoices; WAREHOUSE inspects; ADMIN approves.
- **Validation:** Reason code; window; quantity bounds.
- **API:** `createReturnRequest`, `returnRequests`
- **Screens:** `RET-FIN-11`, `RET-FIN-12`, `RET-FIN-13`, `WH-36`, `WH-42`, `SA-65`, `OA-54`
- **Open question:** Return window and eligibility by product class are not in the source (OQ-09).

### FR-RET-03 Return disposition

- **Actors:** WAREHOUSE
- **Requirement:** Returned goods are restocked, quarantined or destroyed by explicit disposition; expired or temperature-breached goods are never restocked.
- **Acceptance criteria:**
  1. Restock posts to the original batch only if it remains eligible.
  2. Destruction records witness and quantity.
- **Authorisation:** WAREHOUSE in scope.
- **Validation:** Disposition list.
- **API:** `NEW:dispositionReturn`
- **Screens:** `WH-36`, `WH-69`, `WH-67`

### FR-RET-04 Credit note lifecycle

- **Actors:** ADMIN, SUPER_ADMIN, WAREHOUSE (view)
- **Requirement:** GST credit notes are numbered in sequence, immutable once issued, and post a ledger credit.
- **Acceptance criteria:**
  1. Issuing creates the credit note and ledger entry in one transaction.
  2. A mistake is corrected by a new document, not an edit.
- **Authorisation:** ADMIN/SUPER_ADMIN issue; WAREHOUSE views.
- **Validation:** GST split mirrors the invoice.
- **API:** `issueCreditNote`
- **Screens:** `WH-37`, `WH-43`, `SA-66`, `SA-NEW-06`, `OA-54`

### FR-RET-05 Transfer and receipt discrepancy reporting

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** Discrepancies from transfers and receipts are reported and tracked to closure.
- **Acceptance criteria:**
  1. Each discrepancy has owner, status and resolution reason.
- **Authorisation:** WAREHOUSE, ADMIN in scope.
- **Validation:** -
- **API:** `NEW:discrepancyReport`
- **Screens:** `WH-58`, `OA-43`

## WF8 Finance, invoices, payments and ledger

### FR-FIN-01 GST invoice generation

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** An invoice is generated from packed, batch-allocated order lines with HSN, GST rate, CGST+SGST or IGST by place of supply, and a unique sequential number per series and financial year.
- **Acceptance criteria:**
  1. Invoice lines list batch and expiry.
  2. Numbers are unique and sequential within a series; generation is idempotent per order.
  3. An issued invoice is immutable; cancellation uses a credit note.
  4. Rounding follows a documented rule and totals equal the sum of lines.
- **Authorisation:** WAREHOUSE, ADMIN in scope.
- **Validation:** Order is PACKED; GSTIN present when required.
- **API:** `generateGstInvoice`
- **Screens:** `WH-33`, `WH-34`, `WH-35`, `WH-83`, `WH-84`, `WH-85`, `OA-52`, `SA-63`

### FR-FIN-02 Delivery challan

- **Actors:** WAREHOUSE, ADMIN
- **Requirement:** A delivery challan accompanies the goods when delivery precedes invoicing.
- **Acceptance criteria:**
  1. Challan is sequentially numbered and immutable once issued.
  2. Challan lines reference batches.
- **Authorisation:** WAREHOUSE, ADMIN in scope.
- **Validation:** Order is PACKED.
- **API:** `generateDeliveryChallan`
- **Screens:** `WH-30`, `WH-31`, `WH-80`, `WH-81`, `WH-82`, `OA-53`, `SA-64`, `RET-FIN-03`

### FR-FIN-03 Payment recording and allocation

- **Actors:** SHOPKEEPER, DELIVERY, ADMIN, WAREHOUSE
- **Requirement:** Payments (cash, UPI, bank transfer with UTR, cheque) are recorded with an idempotency key and allocated to invoices; overpayment becomes an advance.
- **Acceptance criteria:**
  1. Retrying a payment with the same key records it once.
  2. Allocation cannot exceed an invoice's outstanding amount; the remainder is an advance, never lost.
  3. All amounts are Decimal INR.
- **Authorisation:** Role-bounded: DELIVERY for collections on own trip; SHOPKEEPER initiates; ADMIN/WAREHOUSE record offline payments.
- **Validation:** Amount > 0; UTR format; method list.
- **API:** `recordPayment`
- **Screens:** `RET-FIN-05`, `RET-FIN-06`, `WH-39`, `WH-44`, `OA-20`, `OA-55`

### FR-FIN-04 Bank and UTR reconciliation

- **Actors:** ADMIN, SUPER_ADMIN, WAREHOUSE
- **Requirement:** Bank credits are matched to recorded payments by UTR and amount; mismatches enter a queue.
- **Acceptance criteria:**
  1. A matched payment becomes RECONCILED and cannot be edited.
  2. Mismatch resolution is audited.
- **Authorisation:** ADMIN, SUPER_ADMIN, WAREHOUSE.
- **Validation:** UTR uniqueness.
- **API:** `reconcilePaymentUtr`
- **Screens:** `WH-60`, `OA-62`, `SA-67`, `SA-NEW-07`

### FR-FIN-05 Immutable ledger

- **Actors:** System
- **Requirement:** Invoices, payments, credit notes and adjustments post ledger entries that are never updated or deleted; corrections are reversing entries; balances are derived.
- **Acceptance criteria:**
  1. The database rejects UPDATE/DELETE on ledger rows for the application role.
  2. Sum of entries per shop equals outstanding shown in every screen and report.
- **Authorisation:** System; read by role scope.
- **Validation:** Debit/credit balance per posting.
- **API:** `retailerLedger`
- **Screens:** `RS-26`, `RS-27`, `OA-27`, `OA-57`, `WH-40`, `WH-46`, `SA-17`

### FR-FIN-06 Outstanding, ageing and collections

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Outstanding and ageing reports by shop and bucket drive collections follow-up.
- **Acceptance criteria:**
  1. Totals reconcile to the ledger.
  2. Reports are scope-filtered and exportable with audit.
- **Authorisation:** ADMIN, SUPER_ADMIN.
- **Validation:** -
- **API:** `paymentCollectionReports`
- **Screens:** `OA-10`, `OA-59`, `SA-73`, `SA-68`, `OA-56`, `RS-24`

### FR-FIN-07 Advance payments

- **Actors:** ADMIN, WAREHOUSE, SHOPKEEPER
- **Requirement:** Advances are recorded, shown as credit and applied to later invoices.
- **Acceptance criteria:**
  1. Advance application creates ledger entries and is auditable.
- **Authorisation:** ADMIN, WAREHOUSE record; SHOPKEEPER views.
- **Validation:** Decimal.
- **API:** `recordPayment`
- **Screens:** `WH-38`, `WH-45`, `RET-FIN-10`

### FR-FIN-08 Chemist invoices, statements and receipts

- **Actors:** SHOPKEEPER
- **Requirement:** Chemists list, view and download their invoices, challans, payments and statements; documents match the issued originals.
- **Acceptance criteria:**
  1. PDF output is rendered from the stored invoice record and is byte-stable for the same record.
  2. A chemist sees only their own shop's documents.
- **Authorisation:** SHOPKEEPER own shop.
- **Validation:** -
- **API:** `orders`, `retailerLedger`
- **Screens:** `RS-20`, `RS-21`, `RS-23`, `RS-26`, `RS-27`, `RET-FIN-02`, `RET-FIN-03`, `RET-FIN-06`, `RET-FIN-08`

### FR-FIN-09 GST reporting

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** GST summary reports aggregate issued invoices and credit notes by period and rate and reconcile to the ledger.
- **Acceptance criteria:**
  1. Report totals equal sums of posted documents.
  2. Filing portals and e-way bill integrations are out of scope for V1.
- **Authorisation:** ADMIN, SUPER_ADMIN.
- **Validation:** Period.
- **API:** `gstSummaryReport`
- **Screens:** `OA-24`, `SA-18`

### FR-FIN-10 Tax settings

- **Actors:** SUPER_ADMIN
- **Requirement:** GST rates, HSN mappings and numbering series are configured with effective dates; changes never alter issued documents.
- **Acceptance criteria:**
  1. A rate change applies only to documents dated on or after its effective date.
  2. Changes are audited.
- **Authorisation:** SUPER_ADMIN.
- **Validation:** Rate 0-100 with two decimals.
- **API:** `updateTaxAndSystemSettings`
- **Screens:** `SA-22`

## WF9 Public site

### FR-PUB-01 Public marketing pages

- **Actors:** Public
- **Requirement:** Public pages describe the business, ordering process and audiences without authentication, prices or personal data.
- **Acceptance criteria:**
  1. Pages are served without a session and are cacheable.
  2. No trade price, stock level or customer data appears.
- **Authorisation:** PUBLIC.
- **Validation:** -
- **API:** `organizationProfile`
- **Screens:** `PUB-01`, `PUB-02`, `PUB-03`, `PUB-12`, `PUB-13`, `PUB-GUEST`

### FR-PUB-02 Public product and brand information

- **Actors:** Public
- **Requirement:** Public catalogue pages show governed product, brand and manufacturer information only (no price, no clinical advice).
- **Acceptance criteria:**
  1. Only fields flagged public and verified in the product master are exposed.
- **Authorisation:** PUBLIC.
- **Validation:** -
- **API:** `NEW:publicCatalogue`
- **Screens:** `PUB-04`, `PUB-05`, `PUB-06`, `PUB-07`, `PUB-08`, `PUB-09`, `PUB-10`, `PUB-11`

### FR-PUB-03 Partner enquiry and contact

- **Actors:** Public
- **Requirement:** Visitors submit partnership or contact enquiries that reach admins.
- **Acceptance criteria:**
  1. Submissions are validated, rate-limited per IP and stored; an ADMIN is notified.
  2. No automatic reply promises delivery or pricing.
- **Authorisation:** PUBLIC.
- **Validation:** Name, phone/email, message length; honeypot/captcha.
- **API:** `submitPartnerEnquiry`
- **Screens:** `PUB-15`, `PUB-16`

### FR-PUB-04 Public delivery tracking

- **Actors:** Public
- **Requirement:** A recipient can track a delivery with a tokenised link and reference without signing in.
- **Acceptance criteria:**
  1. The token is unguessable and expires; the page shows status only, no personal or financial data.
- **Authorisation:** PUBLIC with token.
- **Validation:** Token validity.
- **API:** `NEW:trackDeliveryPublic`
- **Screens:** `PUB-14`
- **Open question:** Whether public tracking is wanted in V1 is not stated in the source (OQ-10).

### FR-PUB-05 Legal and FAQ pages

- **Actors:** Public
- **Requirement:** Terms, privacy, refund and shipping policies and FAQ are available publicly and from the app.
- **Acceptance criteria:**
  1. Version and effective date are shown.
  2. Content is maintained by SUPER_ADMIN and changes are audited.
- **Authorisation:** PUBLIC read.
- **Validation:** -
- **API:** `NEW:legalDocuments`
- **Screens:** `PUB-17`, `PUB-18`, `PUB-19`, `PUB-20`, `PUB-21`, `PUB-22`, `PUB-23`, `PUB-24`

## WF10 Communications, support and system states

### FR-COM-01 In-app notifications

- **Actors:** All authenticated users
- **Requirement:** Users receive notifications for relevant events with detail, read state and per-category preferences.
- **Acceptance criteria:**
  1. A notification is created in the same transaction as the event that causes it (outbox pattern).
  2. Users can mark read/unread and set preferences; critical security notices cannot be disabled.
- **Authorisation:** Self only; scope-filtered.
- **Validation:** -
- **API:** `notificationsInbox`, `NEW:updateNotificationPreferences`
- **Screens:** `COM-01`, `COM-02`, `COM-03`, `COM-04`, `COM-05`, `COM-06`, `SA-23`, `SA-75`, `OA-25`, `RET-ACC-01`, `DEL-10`, `OA-NEW-05`

### FR-COM-02 Push and external channels

- **Actors:** System
- **Requirement:** Push notifications go to the Expo app; email/SMS channels are optional and disabled until a provider is approved.
- **Acceptance criteria:**
  1. Delivery attempts and failures are recorded.
  2. No message contains secrets or full financial detail.
- **Authorisation:** System.
- **Validation:** -
- **API:** `NEW:notificationDelivery`
- **Screens:** `COM-04`
- **Open question:** Providers and templates are not in the source (OQ-03).

### FR-COM-03 Support tickets and help

- **Actors:** All authenticated users, ADMIN
- **Requirement:** Users raise and follow support tickets and read help articles; admins triage tickets.
- **Acceptance criteria:**
  1. A ticket has category, priority, owner and status with timeline.
  2. Users see only their own tickets; admins see tickets in scope.
- **Authorisation:** Self; ADMIN in scope.
- **Validation:** Message length, attachment limits.
- **API:** `helpAndSupportTickets`
- **Screens:** `SUP-00`, `SUP-01`, `SUP-02`, `SUP-03`, `SUP-04`, `SUP-05`, `RS-31`, `RET-ACC-03`, `RET-ACC-04`, `RET-ACC-05`, `RET-ACC-13`, `SHR-NEW-03`, `SHR-NEW-04`, `SHR-NEW-05`, `SA-81`, `DEL-13`

### FR-COM-04 Announcements

- **Actors:** ADMIN, SUPER_ADMIN
- **Requirement:** Admins publish announcements to audiences (role, warehouse) with start and end dates.
- **Acceptance criteria:**
  1. Audience targeting is enforced server-side.
  2. Expired announcements disappear.
- **Authorisation:** ADMIN in scope; SUPER_ADMIN global.
- **Validation:** Audience non-empty.
- **API:** `NEW:announcements`
- **Screens:** `OA-61`, `SA-76`

### FR-COM-05 System states

- **Actors:** All clients
- **Requirement:** Clients show maintenance, offline and update-required states driven by backend flags and connectivity.
- **Acceptance criteria:**
  1. Update-required blocks the app until updated when the server marks the version unsupported.
  2. Offline state keeps read-only cached data and explains what is queued.
- **Authorisation:** All.
- **Validation:** -
- **API:** `NEW:clientConfig`
- **Screens:** `SYS-01`, `SYS-02`, `SYS-03`, `RET-10`

## WF11 Governance, reporting and settings

### FR-GOV-01 Audit log

- **Actors:** SUPER_ADMIN, ADMIN
- **Requirement:** An append-only audit log records who did what to which record, when, from where, with before/after values and correlation id.
- **Acceptance criteria:**
  1. The application database role cannot update or delete audit rows.
  2. Secrets, password hashes and full document contents are never stored in audit values.
  3. Every stock, ledger, payment, credit, KYC and permission mutation produces an audit event in the same transaction.
- **Authorisation:** SUPER_ADMIN all; ADMIN in scope.
- **Validation:** -
- **API:** `auditLogs`
- **Screens:** `SA-19`

### FR-GOV-02 Dashboards with real data

- **Actors:** All staff roles
- **Requirement:** Dashboards show KPIs computed from the database; when there is no data they show an explicit empty state.
- **Acceptance criteria:**
  1. No KPI value is hard-coded or randomly generated.
  2. Each KPI states its definition and as-of time.
- **Authorisation:** Role- and scope-filtered.
- **Validation:** -
- **API:** `NEW:dashboardMetrics`
- **Screens:** `OA-01`, `OA-63`, `SA-01`, `SA-02`, `SA-16`, `SA-28`, `SA-29`, `SA-03`, `WH-01`, `SA-69`

### FR-GOV-03 Reports and exports

- **Actors:** ADMIN, SUPER_ADMIN, WAREHOUSE
- **Requirement:** Reports can be filtered and exported (CSV/PDF) asynchronously within scope.
- **Acceptance criteria:**
  1. Exports run as jobs with status; files expire after 24 h.
  2. Each export is audited with filter and row count.
- **Authorisation:** Role- and scope-filtered.
- **Validation:** Date range limits; row cap.
- **API:** `NEW:createExport`
- **Screens:** `OA-58`, `SA-70`, `OA-21`, `SA-71`, `SA-72`, `SA-74`, `OA-23`, `OA-60`, `WH-54`, `WH-55`, `WH-56`, `WH-57`, `WH-NEW-04`

### FR-GOV-04 System settings

- **Actors:** SUPER_ADMIN
- **Requirement:** System, credit-policy, delivery/SLA and notification settings are validated, versioned and audited.
- **Acceptance criteria:**
  1. Each setting has type, range and default; invalid values are rejected.
  2. A change records previous value, new value, actor and time.
- **Authorisation:** SUPER_ADMIN.
- **Validation:** Per-setting schema.
- **API:** `updateTaxAndSystemSettings`
- **Screens:** `SA-20`, `SA-78`, `SA-79`, `SA-23`

### FR-GOV-05 Organisation, branch and company profile

- **Actors:** SUPER_ADMIN
- **Requirement:** Company legal profile, branches and organisation records are maintained.
- **Acceptance criteria:**
  1. Legal identifiers are validated; changes are audited.
- **Authorisation:** SUPER_ADMIN.
- **Validation:** GSTIN, PAN, address.
- **API:** `organizationProfile`, `NEW:upsertOrganization`
- **Screens:** `SA-30`, `SA-31`, `SA-32`, `SA-77`
- **Open question:** Single organisation vs several in V1 is unresolved: API-00 has one profile operation, SA-30 is a directory (OQ-11).

### FR-GOV-06 Operational health and security views

- **Actors:** SUPER_ADMIN
- **Requirement:** Health, integrations, backup status and security settings are shown read-only; recovery actions are performed outside the product in V1.
- **Acceptance criteria:**
  1. Health reflects real checks (database, cache, queue).
  2. No screen triggers a restore.
- **Authorisation:** SUPER_ADMIN.
- **Validation:** -
- **API:** `NEW:systemHealth`
- **Screens:** `SA-24`, `SA-25`, `SA-26`, `SA-27`

### FR-GOV-07 Seed and bulk import (non-production)

- **Actors:** Engineering
- **Requirement:** Bulk seed import exists only for non-production environments and is disabled in production.
- **Acceptance criteria:**
  1. The operation returns a configuration error in production.
  2. It writes only to the isolated test database in Phase 6.
- **Authorisation:** SUPER_ADMIN in non-production only.
- **Validation:** -
- **API:** `bulkSeedImport`
- **Screens:** none
