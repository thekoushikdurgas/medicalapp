# Phase 0 gate report: source discovery

Gate (from `docs/waterfall/phase-gates.md`): *user-approved canonical route/screen manifest.*

## Decision

| Question | Result |
| --- | --- |
| Are the Phase 0 deliverables complete? | **PASS** (39/39 validator checks, see §4) |
| May Phase 1 start? | **BLOCKED** until you approve the manifest and decide the 10 open items below |
| Overall Phase 0 gate | **BLOCKED, awaiting your approval.** No agent may waive it. |

Not a FAIL: nothing in the source prevents completion. It is BLOCKED because the gate is defined as your approval, and because the source contradicts itself on points only you can settle.

## 1. Source inspected

- `docs/Pharma B2B Distribution Platform.zip` (144,715,669 bytes) and its extract: 961 folders, 1,831 files (961 `code.html`, 869 PNG, 1 md). ZIP and extract are identical on name, size and CRC32. 0 exact duplicate HTML files.
- `project_catalog_complete_item_index_all_981_items/code.html` (981 rows parsed), `pharmacy_fantasy_design_system.md`, the API-00 / DB-00 hubs, 9 domain-suite boards, 5 data-prototype boards, the semantic-CSS foundation board, and all 961 HTML files by script (not by hand).
- Repo files: `README.md`, `.cursor/rules/*`, `docs/requirements/v1-domain-workflows.md`, `docs/architecture/initial-architecture.md`, `docs/waterfall/phase-gates.md`, `apps/*`, `backend/*`, `packages/contracts`.
- Prior outputs (`docs/1/`, `pharmacy-fantasy/`) were used only as claims to re-verify. Not edited.

## 2. Counts and coverage

