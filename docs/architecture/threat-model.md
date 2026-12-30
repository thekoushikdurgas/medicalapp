# Threat model v1 (Phase 1)

Method: STRIDE over the trust boundaries of `architecture-v1.md`. Status `APPROVED` (owner approval 2026-12-23). Mitigations are requirements for later phases; none is implemented. Residual risk is a judgement for you to accept.

## 1. Assets

| ID | Asset | Why it matters |
|---|---|---|
| AS-1 | Credentials, sessions, tokens | account takeover enables every other threat |
| AS-2 | KYC documents, licences, GSTIN, phone, address | personal and business identity data |
| AS-3 | Trade prices, schemes, credit terms | commercial confidentiality, fraud |
| AS-4 | Stock, batches, reservations | oversell, theft concealment, expired-drug sale |
| AS-5 | Ledger, invoices, credit notes, payments | financial integrity and statutory records |
| AS-6 | POD evidence, delivery locations | proof of delivery, rider privacy |
| AS-7 | Audit log | non-repudiation |
| AS-8 | Secrets and keys | environment compromise |

## 2. Actors and trust boundaries

External: guest, chemist (SHOPKEEPER), rider (DELIVERY), staff (WAREHOUSE, ADMIN, SUPER_ADMIN), attacker (anonymous or authenticated). Boundaries: internet to client; client to API; API to database/cache/storage; worker to providers (SMS/email/push); developer workstation to repository.

## 3. Threats and mitigations

