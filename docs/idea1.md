# **Pharmacy Fantasy V1 — Product Blueprint, Monorepo & Codex Swarm Execution**

**Project name:** Read This Pharmacy Fantasy\
**Architecture:** Full-stack monorepo\
**Development methodology:** Waterfall with mandatory phase gates\
**Agent architecture:** Main Swarm Orchestrator + specialized sub-agents\
**Business model:** Hybrid B2B pharmaceutical wholesale and distribution\
**Initial deployment:** Local development and testing environment

The objective is to turn your existing Stitch designs, HTML prototypes, Cookbook Kit, technical documentation and business requirements into a functional pharmaceutical distribution platform—not simply reproduce static HTML screens.

## **1. Initial ZIP file audit**

I have successfully accessed your `Pharmacy_Fantasy.zip` archive and located the requested `pharmacy_fantasy_cookbook_kit/code.html`.

ZIP file entries

# **2,540**

HTML files

# **849**

PNG design references

# **839**

Uncompressed size

# **550.8 MB**

**Cookbook Kit located**

Pharmacy Fantasy — Cookbook v3.0

### **Source inventory by major namespace**

Super Admin

186

Warehouse

186

Operations Admin

140

Retail / Chemist

69

Public

57

Delivery

32

Authentication

28

Other kits and shared modules

151

These are counts of HTML files based on their directory prefixes, not counts of approved unique production routes. Desktop variants, mobile variants, design boards, dialogs and duplicate concepts need to be reconciled before implementing the final routing architecture.

## **2. Cookbook Kit findings**

Your Cookbook v3.0 is a particularly important source because it contains design, engineering, database, API and quality assurance specifications together.

| Cookbook specification                                  | Documented value |
| ------------------------------------------------------- | ---------------- |
| Engineering pillars                                     | 14               |
| Cookbook views                                          | 120              |
| Canvas screens                                          | 776              |
| Desktop designs                                         | 336              |
| Mobile designs                                          | 440              |
| HTML design kits                                        | 76               |
| Designed database tables                                | 62               |
| Documented GraphQL operations                           | 48               |
| Proposed GraphQL operations                             | 16               |
| Tracked audit gaps                                      | 125              |
| Live implemented database tables, according to cookbook | 0                |

### **Critical findings**

The cookbook explicitly states that its screens, sample datasets, ERDs, API specifications and QA matrices are design and specification artifacts. It does not establish that the PostgreSQL database, FastAPI services, GraphQL resolvers or live RBAC system are operational.

I also identified conflicting information within the cookbook:

- Different sections reference 116 and 336 routes.
- Canvas inventories reference different screen and node totals.
- Tailwind removal is declared complete in one section, while another describes legacy Tailwind debt.
- The architecture excludes a supplier portal, whereas your previously approved hybrid distribution model includes both supplier portal and internal purchase entry.
- Older Markdown specifications permit instant chemist activation, conflicting with your approved admin-controlled onboarding.

These discrepancies must be addressed in the requirements-baseline phase. An agent must not treat a design-board readiness badge as proof that a production implementation passes its tests.

## **3. Approved V1 product scope**

The requirements baseline should preserve your earlier product-owner decisions instead of allowing outdated prototype specifications to override them.

| Requirement          | V1 decision                                                      |
| -------------------- | ---------------------------------------------------------------- |
| Business model       | Hybrid pharmaceutical distribution                               |
| Primary customer     | Wholesale chemist                                                |
| Supplier management  | Supplier portal + internal purchase entry                        |
| Chemist registration | Mandatory admin approval                                         |
| Stock visibility     | Limited available quantity                                       |
| Ratings              | Product and supplier ratings with verified-purchase restrictions |
| Payments             | Advance payment and approved credit                              |
| Purchase ingestion   | Manual entry, PDF, image and structured file imports             |
| Discounts            | Manual discounts, quantity-based schemes and promotional offers  |
| Inventory allocation | FEFO with batch traceability                                     |
| Web application      | Next.js                                                          |
| Mobile application   | React Native, Android-first                                      |
| Backend              | Python FastAPI                                                   |
| API                  | Strawberry GraphQL                                               |
| Database             | PostgreSQL                                                       |
| Styling              | Custom semantic CSS, zero Tailwind                               |
| Languages            | English and Bengali                                              |

## **4. Recommended system architecture**

## **5. Initial monorepo directory structure**

