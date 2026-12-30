# Phase 3 – Slice 2 report (onboarding/KYC, credit, OTP verification)

**Gate decision: NOT PASS – IN PROGRESS.** Slice 2 is green, but 129 of 164 operations are still `NOT_IMPLEMENTED`. The Phase 3 gate requires none.

## Delivered

- **Registration and OTP** (FR-IAM-02): `registerChemist` creates an INVITED shopkeeper, shop and DRAFT KYC case, then issues a 6-digit OTP. `verifyOtp` activates the account and returns a session with `shop`. Codes and destinations are stored hashed (HMAC, derived key). TTL comes from `auth.otp_ttl_minutes`; 5 attempts per challenge; 3 sends per 15 minutes per destination and purpose; a new challenge expires the older ones. The attempt counter persists on failure (own transaction). Delivery runs after commit (`ctx.after_commit`) and never rolls back the change.
- **KYC wizard** (FR-ONB-02..04): `saveOnboardingStep` (independent, versioned steps; licences/addresses are full-state replacements), `uploadOnboardingDocument` (signed one-time-style upload target), `submitOnboarding` (lists every missing item; requires CLEAN files).
- **Private file storage** (ADR-0111): `PUT /v1/uploads/{id}` (HMAC-signed, bound to file id, expiry, sha256, size and content type), content sniffing, size and hash checks, structural scan, `GET /v1/files/{id}/content` (bearer token, scope check, CLEAN only, `private, no-store`, `attachment`, `nosniff`, audit row per read).
- **KYC review** (FR-ONB-05): `retailers`, `reviewRetailerKyc` (scope, document decisions, approval prerequisites, separation of duties, ON_HOLD, reject-then-resubmit as a new attempt), `tradeAccessPolicy`. `require_trade_access` is the shared gate later slices must call (KYC_NOT_VERIFIED, TRADE_HOLD, LICENCE_EXPIRED; licence date is compared in IST).
- **Profile changes and addresses** (FR-ONB-06): `requestShopProfileChange`, `reviewShopProfileChange` (licence renewal releases a trade hold and emits `TradeHoldReleased`), `upsertDeliveryAddress` (starts PENDING_CONFIRMATION).
- **Riders** (FR-ONB-07): `submitRiderOnboarding`, `reviewRiderVerification`, `riderProfiles` (self for riders, scope-filtered for staff).
- **Credit** (FR-CRD-01..04): `submitCreditApplication`, `reviewCreditApplication`, `updateRetailerCreditLimit`, `placeCreditHold`, `releaseCreditHold`, `retailerLedger`, `creditApplications`. All money is Decimal(2); terms are effective-dated and never edited (each change adds a row plus a `credit_accounts` row if missing); dual control uses `credit.dual_control_threshold`.
- **Defect fixed during this slice (slice-1 code):** a malformed scalar passed as a *variable* (e.g. `"abc"` for `Decimal`) surfaced as `INTERNAL_ERROR`; it is now `VALIDATION_FAILED` (`runtime.format_error`). Test: `test_application_amount_validation[abc]`.

## Implemented operations (+21 → 35 of 164)

Onboarding (13): registerChemist, saveOnboardingStep, uploadOnboardingDocument, submitOnboarding, retailers, reviewRetailerKyc, tradeAccessPolicy, submitRiderOnboarding, reviewRiderVerification, requestShopProfileChange, reviewShopProfileChange, upsertDeliveryAddress, riderProfiles.
Credit (7): submitCreditApplication, reviewCreditApplication, updateRetailerCreditLimit, placeCreditHold, releaseCreditHold, retailerLedger, creditApplications.
Identity (+1): verifyOtp. Nested resolvers: Shop.{licences, addresses, creditAccount, currentCreditTerms, homeWarehouse}, KycCase.shop, CreditApplication.shop, CreditHold.shop, CreditTerms.shop, ShopProfileChangeRequest.shop, RiderProfile.homeWarehouse. Full status: `phase3-operation-status.md/.csv`.

## Evidence (commands and real output)

