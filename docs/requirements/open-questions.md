# Open questions for the owner (Phase 1)

Each item is referenced from a requirement. Where I needed a default to keep writing, it is marked PROPOSED in the requirement; reply per item with "accept default" or your value. Items marked **before Phase 2** block the database/API contract; the rest can wait for their phase.

## Resolutions recorded 2026-12-23

- **ACCEPTED (owner chose "use proposed defaults"):** OQ-06, OQ-09, OQ-11, OQ-15, OQ-16 take the "Default used" value below. The thresholds in OQ-06 are stored as configurable settings, not constants.
- **ACCEPTED:** OQ-01, all 65 concept merges as written; `PUB-KC` stays out of scope.
- **STILL OPEN, designed with the default but changeable:** OQ-02, OQ-03, OQ-05, OQ-07, OQ-08, OQ-13 (also due before Phase 2) and OQ-04, OQ-10, OQ-12, OQ-14 (due later). Phase 2 models these so a different answer needs configuration or a small migration, not a redesign, and marks them `PENDING_OWNER` where it matters.

| ID | Question | Default used | Needed by |
|---|---|---|---|
| OQ-01 | Review the 65 concept merges (`concept-merge-decisions-v1.csv`) and the flag on `PUB-KC` (out of scope under the no-clinical-advice rule). | Merges accepted as proposed; `PUB-KC` excluded | Before Phase 4 route work |
| OQ-02 | Retention periods for KYC documents, invoices, ledger and audit logs (legal input). | Nothing is deleted | Before Phase 2 |
| OQ-03 | OTP and notification channels: SMS and/or email provider, templates, sender identity. | In-app and push only; OTP channel undecided | Before Phase 3 auth |
| OQ-04 | Where does chemist registration start: web (AUTH-04) or app (RET-OB-01)? | Either; onboarding continues in the app | Before Phase 4 |
| OQ-05 | Licence-expiry hold rule and address-change approval (FR-ONB-05, FR-ONB-07). | Hold on primary licence expiry; addresses need first-use confirmation | Before Phase 2 |
| OQ-06 | Thresholds: dual-control credit limit, stock-adjustment approval value, lockout counts. | None set; configurable settings | Before Phase 2 |
| OQ-07 | Scheme and offer model (bonus quantity, discount, eligibility, stacking). | Percent discount and bonus quantity, no stacking | Before Phase 2 |
| OQ-08 | POD combination: signature AND photo, or OTP alternative? | Signature or OTP, plus photo | Before Phase 2 |
| OQ-09 | Return window and eligibility by product class. | 7 days from delivery | Before Phase 2 |
| OQ-10 | Is public delivery tracking wanted in V1? | Tokenised page, status only | Before Phase 4 |
| OQ-11 | One organisation or several? (SA-30 "Organizations Directory" versus single `organizationProfile`.) | One organisation with branches and warehouses | Before Phase 2 |
| OQ-12 | Bengali scope: all screens, or only the 6 source variants plus navigation and system messages? | The latter | Before Phase 4 |
| OQ-13 | Names of permission groups (sub-roles) to seed under each role. | Derived from source titles in Phase 2 | Before Phase 2 |
| OQ-14 | Load target for Phase 6 (orders per minute, concurrent users). | Defined with you before Phase 6 | Before Phase 6 |
| OQ-15 | Statutory field list for GST invoice, credit note and challan; invoice series and numbering rules; place-of-supply logic. | Standard GST tax invoice fields; series per warehouse per financial year | Before Phase 2 |
| OQ-16 | Backend baseline (DEC-021): confirm that the current health-only scaffold is the starting point and that `docs/1` code is not reused. | Current scaffold; no reuse | Before Phase 2 |
