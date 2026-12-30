# V1 Waterfall phases and exit gates

## Phase 0 — Source discovery
Deliver source file inventory, 981-item catalogue register, screen family register, CSS/token report, asset report, DB/API extraction and unresolved contradictions. No production page coding. Gate: user-approved canonical route/screen manifest.

## Phase 1 — Requirements and architecture
Deliver PRD, role/permission matrix, workflows, non-functional requirements, architecture decision records and threat model. Gate: requirements traceability and architecture approval.

## Phase 2 — Database and API contract
Deliver ERD, data dictionary, constraints, migration plan, API schema, error model, idempotency and event contracts. Gate: contract review and migration dry run.

## Phase 3 — Backend foundation and domain services
Implement auth, scope policies, KYC, credit, catalogue, procurement, inventory/FEFO, orders, finance, logistics, audit. Gate: unit/integration/security tests.

## Phase 4 — Web application
Implement approved route manifest in Next.js with real API integration. Gate: route coverage, accessibility, responsive and visual tests.

## Phase 5 — Mobile application
Implement delivery flows and shared API contracts in Expo. Gate: Android device/emulator tests, offline/reconnect and POD tests.

## Phase 6 — Integration and synthetic personas
Seed 1,000 isolated synthetic actors. Run contract, role matrix, full workflow, concurrency and load tests. Gate: all critical scenarios pass with evidence.

## Phase 7 — Local deployment and manual acceptance
Run clean setup, migrations, backup/restore, manual checklist and defect retests. Gate: signed release candidate checklist.

A failed gate returns to the owning phase. No agent may silently waive a gate.