```plaintext
read-this-pharmacy-fantasy/
├── AGENTS.md
├── README.md
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
├── compose.yaml
├── Makefile
├── .env.example
├── .gitignore
├── .codex/
│   ├── config.toml
│   └── agents/
├── .github/
│   └── workflows/
├── apps/
│   ├── web/
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (public)/
│   │   │   │   ├── (auth)/
│   │   │   │   ├── super-admin/
│   │   │   │   ├── operations/
│   │   │   │   ├── warehouse/
│   │   │   │   ├── chemist/
│   │   │   │   ├── supplier/
│   │   │   │   ├── delivery/
│   │   │   │   ├── account/
│   │   │   │   └── support/
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   ├── styles/
│   │   │   ├── hooks/
│   │   │   ├── lib/
│   │   │   └── providers/
│   │   └── tests/
│   └── mobile/
│       ├── app/
│       ├── components/
│       ├── features/
│       ├── navigation/
│       ├── services/
│       └── tests/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── db/
│   │   ├── graphql/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── permissions/
│   │   ├── workers/
│   │   ├── utils/
│   │   └── main.py
│   ├── alembic/
│   ├── scripts/
│   ├── tests/
│   ├── Dockerfile
│   └── pyproject.toml
├── packages/
│   ├── design-tokens/
│   ├── ui-web/
│   ├── ui-native/
│   ├── graphql-client/
│   ├── contracts/
│   ├── validation/
│   ├── permissions/
│   └── localization/
├── database/
│   ├── schemas/
│   ├── seeds/
│   ├── fixtures/
│   └── verification/
├── design/
│   ├── original-stitch/
│   ├── cookbook/
│   ├── screen-manifest/
│   ├── component-manifest/
│   └── visual-baselines/
├── docs/
│   ├── PRD.md
│   ├── PROJECT.md
│   ├── ROLES.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── frontend.md
│   ├── backend.md
│   ├── pages.md
│   ├── DEPLOYMENT.md
│   ├── ui_ux_audit.md
│   ├── TODO.md
│   ├── waterfall/
│   ├── architecture/
│   └── decisions/
├── swarm/
│   ├── prompts/
│   ├── assignments/
│   ├── contracts/
│   ├── handoffs/
│   └── reports/
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   └── monitoring/
├── scripts/
├── tests/
│   ├── e2e/
│   ├── security/
│   ├── performance/
│   ├── accessibility/
│   └── visual/
└── reports/
    ├── audit/
    ├── coverage/
    ├── screenshots/
    └── acceptance/
```

## **6. Main Swarm Orchestrator and sub-agents**

The main orchestrator must own the requirements baseline, task dependencies, agent coordination, integration, and final acceptance. Specialized agents should have isolated responsibilities.

**SWARM-00 — Main Orchestrator**

Planning · Coordination · Integration · Phase gates

SWARM-01

Product Manager

PRD and scope

SWARM-02

Source Auditor

849 HTML files

SWARM-03

UX Architect

Routes and interactions

SWARM-04

Design System

Custom CSS and tokens

SWARM-05

Database Architect

Schema and migrations

SWARM-06

Security Engineer

Auth and permissions

SWARM-07

Backend Engineer

FastAPI services

SWARM-08

API Engineer

GraphQL contracts

SWARM-09

Web Engineer

Next.js applications

SWARM-10

Mobile Engineer

React Native applications

SWARM-11

Data Engineer

Synthetic seed data

SWARM-12

QA Engineer

Functional and E2E tests

SWARM-13

Accessibility Auditor

UI and device parity

SWARM-14

DevOps Engineer

Local deployment

SWARM-15

Performance Engineer

Load and concurrency

SWARM-16

Acceptance Auditor

Independent final review

These are proposed agent assignments for Codex, not agents that have already been launched.

## **7. Waterfall execution model**

00

**Source discovery**

Extract and inventory every HTML, PNG, kit, CSS rule and specification.

Gate: Complete source inventory

01

**Requirements engineering**

PRD, business rules, roles, scope and acceptance criteria.

Gate: Approved PRD baseline

02

**System design**

Architecture, canonical routes, database ERD and API contracts.

Gate: Approved architecture

03

**UI/UX engineering**

Reusable components, semantic CSS and responsive screen specifications.

Gate: Design system acceptance

04

**Database and security**

PostgreSQL migrations, RBAC, onboarding, audit logging.

Gate: Schema and security tests

05

**Backend implementation**

Procurement, inventory, FEFO, orders, finance and logistics.

Gate: Domain and integration tests

06

**GraphQL implementation**

Queries, mutations, pagination, authorization and contracts.

Gate: API contract tests

07

**Next.js implementation**

Every approved web page, component and interaction.

Gate: Web build and route tests

08

**React Native implementation**

Chemist and delivery mobile application workflows.

Gate: Native build and device tests

09

**Synthetic data generation**

1,000 user personas and minimum 10,000 records per eligible business table.

Gate: Data integrity checks

10

**Local integration and deployment**

Start services, migrate, seed and connect all applications.

Gate: Service health checks

11

**Testing and manual verification**

Functional, E2E, security, accessibility, visual and load testing.

Gate: Evidence-backed test results