| Command | Result | File |
| --- | --- | --- |
| `powershell -NoProfile -File scripts\phase3\run_tests.ps1 -q` | fresh PG16 test DB via `alembic upgrade head`; **324 passed, 0 failed, 0 skipped**, 2 third-party warnings (slice 1 was 252; +72) | `phase3-evidence/01-…txt`, `02-pytest-output.txt` |
| `python -m ruff check .` (backend) | All checks passed | – |
| `python scripts\phase2\p2_99_validate.py` | 51/51 | – |
| `python scripts\phase3\p3_90_status.py` | 35/164 implemented | `phase3-evidence/03-operation-status.txt` |

New test files: `test_registration_otp_integration.py`, `test_kyc_onboarding_integration.py`, `test_credit_integration.py`, `test_profile_address_rider_integration.py`, `test_unit_onboarding.py` (pure unit: GSTIN check digit, phone, licence dates, signed links, sniffing, scan). Integration tests use the real database and real filesystem storage. Covered: success, validation, scope (ADMIN out of scope, other chemist), role denial, idempotent replay and key reuse, state-machine refusals, separation of duties, audit rows and outbox events, Decimal exactness and ledger reconciliation (3,734.73 balance; 5,964.94 available).

## Requirement → operation status (this slice)

| Requirement | Operations | Status |
| --- | --- | --- |
| FR-IAM-02 OTP | registerChemist, verifyOtp | Implemented; **no production OTP provider** (OQ-03) |
| FR-ONB-02..04 wizard, upload, submit | saveOnboardingStep, uploadOnboardingDocument, submitOnboarding | Implemented |
| FR-ONB-05 review and trade access | retailers, reviewRetailerKyc, tradeAccessPolicy | Implemented |
| FR-ONB-06 changes and addresses | requestShopProfileChange, reviewShopProfileChange, upsertDeliveryAddress | Implemented |
| FR-ONB-07 riders | submitRiderOnboarding, reviewRiderVerification, riderProfiles | Implemented |
| FR-CRD-01..04 | 7 credit operations | Implemented; threshold not configured |
| Trade gate applied to ordering | `require_trade_access` | Helper ready; **not yet enforced** (orders not built) |

## Defects, gaps and risks (unresolved)

1. **Contract gaps** (the approved contract was not changed; propose CR-P3-01..05): (a) no `Shop.kycCases`/`myKycCase`, so a returning chemist cannot find their case id; (b) no `KycCase.documents`; (c) `LicenceInput` has no `issuingAuthority`; (d) no rider upload target operation (rider files must exist as `RIDER_DOCUMENT` before `submitRiderOnboarding`); (e) `tradeAccessPolicy` takes no `shopId`, so staff cannot ask for a shop.
2. **No malware engine.** The scan is structural (type sniff, size, sha256, PDF active-content names, JPEG/PNG terminators). Files are CLEAN after this check only. Decide on an AV engine before production.
3. **OTP provider (OQ-03) unresolved.** With `OTP_DELIVERY=none` (default outside local/test) registration returns `DEPENDENCY_UNAVAILABLE`. Email is stored but not verified.
4. **`credit.dual_control_threshold` is unset (OQ-06).** An ADMIN cannot approve any limit (`APPROVAL_REQUIRED`), so every approval currently needs SUPER_ADMIN. That is not true two-person control: SUPER_ADMIN is one person. Needs a business value.
5. **Ledger ordering relies on `created_at`.** `ledger_entries` has no sequence column and `created_at` defaults to the transaction time, so several entries written in one transaction tie. The finance slice must write distinct timestamps (e.g. `clock_timestamp()`) or add a sequence column via migration.
6. **Carried from slice 1, still open:** `users.version` bump on every update (spurious `VERSION_CONFLICT` risk); role authorisation is catalogue-based, not from the DB permission table; FR-IAM-01 AC4 `permissions` filtering on login not done; Redis rate limiting (`RATE_LIMITED`) not built; terms version in `acceptedTermsVersion` is stored, not validated against a published version.
7. Filesystem storage is single-node. Multi-node deployment needs an object-store driver behind the existing `Storage` protocol.
8. No performance evidence yet.

## Decision requested

Approve **Slice 3** (catalogue + procurement + inventory/FEFO), and answer: (1) accept contract change requests CR-P3-01..05? (2) business value for `credit.dual_control_threshold` (or confirm SUPER_ADMIN-only approval for now)? (3) the OTP provider for OQ-03? (4) approve the migration for risk 5 (sequence column) and slice-1 risk 1? I have stopped here and will not start Slice 3 until you approve.
