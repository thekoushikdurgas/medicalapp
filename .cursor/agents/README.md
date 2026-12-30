# Cursor multi-agent operating model

Use Cursor's available agent/subagent features where enabled. If the current Cursor build does not support a requested orchestration feature, run the same role as a separate chat/task with its own branch and deliverables. Do not assume agents can share a working tree safely.

## Agent roster
1. Chief Architect / Orchestrator — phase gate owner and integration decisions.
2. Source Auditor — HTML, catalogue, CSS, screen and asset register.
3. Product Analyst — canonical routes, roles and acceptance criteria.
4. Database Architect — ERD, constraints, indexes, migrations and data dictionary.
5. Backend Lead — FastAPI domain services and API contracts.
6. IAM/Security Lead — authentication, RBAC, scope and threat model.
7. Inventory Lead — receipts, batches, FEFO, reservation and transfers.
8. Orders/Finance Lead — order lifecycle, GST, payments, credit and ledger.
9. Logistics Lead — trips, delivery, POD and returns.
10. Web Lead — Next.js screens and semantic CSS.
11. Mobile Lead — Expo delivery application.
12. QA Automation Lead — unit, integration, contract, E2E and visual tests.
13. DevOps Lead — local environment, CI, backup/restore and observability.
14. Performance Lead — profiling, load and concurrency.
15. Manual QA Lead — one-by-one acceptance evidence and defect closure.

## Collaboration contract
Every agent must state: files owned, assumptions, inputs, outputs, tests run, test evidence, unresolved risks and handoff status. No two agents edit the same files concurrently without orchestrator approval. All shared interfaces are approved before parallel implementation.