12

**Final V1 acceptance**

Resolve defects, verify traceability and prepare handoff.

Gate: Independent acceptance audit

No subsequent implementation phase should begin until its prerequisite gate passes. Parallel work by sub-agents is permitted within an approved phase.

## **8. Master Codex prompt**

Create the monorepo folder, place your original ZIP and Markdown documentation inside it, and use the following master prompt in Codex.

# MASTER PROMPT — READ THIS PHARMACY FANTASY V1

Act as an elite Principal Product Manager, Enterprise Software Architect, Engineering Manager and autonomous multi-agent Swarm Orchestrator.

Your mission is to build a complete, functional, locally deployed, thoroughly tested V1 of **Read This Pharmacy Fantasy**, a hybrid B2B pharmaceutical wholesale distribution platform.

## 1. Source of truth

Read every project document, extract Pharmacy_Fantasy.zip safely and inspect every HTML file, PNG reference, CSS block, script, design kit, component, screen, panel and specification.

Give special priority to:

`pharmacy_fantasy_cookbook_kit/code.html`

Also inspect PROJECT.md, PRD.md if present, ROLES.md, DATABASE.md, API.md, frontend.md, backend.md, pages.md, ui_ux_audit.md, TODO.md, INDEX.md and DEPLOYMENT.md.

Do not assume any prototype or documented implementation is functional. Establish the actual state through source inspection and runtime testing.

Preserve the original source artifacts.

## 2. Product decisions

Implement hybrid pharmaceutical distribution with both supplier portal and internal procurement entry.

The primary commercial user is a wholesale chemist.

Chemist activation requires admin approval. Support limited available-stock visibility, approved credit, advance payments, configurable discounts, quantity-based schemes, verified-purchase ratings, FEFO allocation, batch traceability, purchase invoice PDF/image ingestion and manual review.

Support English and Bengali.

Build all approved public, guest, shared account, support, system, Super Admin, Operations Admin, Warehouse, Supplier, Chemist and Delivery Rider experiences.

## 3. Engineering architecture

Create a monorepo named `read-this-pharmacy-fantasy`.

Use:

- Next.js App Router with TypeScript for web.
- React Native with Expo for Android-first mobile applications.
- Python FastAPI for backend.
- Strawberry GraphQL for typed API.
- SQLAlchemy and Alembic.
- PostgreSQL as the primary database.
- Redis for cache and background jobs where required.
- S3-compatible local object storage for documents and proof of delivery.
- Docker Compose for local infrastructure.
- Shared GraphQL contracts, validation, design tokens and localization.

Choose compatible, supported dependency versions, record the decision and commit lockfiles.

## 4. Design rules

Remove Tailwind from production application code.

Use custom, semantic, reusable and uniquely named `pf-*` CSS classes.

Implement global design tokens, sidebar CSS, layouts, responsive grids, typography, tables, forms, buttons, drawers, panels, dialogs, modals, popovers, notifications, charts and all required UI states.

Reuse semantic components. Do not convert every modal, drawer or device variant into an unnecessary standalone production route.

Preserve every source screen in a traceability manifest, even when consolidated.

Implement native React Native components for mobile. Do not wrap the web application in a WebView as a substitute for native development.

## 5. Multi-agent Swarm

Create a main orchestrator and sixteen specialized agent assignments for product management, source audit, UX architecture, design system, database, security, backend, GraphQL, web, mobile, data engineering, QA, accessibility, DevOps, performance and final acceptance.

Use actual Codex-supported agent capabilities where available. If native agent spawning is unavailable, execute the same assignments sequentially and record that limitation.

Use isolated file ownership or worktrees to prevent conflicting modifications. Every agent must submit changed files, test commands, test output, unresolved issues and handoff contracts.

The orchestrator owns integration and phase gates.

## 6. Waterfall

Execute phases 00–12 in dependency order:

00 Source discovery\
01 Requirements baseline\
02 Architecture and database/API design\
03 Design system\
04 Database and security\
05 Backend services\
06 GraphQL\
07 Next.js\
08 React Native\
09 Synthetic data\
10 Local deployment\
11 Complete verification\
12 Independent V1 acceptance

Do not mark any phase as passed without evidence.

Do not silently resolve contradictory product requirements. Record conflicts in an architecture decision register.

## 7. Database and seed data

Implement the reconciled database schema based on the Cookbook's 62 designed tables and all approved additional requirements.

Create deterministic synthetic data with a fixed random seed.

Create 1,000 test personas/user-type profiles mapped to legitimate business roles and permissions. Do not create 1,000 privileged security roles merely to satisfy a numerical target.

Generate at least 10,000 valid rows per eligible business table. Generate additional parent rows when needed to satisfy foreign keys, uniqueness and one-to-one relationships.

