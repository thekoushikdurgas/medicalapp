# Non-functional requirements (Phase 1)

Status: `PROPOSED`. The source archive and the repository contain no measured targets, so every number below is a proposal for you to confirm or change at the gate. Each NFR states how it will be verified so that Phase 3–7 can produce evidence instead of claims.

| ID | Area | Requirement | Verification (phase) |
|---|---|---|---|
| NFR-SEC-01 | Authentication | Password hashing with Argon2id; access token TTL 15 min; refresh rotation with reuse detection; lockout per FR-IAM-01. | Unit + security tests (P3) |
| NFR-SEC-02 | Authorisation | Deny by default; role, scope and ownership checks in a central policy layer, never in clients; every operation has a permission-matrix row. | Role-matrix test over every operation (P3, P6) |
| NFR-SEC-03 | Data protection | TLS everywhere outside local dev; secrets only from environment or a secret store; no secrets in git (`.gitignore` covers `.env.*`, `*.pem`, `*.key`). | Secret scan in CI (P3) |
| NFR-SEC-04 | Documents | KYC and POD files in private object storage, served only through authorised, short-lived signed URLs; content-type sniffing; size caps. | Integration tests (P3) |
| NFR-SEC-05 | Input handling | All inputs validated server-side; parameterised queries only; output encoding; rate limits on auth, OTP, enquiry and search. | Security tests, fuzz of validators (P3) |
| NFR-SEC-06 | Web security | CSP without `unsafe-inline` for scripts, secure cookies/HSTS (if cookies are used), CSRF protection, no third-party runtime CDNs for fonts/icons (assets bundled). | Header tests (P4) |
| NFR-PRV-01 | Privacy | Personal data minimised; PII masked in logs and audit values; export and deletion handling defined per retention policy. | Log review test (P3) |
| NFR-PRV-02 | Retention | Retention periods for KYC documents, invoices, ledger and audit must be set by the owner (legal input); until then nothing is deleted. | Owner decision (OQ-02) |
| NFR-DAT-01 | Money | Decimal/NUMERIC for all money, quantities of money-bearing units; INR explicit; rounding rule documented once and reused. | Property tests (P3) |
| NFR-DAT-02 | Time | Timezone-aware timestamps stored in UTC; display in Asia/Kolkata; business dates (expiry, invoice date) are dates, not timestamps. | Unit tests (P3) |
| NFR-DAT-03 | Integrity | Foreign keys, check constraints, unique keys for business identifiers; append-only tables (ledger, audit, stock movements) enforced by DB permissions and triggers. | Migration + constraint tests (P2, P3) |
| NFR-DAT-04 | Concurrency | Stock, credit and numbering use transactions with explicit locking; no read-modify-write outside a transaction. | Concurrency tests (P3, P6) |
| NFR-DAT-05 | Idempotency | Retryable mutations take an idempotency key; keys retained at least 24 h with request hash. | API tests (P3) |
| NFR-PER-01 | Latency | p95 read operations <= 500 ms and p95 write operations <= 1000 ms at the Phase 6 load, measured on the local release candidate. | Load test (P6) |
| NFR-PER-02 | Load profile | Phase 6 uses 1,000 isolated synthetic actors; throughput target is defined with the owner before P6 (OQ-14). | Load test (P6) |
| NFR-PER-03 | Pagination | Every list endpoint is paginated (default 25, max 100) and sorts on indexed columns. | API tests (P3) |
| NFR-REL-01 | Availability | V1 targets a single-region deployment; availability and RPO/RTO targets are not given by the source. Proposal: RPO <= 15 min, RTO <= 4 h for production. | Backup/restore drill (P7) |
| NFR-REL-02 | Backups | Automated database backups with a tested restore. | Restore test (P7) |
| NFR-REL-03 | Mobile resilience | Delivery app works offline for cached trips with queued actions replayed idempotently; no data loss on app kill. | Device tests (P5) |
| NFR-OBS-01 | Logging | Structured JSON logs with correlation id, no PII/secrets; audit events separate from logs. | Log tests (P3) |
| NFR-OBS-02 | Health | `/health` (liveness) and a readiness check for database and cache; metrics endpoint. | Existing health test + new (P3) |
| NFR-UX-01 | States | Every screen has loading, empty, error, success and permission-denied states; offline where applicable. | State coverage test per route (P4, P5) |
| NFR-UX-02 | Accessibility | WCAG 2.2 AA for web: keyboard operable, visible focus, contrast, labelled form controls, reduced motion, screen-reader landmarks; mobile follows platform accessibility. | Automated (axe) + manual (P4, P5, P7) |
| NFR-UX-03 | Responsive | Web breakpoints 320, 375, 768, 1024, 1280, 1440; visual regression baselines per primary screen family; screens without a source screenshot use rendered baselines. | Visual tests (P4) |
| NFR-UX-04 | Numbers | Tabular numerals for money, quantities, invoice numbers; Indian digit grouping for INR. | Unit/visual tests (P4) |
| NFR-I18N-01 | Languages | English required; Bengali for the screens that have Bengali variants in the source (6 entities) and for navigation and system messages; the rest follows an owner-approved list (OQ-12). Strings externalised; no text in images. | i18n lint + review (P4, P5) |
| NFR-I18N-02 | Market | India: INR, GST, IST. No Bangladesh/BDT content (DEC-005). | Content scan (P4) |
| NFR-CMP-01 | Browsers | Latest two major versions of Chrome, Edge, Firefox, Safari for the web app. | Cross-browser smoke (P4) |
| NFR-CMP-02 | Mobile | Android is the V1 target (emulator and at least one physical device); iOS is not a V1 gate. | Device tests (P5) |
| NFR-MNT-01 | Code quality | Type-checked TypeScript (strict), Python type hints with mypy/ruff, lint and format in CI. | CI (P3, P4, P5) |
| NFR-MNT-02 | Contracts | One API contract source (GraphQL schema + REST OpenAPI for the REST edge); TS types generated, never hand-copied. | CI check (P2, P3) |
| NFR-MNT-03 | Styling | Semantic CSS design tokens (`.pf-*`), no Tailwind, no runtime CDN. | Lint (P4) |
| NFR-TST-01 | Tests | Each FR has automated tests tied to its acceptance criteria; the traceability matrix is regenerated and checked in CI. | Traceability check (P3+) |
| NFR-TST-02 | Evidence | No phase is marked complete without command output or a reproducible test result stored in the repository. | Gate reports |
| NFR-OPS-01 | Environments | Local (Docker Compose) is the V1 deployment target for acceptance (Phase 7); production hosting is out of Phase 1 scope. | Phase 7 |
| NFR-LEG-01 | Compliance | GST invoice, credit note and challan content follow the statutory field list; the owner (or an advisor) confirms the list before Phase 2 freezes it. e-Way bill and GST portal filing are out of V1. | Owner/legal review (OQ-15) |
