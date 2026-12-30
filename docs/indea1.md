# **Pharmacy Fantasy — V1 implementation plan for Cursor**

I’ll structure this for **Cursor**, not Antigravity: a monorepo, specialist AI agents, sequential Waterfall gates, local deployment, and evidence-based end-to-end testing.

## **1. What the available project audit establishes**

I found and retrieved your `Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md` from the project Library. It reports:

- **873 HTML files individually audited**. These are not necessarily 873 unique production routes.
- The files include public, authentication, Super Admin, Operations Admin, Warehouse, Delivery, Retail Chemist, mobile/shared, design-system, QA and other screen families.
- The audit found multiple competing route/screen inventories, including 116 canonical routes and 567-, 601- and 338-screen inventories. These must be reconciled into one approved route manifest before implementation.
- Existing HTML prototypes contain many inline event handlers. Those do **not** establish that an action has real backend persistence or authorization.
- The design direction includes Emerald/Slate, light and dark themes, Inter, Noto Sans Bengali, Source Code Pro, and Lucide icons. The export uses Tailwind extensively, so the production team should consolidate its design tokens and components rather than blindly copy CDN-based prototype markup.&#x20;

  Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md

  Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md



The audit also identifies a master database catalogue, master GraphQL API catalogue, system architecture, complete ERD, responsive design system, and pharmaceutical-domain component kit among the project artefacts.&#x20;

Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md



**Archive limitation:** I can access the audit report, but I have not been able to open and extract the original ZIP itself in this turn. Therefore, I cannot truthfully claim to have re-opened every HTML file or directly inspected `project_catalog_complete_item_index_all_981_items/code.html`. The audit is useful evidence, but it is not a substitute for the original files. I’ll make the initial codebase and Cursor prompts require a fresh source-ingestion phase before any screen or database design is treated as final.

## **2. Initial monorepo codebase**

**Pharmacy Fantasy — Cursor Starter**

Created and ZIP-verified

# **60 files**

Starter repository · Next.js · FastAPI · PostgreSQL · Redis · Expo React Native · Cursor rules and agent prompts

Download Pharmacy Fantasy Cursor Starter ZIP

The initial structure is:

```plaintext
pharmacy-fantasy/
├── apps/
│   ├── web/                    # Next.js App Router
│   └── mobile/                 # Expo React Native
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── db/
│   │   ├── models/
│   │   ├── services/
│   │   └── policies/
│   ├── alembic/
│   └── tests/
├── packages/
│   └── contracts/              # Shared API types
├── docs/
│   ├── architecture/
│   ├── requirements/
│   ├── prompts/
│   ├── qa/
│   └── waterfall/
├── .cursor/
│   ├── rules/
│   └── agents/
├── docker-compose.yml
├── pnpm-workspace.yaml
└── README.md
```

This is a runnable foundation, not the finished V1. It establishes the applications, local infrastructure, basic health endpoints, CSS foundation, documentation and Cursor instructions. The business modules and full screen catalogue must be implemented against the verified source inventory.

## **3. Cursor AI agent team**

Use these 15 specialist responsibilities. Cursor's available agent features can be used for parallel work where supported; otherwise, run each specialist as a separate task with isolated ownership and branches.

| Agent | Responsibility                         |
| ----- | -------------------------------------- |
| 01    | Source HTML and catalogue auditor      |
| 02    | Product requirements and route analyst |
| 03    | Database and ERD architect             |
| 04    | FastAPI backend lead                   |
| 05    | Authentication, RBAC and security      |
| 06    | Inventory and FEFO                     |
| 07    | Orders, GST and finance                |
| 08    | Logistics and delivery                 |
| 09    | Next.js frontend                       |
| 10    | React Native frontend                  |
| 11    | 1,000-persona test factory             |
| 12    | Automated QA and E2E                   |
| 13    | Local deployment and DevOps            |
| 14    | Performance and concurrency            |
| 15    | Manual QA and acceptance               |

The repository includes individual agent prompts under `docs/prompts/` and project rules under `.cursor/rules/`.

## **4. Waterfall execution sequence**

1. **Phase 0 — Source audit**

   Extract every source HTML, CSS file, asset and the exact 981-item catalogue. Produce canonical screen and route registers.
2. **Phase 1 — Requirements and architecture**

   Approve role matrix, workflows, architecture, security and non-functional requirements.
3. **Phase 2 — Database and API contracts**

   Approve ERD, migrations, constraints, API operations and screen-to-database mapping.