Document exceptions for configuration tables, migration metadata, fixed enumerations and tables where artificial padding violates business invariants.

Ensure financial reconciliation, stock balance consistency, valid order transitions, valid ownership and realistic relationships.

Mark all seed data as synthetic. Never send real messages, execute real payments or use production credentials.

## 8. Verification

Run migrations against a clean local PostgreSQL database.

Run seed scripts twice to verify idempotency.

Run backend unit tests, integration tests, GraphQL authorization tests, frontend builds, web browser E2E tests, mobile tests, accessibility tests, visual tests and performance tests.

Manually review each canonical screen and every referenced variant against its source design.

Test every actionable button, form, filter, search, pagination, menu, modal, drawer, permission boundary and navigation link.

Capture screenshots, logs, test results and defect evidence.

Never fabricate passing tests, screenshots, manual verification or deployment results.

## 9. Completion criteria

Every source design must have an implementation or explicitly approved consolidation decision.

Every approved route must have a functioning screen.

Every operational workflow must use the real backend and database.

Every role must have positive and negative permission tests.

No unresolved critical or high-severity defect may remain.

All required phase gates must pass.

Produce a final V1 acceptance report containing actual commands, test results, row counts, screen coverage, source traceability, known limitations and local startup instructions.

Begin with Phase 00. Do not jump directly into random implementation.

## **9. Database volume strategy**

Your request for 1,000 user types and 10,000 rows per database table requires careful interpretation to avoid breaking the database architecture.

### **Seed-data volume planner**

Business database tables

Minimum records per table

Test user personas

Illustrative database record target

# **6,20,000**

1,000 test personas, excluding additional parent records needed for relational integrity.

The cookbook's 62 designed tables would represent a nominal **620,000-row dataset** at 10,000 records per table.

However, generating that many records indiscriminately would be a mistake. For example, if the database requires 10,000 chemist profiles and 10,000 delivery profiles, their corresponding unique user accounts must also exist.

The data-generation agent should preserve relationships, permissions, inventory quantities and accounting invariants rather than padding tables with meaningless rows.

## **10. End-to-end acceptance scenarios**

| Test ID | Complete workflow                                     |
| ------- | ----------------------------------------------------- |
| E2E-001 | Chemist registration → KYC → admin approval → login   |
| E2E-002 | Supplier onboarding → approval → procurement          |
| E2E-003 | Purchase PDF/image upload → extraction → human review |
| E2E-004 | Purchase invoice → stock batch creation               |
| E2E-005 | Chemist search → catalog → cart → checkout            |
| E2E-006 | Approved credit validation → order placement          |
| E2E-007 | Advance payment → reconciliation → order              |
| E2E-008 | Warehouse queue → FEFO reservation → picking          |
| E2E-009 | Packing → delivery challan → rider assignment         |
| E2E-010 | Rider pickup → transit → signature → POD              |
| E2E-011 | Invoice generation → chemist invoice history          |
| E2E-012 | Challan return → stock reconciliation                 |
| E2E-013 | Invoice return → credit note → ledger adjustment      |
| E2E-014 | Expired batch → blocked allocation                    |
| E2E-015 | Simultaneous orders → overselling prevention          |
| E2E-016 | Unauthorized access → server-side denial              |
| E2E-017 | Operations Admin → prohibited Super Admin escalation  |
| E2E-018 | Verified purchase → rating submission                 |
| E2E-019 | Mobile offline operation → synchronization            |
| E2E-020 | Backup → database restore → integrity verification    |

## **11. Actual completion status**

| Deliverable                       | Status        |
| --------------------------------- | ------------- |
| ZIP successfully accessed         | Completed     |
| Archive inventory                 | Completed     |
| Cookbook content inspected        | Completed     |
| Requirements conflicts identified | Completed     |
| Proposed monorepo structure       | Prepared      |
| Swarm architecture                | Prepared      |
| Waterfall execution plan          | Prepared      |
| Master Codex prompt               | Prepared      |
| Exhaustive per-file HTML audit    | Incomplete    |
| Downloadable initial codebase     | Not created   |
| Actual agent execution            | Not performed |
| PostgreSQL data generation        | Not performed |
| Local deployment                  | Not performed |
| Manual screen verification        | Not performed |
| End-to-end runtime tests          | Not performed |

**Important limitation:** I could inspect your archive and prepare the architecture and execution instructions, but I did not complete the exhaustive HTML audit, generate a runnable monorepo archive, spawn the actual Codex agents or deploy the application. Docker and PostgreSQL executables were also unavailable in the inspected environment.

My recommended engineering decision is to make the Cookbook Kit the primary design reference, preserve your previously approved product decisions as the business authority, and require a reconciled screen, database and API manifest before implementing V1. This prevents hundreds of prototype variants from turning into disconnected, duplicated production pages.