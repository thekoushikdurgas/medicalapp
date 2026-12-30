# Product requirements document: Pharmacy Fantasy V1 (Phase 1)

Status: `PROPOSED`, awaiting your Phase 1 approval. Nothing described here is implemented (`DOCUMENTED_ONLY`); the repository currently contains a health endpoint, a landing page and a placeholder mobile screen.

Related documents: `functional-requirements.md` (91 requirements), `workflow-specifications.md`, `non-functional-requirements.md`, `role-permission-matrix.md`, `canonical-route-manifest-v1.csv` and `manifest-v1-report.md`, `open-questions.md`, ADRs in `docs/architecture/adr/`, `docs/architecture/threat-model.md`.

## 1. Purpose

Pharmacy Fantasy is a B2B pharmaceutical distribution platform for India. Verified retail chemists order medicines and trade products from distributor warehouses; the distributor runs onboarding, credit, procurement, FEFO inventory, order fulfilment, delivery with proof of delivery, returns with GST credit notes, and finance with an auditable ledger.

## 2. Goals (testable)

| ID | Goal | How it will be shown (phase) |
|---|---|---|
| G1 | Only KYC-verified chemists can see trade prices and place orders; the backend enforces it. | Authorisation tests per operation (P3, P6) |
| G2 | Credit approval is a separate decision from KYC and is enforced at order time without race conditions. | Concurrency test: parallel orders cannot exceed the limit (P6) |
| G3 | Stock is allocated by FEFO from eligible batches inside the caller's warehouse scope; overselling is impossible. | Concurrency + scope tests (P3, P6) |
| G4 | Order placement and payment recording are transactional and idempotent. | Retry tests (P3, P6) |
| G5 | A delivery is complete only with a valid POD. | API + device tests (P3, P5) |
| G6 | Returns are modelled correctly: pre-invoice challan return versus post-invoice sales return with a GST credit note. | Workflow tests (P3, P6) |
| G7 | Invoices, credit notes, payments and ledger entries are immutable and auditable; outstanding always reconciles to the ledger. | Reconciliation tests (P3, P6) |
| G8 | Every approved route is implemented with real API data, all UI states, accessibility and responsive behaviour. | Route coverage + visual + axe tests (P4, P5) |
| G9 | No fabricated business data or KPI appears in a product screen. | Content scan + empty-state tests (P4, P5) |

## 3. Non-goals for V1

- Clinical advice, dosing, interactions or substitution recommendations (explicitly excluded by `v1-domain-workflows.md`). The source screen `PUB-KC` (Medicine Knowledge & Research Center) is therefore flagged out of scope pending your decision.
- Supplier portal or supplier login (suppliers are internal records, FR-PRC-01).
- e-Way bills, GST portal filing, payment gateway settlement and marketplace integrations (no source specification; may be added later).
- Rider payroll, route optimisation, live turn-by-turn navigation inside the product (maps deep links only).
- Consumer (patient) ordering. All buyers are verified businesses.
- Web app for SHOPKEEPER and DELIVERY (DEC-002).
- District-level scoping (DEC-004).

## 4. Users, roles and access categories

Five roles (fixed): SUPER_ADMIN, ADMIN (operations admin), WAREHOUSE, DELIVERY, SHOPKEEPER. Public, Guest, Shared Account, Support and System are audiences with explicit allow-lists, not roles (FR-IAM-10). Sub-role names found in the source (for example picker, billing clerk) are permission groups under WAREHOUSE or ADMIN (DEC-003). See `role-permission-matrix.md`.

| Role | Primary client | Core jobs |
|---|---|---|
| SUPER_ADMIN | Web | Organisation, warehouses, roles and permissions, global settings, audit, financial oversight |
| ADMIN | Web | Chemist KYC and credit review, order exceptions, procurement approval, delivery oversight, collections, reports |
| WAREHOUSE | Web (tablet and desktop) | Receiving, stock, FEFO, picking and packing, invoices and challans, transfers, returns inspection |
| DELIVERY | Expo mobile app | Accept trips, pickup verification, deliver with POD, collect payments, settle cash |
| SHOPKEEPER | Expo mobile app | Onboarding, catalogue, cart and orders, tracking, invoices, payments, credit, returns, support |