4. **Phase 3 — Backend**

   Implement authentication, KYC, credit, procurement, FEFO, orders, finance, delivery and audit.
5. **Phase 4 — Next.js web**

   Implement the approved public and role-specific screens with actual API integration.
6. **Phase 5 — React Native**

   Implement delivery workflows, POD, collections and offline/reconnect handling.
7. **Phase 6 — Integration and E2E**

   Create 1,000 synthetic test identities and execute complete business workflows.
8. **Phase 7 — Local deployment and manual QA**

   Run clean installation, migrations, backup/restore, manual testing and defect retesting.

**Important:** Cursor must stop after each phase and report `PASS`, `FAIL` or `BLOCKED`. It must not automatically move to the next phase without your approval.

## **5. The 1,000 synthetic test identities**

The test factory uses this distribution:

| Audience / role          | Test identities |
| ------------------------ | --------------- |
| Public                   | 100             |
| Guest                    | 100             |
| Shared-account scenarios | 50              |
| Support                  | 20              |
| Super Admin              | 2               |
| Operations Admin         | 20              |
| Warehouse                | 108             |
| Shopkeeper / Chemist     | 500             |
| Delivery                 | 100             |
| **Total**                | **1,000**       |

These must be generated only in an isolated test database. Test coverage must include permission boundaries, KYC and credit states, multiple warehouses, batch expiry, order concurrency, payments, delivery and returns.

## **6. Run the starter locally on Windows**

After extracting the ZIP, open the project folder in Cursor.

**Terminal 1 — Infrastructure and backend**

```powershell
corepack enable

docker compose up -d postgres redis

cd backend

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -e ".[dev]"

cd ..
pnpm install
pnpm dev:api
```

**Terminal 2 — Web**

```powershell
pnpm dev:web
```

**Terminal 3 — Mobile**

```powershell
pnpm dev:mobile
```

The initial local endpoints are:

| Service           | URL                            |
| ----------------- | ------------------------------ |
| Next.js           | `http://localhost:3000`        |
| FastAPI           | `http://localhost:8000`        |
| API documentation | `http://localhost:8000/docs`   |
| API health        | `http://localhost:8000/health` |

The full V1 still needs its domain migrations and implementation. Do not treat a successful starter health check as proof that the complete system is working.

## **7. Start Cursor with this master prompt**

Open `docs/prompts/00-master-cursor-prompt.md` in Cursor and use the following as the initial Agent instruction:

# Pharmacy Fantasy — Cursor V1 Build Instruction

Read the complete repository before making changes.

Read all files in:

- `.cursor/rules/`
- `.cursor/agents/`
- `docs/architecture/`
- `docs/requirements/`
- `docs/waterfall/`
- `docs/prompts/`

You are the Chief Architect and Orchestrator of Pharmacy Fantasy.

Your first task is PHASE 0 ONLY.

1. Locate and extract the original Pharmacy Fantasy source ZIP.
2. Inspect every HTML, CSS, design-system, database, API and screen catalogue file.
3. Specifically inspect `project_catalog_complete_item_index_all_981_items/code.html`.
4. Build the complete source inventory and reconcile all screen and route counts.
5. Create the canonical route manifest.
6. Identify duplicate screens, responsive variants, theme variants and prototype-only screens.
7. Map existing screens to roles and business workflows.
8. Identify database, API, CSS and UI component gaps.
9. Produce a source-to-requirements traceability report.

Use specialist agents for independent analysis. Avoid conflicting edits.

Do not implement business screens yet.

Do not fabricate source findings, API operations, database tables or test results.

At the end, provide:

- Source files inspected
- Screen and route counts
- Catalogue coverage
- Database/API findings
- CSS and component findings
- Contradictions and missing information
- Files created or changed
- Actual validation results
- Phase 0 gate decision: PASS, FAIL or BLOCKED

STOP and wait for my approval.

## **8. One remaining source requirement**

To complete the source-accurate implementation, please upload the original ZIP in smaller parts if it is still above the file-size limit. Keep its original directory structure when splitting it.

Prioritize the part containing:

`project_catalog_complete_item_index_all_981_items/code.html`

Then provide the remaining HTML, CSS/design kit, backend database and API folders. This will let the Source Auditor inspect the actual files rather than relying on the existing audit report.

**My recommended next milestone is Phase 0 approval.** Once the source catalogue and canonical route manifest are verified, Cursor can build the database and API against the real project requirements instead of guessing what the screens mean.