| Item | Result |
| --- | --- |
| Catalogue rows | 981 = 914 frames + 55 boards + 11 headers + 1 design md (the board's "12 headers" counts the md) |
| Frames with an HTML folder | 961 (each folder referenced exactly once); **8 frames have no HTML** (SA-31, 32, 34, 36, 46, 52, 77 desktop; SA-77 mobile) |
| Classification | 833 screens, 7 workspace hubs, 6 Bengali variants, 49 design-kit, 16 arch/QA, 19 composite route boards, 10 domain suites, 5 data prototypes, 7 theme, 9 shell, 8 responsive, 11 headers, 1 md |
| Canonical screen entities | **487** (480 screens + 7 hubs); 746 primary device frames; 94 duplicate rows (73 same-title, 21 code collisions) |
| Entities by role | SHOPKEEPER 104, WAREHOUSE 91, SUPER_ADMIN 90, ADMIN 68, DELIVERY 56, plus public/auth/shared categories (screens only; hubs excluded) |
| Screen families | 31 (`screen-family-register.csv`) |
| Routes | 0 of 981 are routes by themselves; 80 entities have an explicit source route; 407 have a PROPOSED route; 8 collision groups (18 entities) |
| Catalogue coverage | 981/981 rows registered and classified; 487/487 entities in the manifest; 103/487 entities have any API/table link |

## 3. Findings summary

**Database / API** (`db-api-extraction.md`): API-00 lists 54 operations (39 documented, 13 proposed, 1 future, 1 missing); hub text claims 57. 74 of 95 screen-declared operation names are not in API-00. 62 "tables" are claimed; 30 / 70 / 110 are listed (DB-00 / bulk / union). 6 operations use Float money; 1 of 19 state-changing operations has an idempotency key. Bangladesh/BDT residue in up to 16 files.

**CSS / components** (`css-token-and-component-report.md`): the design system defines 52 colour, 12 typography, 28 spacing and 15 radius tokens, and 24 component families (170 components). The component sheets are not in the archive. 957 files each carry their own inline `.pf-*` CSS (no shared sheet; `styles/tokens.css` is referenced by 958 files and missing). 598 files embed a Tailwind config, which the project forbids. The repo has 9 CSS variables and 0 components.

**Assets** (`asset-report.md`): no logo, font, favicon or icon files ship; fonts and Lucide load from CDNs (some `@latest`); 94 folders lack screenshots; the iconography board's SVG sets are referenced but absent.

**Prior claims** (`prior-claims-verification.md`): 981/961/1,831 and 173/318/170, 116, 13 reproduce. 873 HTML, 931+78, "0 Tailwind", "95/95 wired", "62 tables", "52/62", "~260 routes" do not.

**Traceability** (`source-to-requirements-traceability.md`): every business requirement is `DOCUMENTED_ONLY` or `MISSING` in code. The repo has health endpoints and a landing page only.

## 4. Validation evidence

Command: `python scripts/phase0/p0_99_validate.py` (run after `run_all.py` completed all extraction steps with exit 0):

```
39/39 checks passed
```

Checks include: 981 unique catalogue ids; 914/55/11/1 kinds; 961 folders on disk equal 961 matched folders; 8 unmatched frames; class counts sum to 981; 622 unique entity ids; no row marked VERIFIED; 54 API ops with expected status/type split; 110 table names; 31 families / 487 entities; all deliverables exist; DEC-001..022 present.

Limits of this evidence: the validator checks that the generated artefacts agree with each other and with the directory listing. It does not prove the source content is correct, and the classification rules (workflow, role) are heuristics that need your review. No application test was run, because Phase 0 produced no application code. Nothing is `VERIFIED`.

## 5. Open items that block Phase 1 (see `decision-log.md`)

1. DEC-001: route prefixes (`/retail` vs `/chemist` vs `/shopkeeper`, `/delivery` vs `/rider`, `/admin` vs `/ops`).
2. DEC-002: which apps serve which role (Next.js vs Expo; PWA claim vs the Expo architecture).
3. DEC-004: district scope (no table defines it).
4. DEC-006: API style (GraphQL vs REST).
5. DEC-007: operation catalogue authority (54 vs 95).
6. DEC-008: table dictionary authority (30 / 62 / 70 / 110).
7. DEC-015: canonical code space per role (`RS-01..31` / `DB-01..21` recommended).
8. DEC-016: 8 frames missing from the archive.
9. DEC-021: pre-existing working-tree deletions and the backend baseline.
10. **DEC-022 (new): secrets hygiene.** `frontend/.env.online` appears in `git ls-files`; `contact360app.pem` is untracked and not ignored. I did not read either. Add ignore rules and rotate anything that was ever committed before the first commit.

Also needing your yes/no: the proposed groups WF0, WF9, WF10, WF11 (not in `v1-domain-workflows.md`), and approval of the 487-entity manifest, including the heuristic workflow/role tags.

## 6. Files created or changed

Created by Phase 0 (none outside `docs/` and `scripts/phase0/`):

- `docs/source-audit/`: `source-inventory-summary.md`, `html-file-register.csv`, `catalogue-981-register.csv`, `catalogue-item-classification.csv`, `css-token-register.csv`, `css-token-and-component-report.md`, `asset-report.md`, `prior-claims-verification.md`, `phase0-gate-report.md`, and `_*.json` fact files.
- `docs/requirements/`: `canonical-route-manifest.csv`, `route-reconciliation-report.md`, `screen-family-register.csv` and `.md`, `source-to-requirements-traceability.md`, `_manifest-summary.json`, `_route-facts.json`, `_workflow-tables.md`.
- `docs/architecture/`: `api-operation-register.csv`, `db-table-register.csv`, `screen-data-api-db-matrix.csv`, `db-api-extraction.md`, `decision-log.md`, `_*.json`.
- `scripts/phase0/`: 16 Python files including `run_all.py` and `p0_99_validate.py`.

Not touched: the source archive and ZIP, `docs/1/`, `pharmacy-fantasy/`, any `.env*` or `.pem` file, the plan file, and the pre-existing git deletions/modifications (`git status` shows them unchanged).
Pre-existing files left unchanged: `v1-domain-workflows.md`, `initial-architecture.md`.

## 7. Reproduce

```
cd scripts/phase0
python run_all.py        # about 8 minutes (disk-bound), ends with the validator
python p0_99_validate.py # about 5 seconds
```

**Stopped here. Phase 1 will not start until you approve.**
The Phase 0 report is detailed and has a clear distinction between **successful source discovery** and **approval to proceed**. I agree with its overall gate decision:

Phase 0: BLOCKED — awaiting owner approval

The 39/39 validator checks establish consistency of the generated audit artefacts. They do not establish that every inferred role, workflow, route or API is correct. I would not approve all 487 screen entities and their heuristic tags without qualification.

## **1. My recommended decisions for DEC-001 to DEC-022**

These are proposed defaults for your approval, not decisions already made.

| Decision                       | Recommended resolution                                                                                                                                                                                   |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| DEC-001 — Route prefixes       | Standardize on `/shopkeeper`, `/warehouse`, `/delivery`, `/admin`, `/super-admin`, `/auth`. Public pages use `/`.                                                                                        |
| DEC-002 — Web and mobile       | Next.js serves all browser-based roles. Expo React Native is the native mobile app, initially focused on Delivery. Do not treat PWA and Expo as interchangeable.                                         |
| DEC-004 — District scope       | Add a first-class `districts` entity. Each active district has one designated responsible Operations Admin; Super Admin has global access.                                                               |
| DEC-006 — API style            | GraphQL with Strawberry as the primary business API. REST remains available for health checks, webhooks, file uploads and other suitable endpoints.                                                      |
| DEC-007 — API catalogue        | Preserve all 95 discovered operation names in the reconciliation register. API-00's 54 operations are the documented baseline; the remaining names require validation before implementation.             |
| DEC-008 — Database catalogue   | Retain all 110 discovered table names in the source register. Do not create 110 production tables automatically. Deduplicate and reconcile DB-00, bulk and union catalogues before approving the schema. |
| DEC-015 — Code space           | Approve `RS-01..31` for screen families and `DB-01..21` for database domains, provided the register defines each identifier uniquely.                                                                    |
| DEC-016 — Missing frames       | Preserve the eight missing frames as unresolved source items. Do not invent their designs. Recover their references or approve implementation from a documented specification.                           |
| DEC-021 — Working-tree changes | Preserve all existing changes and deletions. Inspect their ownership and history before modifying or restoring anything. Treat the existing backend as a starter, not a completed domain backend.        |
| DEC-022 — Secrets              | Immediate security action. Stop before committing or deploying until secret exposure has been assessed and remediation is complete.                                                                      |

### **Important detail about DEC-022**

Do not read or expose the contents of the `.env.online` or `.pem` files in reports.

The security agent should:

1. Add appropriate `.gitignore` rules while preserving `.env.example`.
2. Remove accidentally tracked secret files from Git tracking without deleting local copies unnecessarily.
3. Scan current Git history for exposed credentials.
4. Rotate or revoke any credentials that were ever committed.
5. Verify the repository contains no active secrets before the first clean commit.

This is a security prerequisite, not an optional later enhancement.

## **2. Workflow groups and screen-manifest approval**

I recommend the following:

- **WF0, WF9, WF10 and WF11:** Do not reject these groups, but defer their approval until their exact definitions, business ownership and screen mappings are documented.
- **487 canonical screen entities:** Approve the entity inventory as a source-discovery result, subject to unresolved screens and duplicates.
- **Heuristic role/workflow classifications:** Approve as provisional classifications only. Do not use them as final authorization rules.
- **487 entities versus routes:** Keep these separate. A screen entity is not automatically a URL, and a URL is not automatically a separate screen.

The screen manifest should retain the source identifier, title, role, workflow, route status, device variant, theme, API references, DB references and classification confidence.

## **3. Architecture decisions I would freeze for V1**

## **Pharmacy Fantasy V1 architecture**

**Next.js Web Application**

Public · Super Admin · Admin · Warehouse · Shopkeeper · Delivery web

**FastAPI + Strawberry GraphQL**

Authentication · RBAC · Domain services · Validation · Audit

**PostgreSQL**

System of record

**Redis**

Cache and coordination

**Expo React Native**

Native delivery application · POD · offline workflows

The backend must remain authoritative for stock, FEFO, pricing, KYC, credit, payments and warehouse permissions. Neither web nor mobile should independently implement these business rules.

## **4. Conditions before Phase 1**

I would require these deliverables:

- DEC-001 through DEC-022 have recorded dispositions.
- The canonical route manifest is approved.
- The 487 screen entities have provisional classification labels clearly distinguished from verified classifications.
- The four additional workflow groups have definitions and ownership.
- The 8 missing frames have recovery or waiver decisions.
- The API and database catalogues have reconciliation plans.
- Secrets remediation is complete.
- Pre-existing Git changes are documented and protected.

Phase 1 should then freeze the PRD, role/permission matrix, domain workflows, architecture and security requirements.

## **5. Approval required**

I recommend approving the decisions above as the default decision package, with the following exceptions: WF0/WF9/WF10/WF11 definitions, the eight missing frames, and any unresolved Git changes must remain explicitly open until evidence is available.

**Do you approve this recommended decision package as the basis for closing Phase 0 and starting Phase 1, with those exceptions remaining open?**