## 5. Scope and release content

From the frozen manifest (`manifest-v1-report.md`): 411 routes to implement (314 web, 97 mobile), derived from 487 screen entities after merging 68 duplicates; 7 workspace hubs and 135 boards/design artefacts are context only. Counts are by workflow in the manifest report. Requirements: 91 functional (12 workflow groups), 36 non-functional.

| Workflow | Source status | Requirements |
|---|---|---|
| WF1 onboarding, WF2 credit, WF3 procurement, WF4 inventory/FEFO, WF5 orders, WF6 delivery, WF7 returns, WF8 finance | approved (`v1-domain-workflows.md`) | per `functional-requirements.md` |
| WF0 identity, WF9 public site, WF10 comms/support/system, WF11 governance/reporting | added in Phase 0, approved 2026-12-23 | same |

## 6. Business rules (binding)

1. Verified chemist KYC gates trade access (FR-ONB-05).
2. Credit approval is independent of KYC (FR-CRD-02).
3. Warehouse scope is enforced on the server (FR-INV-11, FR-IAM-07).
4. FEFO governs allocation of eligible batches (FR-INV-03).
5. Order and payment operations are transactional and idempotent (FR-ORD-05, FR-FIN-03).
6. Delivery completion requires a valid POD (FR-DLV-06).
7. Challan returns differ from sales returns (FR-RET-01/02).
8. GST credit notes and ledger changes are auditable and immutable (FR-RET-04, FR-FIN-05, FR-GOV-01).
9. Medicine catalogue and trade data require verified source governance; no clinical recommendations (FR-ORD-01).

## 7. Assumptions

| ID | Assumption | Impact if wrong |
|---|---|---|
| A1 | Single distributor organisation operating several warehouses/branches in India (INR, GST, IST). | Multi-tenant design would change the data model (OQ-11) |
| A2 | Shopkeeper and delivery are served by one Expo app with role-based navigation (ADR-0102). | Two apps or a PWA would change Phase 5 |
| A3 | Registration can begin on the web or in the app; onboarding continues in the app (OQ-04). | Changes the web auth route set |
| A4 | Language: English with Bengali for the screens that have Bengali variants (NFR-I18N-01). | More translation work |
| A5 | Local Docker Compose is the V1 acceptance deployment (Phase 7). | Production hosting needs its own ADR |
| A6 | Third-party channels (SMS/email provider) are not selected; OTP needs a decision before Phase 3 (OQ-03). | Blocks auth flows needing OTP |

## 8. Dependencies and risks

| ID | Risk | Mitigation |
|---|---|---|
| R1 | The source API (54 ops) and table (110 names) lists are inconsistent. | Phase 2 produces one reconciled contract (DEC-007/008) |
| R2 | 65 concept merges are judgements from titles. | You review them at this gate; any rejection splits the row |
| R3 | 8 frames lack source HTML; 94 folders lack screenshots. | Acceptance criteria come from requirements, visual baselines from renders (DEC-016, DEC-018) |
| R4 | Statutory GST document fields are not specified in the source. | Owner/advisor confirms field list before Phase 2 (OQ-15) |
| R5 | Secrets hygiene: tracked `frontend/.env.online` and a loose `.pem` in the working tree. | `.gitignore` updated; you must untrack and rotate (see gate report) |
| R6 | Thresholds (credit dual control, adjustment approval, return window, shelf life) are proposals. | Listed in `open-questions.md`; confirmed before Phase 2 |

## 9. Acceptance and traceability

Every requirement has acceptance criteria, authorisation, validation and screens; every in-scope route maps to at least one requirement (`requirements-traceability.csv`, checked by `scripts/phase1/p1_99_validate.py`). Phase 3–7 test evidence will attach to the same ids.
