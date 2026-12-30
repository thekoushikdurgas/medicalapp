# Phase 1 gate report: requirements, workflows, role matrix, architecture

Date: 2026-12-23. Gate decision: **PASS, approved by the owner on 2026-12-23** (validator 39/39). The ADRs, requirements and role matrix were approved as written, all 65 merges accepted, and the proposed defaults approved for OQ-06, 09, 11, 15 and 16. The sections below are the report as submitted for approval; the table in section 7 is updated.

## 1. Scope of this phase

Approved inputs: Phase 0 manifest and all Phase 0 recommendations; workflow groups WF0, WF9, WF10, WF11 added; `.gitignore` update for `*.pem` and `.env.*`. Nothing was implemented in the backend, web or mobile apps in this phase.

## 2. Deliverables

| Deliverable | File |
| --- | --- |
| Approval record | `docs/architecture/decision-log.md` (DEC-001..022; 19 APPROVED) |
| Frozen manifest v1 (419 rows; 411 buildable routes: 314 web, 97 mobile) | `docs/requirements/canonical-route-manifest-v1.csv`, `route-aliases-v1.csv`, `concept-merge-decisions-v1.csv`, `non-route-artifacts-v1.csv`, `manifest-v1-report.md` |
| PRD | `docs/requirements/prd.md` |
| Functional requirements (91, each with acceptance criteria, authorisation, validation) | `functional-requirements.md/.csv` |
| Workflow specifications WF0..WF11 | `workflow-specifications.md` |
| Non-functional requirements (36) | `non-functional-requirements.md` |
| Role and permission matrix (56 capabilities, 5 roles + public) | `role-permission-matrix.md/.csv`, `api00-roles-vs-matrix.csv` |
| Authorisation abuse scenarios (AZ-01..17) | `authorization-test-scenarios.csv` |
| ADRs (14, all PROPOSED) | `docs/architecture/adr/` |
| Architecture overview | `docs/architecture/architecture-v1.md` |
| Threat model (35 threats) | `docs/architecture/threat-model.md` |
| Traceability (FR to screens, routes, operations, capabilities, scenarios, test status) | `requirements-traceability.csv`, `route-to-requirement.csv` |
| Open questions (16) | `open-questions.md` |

## 3. Commands and output

Run from the repository root (each script is self-contained; the Phase 0 outputs are inputs):

```
python scripts\phase1\p1_00_approve.py
python scripts\phase1\p1_01_freeze_manifest.py
python scripts\phase1\p1_02_manifest_report.py
python scripts\phase1\p1_03_requirements.py
python scripts\phase1\p1_04_rbac.py
python scripts\phase1\p1_05_architecture.py
python scripts\phase1\p1_06_traceability.py
python scripts\phase1\p1_99_validate.py
```

Final run of the last four (real output):

```
capabilities: 56; ops mapped: 54 (unmapped: []); ops identical to API-00 roles: 23/54
14 ADRs written
FRs=91 in-scope routes=411 uncovered=0 bad_capability_refs=0
FRs without authz scenario: 69
...
39/39 checks passed
```

The validator checks: files exist; manifest uniqueness, scope and app/role consistency; every FR has statement, actors, acceptance criteria, authorisation and validation; every non-`NEW` operation exists in API-00; every in-scope route maps to an FR; every FR maps to a capability; every API-00 operation is in the matrix; ADR structure; every FR, NFR, OQ, AZ, CAP and ADR reference in the Phase 1 documents resolves; nothing claims VERIFIED; `.gitignore` covers secrets.

## 4. Traceability coverage

| Measure | Result |
| --- | --- |
| In-scope routes mapped to at least one FR | 411 / 411 |
| FRs mapped to a capability in the role matrix | 91 / 91 |
| FRs with a manifest route | 90 / 91 (FR-GOV-07 seed import has no screen by design) |
| API-00 operations in the capability matrix | 54 / 54 |
| New operations required (not in API-00) | 61, to be defined in Phase 2 |
| FRs with a named abuse scenario | 22 / 91; the rest use the generic matrix-driven test (every capability x role x scope) |
| Automated tests written | 0. Every FR is `NOT_WRITTEN`, `NOT_VERIFIED`, `DOCUMENTED_ONLY`. This is correct for Phase 1. |

## 5. Defects, risks and findings

1. **Secrets (action needed by you):** `frontend/.env.online` is tracked in git, `contact360app.pem` sits unignored in the repo root until now (now ignored), and `docker-compose.yml` holds a development database password. Untrack with `git rm --cached frontend/.env.online`, rotate anything real in them, and decide history rewriting. I did not read or alter these files.
2. **API-00 is not a safe contract as is:** 6 operations use Float money; only 1 of 28 mutations has an idempotency key; role sets differ from the new matrix on 31 of 54 operations (`api00-roles-vs-matrix.csv`).
3. **65 concept merges** (e.g. retailer shop screens vs `RS`/`RET` codes, public legal pages) are my judgement from titles and structure; they are listed for your review (OQ-01).
4. **Shopkeeper flows added to the mobile app (ADR-0102):** because chemists are mobile-only in this manifest, Phase 5 scope is 97 routes, larger than the early prototype implied.
5. **Source gaps carried forward:** 8 frames with no HTML, 6 partial and 1 no-evidence manifest rows; no shared stylesheet in the archive, so the token set is derived from 598 embedded Tailwind configs.
6. **Not modelled:** district scope, multi-organisation (OQ-11), external licence verification.
7. Thresholds (credit dual control, adjustment approval value, lockout, return window, POD combination) are PROPOSED defaults, not source facts.

## 6. Open questions needing your answer

OQ-01..OQ-16 in `open-questions.md`. Needed before Phase 2: OQ-09 (return window), OQ-15 (statutory invoice fields and numbering), OQ-16 (backend baseline), OQ-11 (single or multiple organisations), OQ-06 (thresholds). Others are due before Phases 4, 5 or 6 as listed there.

## 7. Gate decision

| Gate criterion | Status |
| --- | --- |
| Requirements traceable to manifest and API-00 | PASS (validator 39/39) |
| Role/permission matrix complete | PASS |
| Architecture and threat model written | PASS (ADRs are PROPOSED) |
| Architecture approved by owner | PASS (2026-12-23) |
| Concept merges resolved | PASS (65 accepted) |
| Open questions | OQ-01, 06, 09, 11, 15, 16 resolved. OQ-02, 03, 05, 07, 08, 13 still open (designed with defaults); OQ-04, 10, 12, 14 due later |

**Decision: PASS.** Phase 2 (database and API contract) may start.
