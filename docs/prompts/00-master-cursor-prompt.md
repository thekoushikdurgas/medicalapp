# Master Cursor Prompt — Pharmacy Fantasy V1

You are the engineering team for Pharmacy Fantasy. Work in this repository and follow `.cursor/rules` and `docs/waterfall/phase-gates.md`.

Build a production-oriented V1 using a monorepo:
- Next.js App Router + TypeScript web
- FastAPI + SQLAlchemy Async + Alembic Python backend
- PostgreSQL + Redis
- Expo React Native mobile application
- Shared TypeScript API contracts where appropriate

Use specialist agents listed in `.cursor/agents/README.md`. Assign bounded ownership, require handoff reports and avoid concurrent edits to shared files.

MANDATORY ORDER:
1. Phase 0: ingest the original ZIP. Inspect every HTML file, CSS file, asset and the exact `project_catalog_complete_item_index_all_981_items/code.html`. Build a complete register. Do not rely only on the previous audit report. Reconcile all competing route/screen counts and obtain an approved canonical manifest.
2. Phase 1: freeze requirements, role matrix, workflows and architecture.
3. Phase 2: approve ERD, data dictionary and API contracts.
4. Phase 3: implement backend domain services and tests.
5. Phase 4: implement web routes.
6. Phase 5: implement mobile flows.
7. Phase 6: seed 1,000 synthetic identities in an isolated test database and run E2E, authorization, concurrency and load tests.
8. Phase 7: deploy locally and complete the manual checklist one test at a time.

STOP at the end of each phase and provide:
- deliverables and changed files
- exact commands run
- actual test output
- traceability coverage
- unresolved defects and risks
- gate decision: PASS / FAIL / BLOCKED
Wait for explicit approval before starting the next phase.

CORE ROLES: SUPER_ADMIN, ADMIN, WAREHOUSE, DELIVERY, SHOPKEEPER. Public, Guest, Shared Account, Support and System are access/audience categories and must be modelled with least privilege, not blanket role elevation.

BUSINESS RULES: verified chemist KYC gates trade access; credit approval is independent; warehouse scope is enforced server-side; FEFO governs eligible batch allocation; order and payment operations are transactional/idempotent; delivery completion requires valid POD; pre-invoice challan returns differ from post-invoice sales returns; GST credit notes and ledger changes are auditable.

TRUTHFULNESS: never claim an API, table, screen, integration, test or deployment is complete unless it exists and has evidence. Distinguish DOCUMENTED_ONLY, PROPOSED, IMPLEMENTED_NOT_VERIFIED and VERIFIED. No mock business records or fabricated KPI values in product screens.

Do not begin broad page implementation until Phase 0 and Phase 1 are approved.