| ID | STRIDE | Threat | Mitigation (requirement) | Test | Residual |
|---|---|---|---|---|---|
| T-AUTH-01 | S | Credential stuffing or brute force on login/OTP | Rate limits, lockout, generic errors, OTP limits (FR-IAM-01/02, NFR-SEC-01) | Auth rate-limit tests; AZ-12 | Medium until lockout and OTP thresholds are set (OQ-03, OQ-06) |
| T-AUTH-02 | S | Stolen refresh token reuse | Rotation with reuse detection, hashed storage, revoke family (ADR-0112) | Session tests | Low |
| T-AUTH-03 | E | Client-supplied role, scope or warehouse id trusted | Server resolves role/scope per request; ignore client claims (NFR-SEC-02) | AZ-17 | Low |
| T-AUTH-04 | E | Insecure direct object reference across shops/warehouses | Ownership and scope checks in policy layer; opaque ids; list filters (FR-INV-11) | AZ-01, AZ-04, AZ-05 | Low if every operation passes the layer; High if missed, so the matrix test covers every operation |
| T-AUTH-05 | E | Self-escalation by editing own role/scope | Forbid self-edit; SUPER_ADMIN guard (FR-IAM-05/06) | AZ-06, AZ-07 | Low |
| T-ONB-01 | S/T | Fake chemist or forged licence obtains trade access | KYC review, document retention, licence dates, hold on expiry (FR-ONB-04/05) | AZ-02, AZ-10 | Medium: human review quality, no external licence verification in V1 |
| T-ONB-02 | I | KYC documents exposed via guessable URLs | Private storage, signed short-lived URLs, access audit (ADR-0111, NFR-SEC-04) | AZ-15 | Low |
| T-ONB-03 | T | Upload of malicious file | Type sniffing, size cap, quarantine state, no execution, download as attachment (NFR-SEC-04) | Upload tests | Low-medium (malware scanning not specified) |
| T-CRD-01 | T | Race to exceed credit limit with parallel orders | One transaction with credit-row lock (FR-CRD-03) | Concurrency test | Low |
| T-CRD-02 | E | Single admin raises limit improperly | Dual control above threshold, audit (FR-CRD-02) | AZ-11 | Medium until threshold set (OQ-06) |
| T-ORD-01 | T | Price/quantity tampering in requests | Server-side pricing and quote; ignore client price (FR-ORD-04) | AZ-17 | Low |
| T-ORD-02 | R/T | Duplicate order from retries or double tap | Idempotency key with request hash (FR-ORD-05) | AZ-14 | Low |
| T-INV-01 | T | Oversell the last stock | Locked FEFO allocation in fixed order (FR-INV-03) | Concurrency test | Low |
| T-INV-02 | T | Silent stock edits to hide theft | Immutable movements, reasoned adjustments, approval (FR-INV-05) | AZ-13 | Medium: collusion between roles |
| T-INV-03 | T | Expired or quarantined batch sold | Eligibility rules, daily quarantine job (FR-INV-06) | FEFO tests | Low |
| T-FIN-01 | T | Ledger or invoice altered after issue | DB role INSERT/SELECT only; reversals as new rows (ADR-0110) | AZ-13 | Low |
| T-FIN-02 | R | Payment recorded twice or disputed | Idempotency, receipts, reconciliation (FR-FIN-03/04) | AZ-14 | Low |
| T-FIN-03 | T | Invoice numbering gaps or duplicates | Sequence allocated in issuing transaction (ADR-0110) | Numbering tests | Low |
| T-DLV-01 | S/R | POD forged or completed remotely | POD requirements, timestamp, optional location, evidence hash, audit (FR-DLV-06) | AZ-09 | Medium: social engineering at the shop |
| T-DLV-02 | I | Rider sees other trips or customer data beyond need | Assigned-only access (CAP-33) | AZ-08 | Low |
| T-DLV-03 | T | Offline queue replay creates duplicates or stale writes | Client ids, idempotent replay, conflict display (FR-DLV-10) | Device tests | Low |
| T-DLV-04 | I | Location privacy | Collect only during active trips; retention per OQ-02 | Review | Medium until retention set |
| T-API-01 | D | Abusive queries or exports exhaust resources | Pagination caps, rate limits, async exports with row caps (NFR-PER-03, FR-GOV-03) | Load tests | Low |
| T-API-02 | D/I | GraphQL depth/complexity abuse and introspection leakage | Depth/complexity limits, disable introspection in production, persisted queries (ADR-0104) | API tests | Low |
| T-API-03 | T | Injection (SQL, template, CSV formula) | Parameterised queries, output encoding, CSV formula escaping (NFR-SEC-05) | Fuzz/validators | Low |
| T-WEB-01 | T | XSS or CSRF on web | CSP, framework escaping, SameSite cookies, CSRF tokens (NFR-SEC-06, ADR-0112) | Header and browser tests | Low |
| T-WEB-02 | T | Third-party CDN compromise (fonts/icons today load from CDNs in the source) | Bundle fonts and icons, pin versions (ADR-0108) | CSP test | Low |
| T-GOV-01 | R | Actions without audit trail | Audit in same transaction; append-only (FR-GOV-01) | AZ-13 | Low |
| T-GOV-02 | I | Sensitive data in logs/audit values | Masking and no-secret rule (NFR-PRV-01) | Log tests | Low |
| T-GOV-03 | E | Seed/test endpoints reachable in production | `bulkSeedImport` disabled outside non-production (FR-GOV-07) | AZ-16 | Low |
| T-PUB-01 | D | Spam through partner enquiry and contact forms | Rate limit, captcha/honeypot, validation (FR-PUB-03) | Tests | Low |
| T-PUB-02 | I | Public tracking token guessing | Unguessable expiring tokens, status only (FR-PUB-04) | Tests | Low (feature pending OQ-10) |
| T-SEC-01 | I | Secrets committed to source control | `.gitignore` for `.env.*`/`*.pem`/`*.key`; secret scan in CI; rotate leaked values (NFR-SEC-03) | CI scan | **High today**: `frontend/.env.online` is tracked in git, `contact360app.pem` is an untracked loose key, `docker-compose.yml` has a dev password literal. Needs owner action |
| T-SEC-02 | T | Dependency compromise | Lockfiles, audit in CI, pinned versions | CI | Medium |
| T-SEC-03 | R | Backup theft or failed restore | Encrypted backups, restore drill (NFR-REL-02) | Phase 7 drill | Medium until drilled |

## 4. Abuse cases that must be tested (index)

AZ-01 to AZ-17 in `docs/requirements/authorization-test-scenarios.csv`, plus the concurrency scenarios in FR-CRD-03 and FR-INV-03, idempotency scenarios in FR-ORD-05 and FR-FIN-03, and the POD scenarios in FR-DLV-06.

## 5. Out of scope for this model

Physical security, insider collusion beyond role separation, provider-side (SMS/email/push) compromise, DDoS at network layer, and regulatory review of drug-sale rules. These need separate owner decisions.
