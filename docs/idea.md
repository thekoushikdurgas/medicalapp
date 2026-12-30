# **Pharmacy Fantasy — V1 Monorepo, Antigravity Swarm & Waterfall Implementation Plan**

The target should be a single monorepo containing three independently buildable applications:

1. **Web:** Next.js App Router, TypeScript, Apollo Client and custom CSS only.
2. **Backend:** Python FastAPI, Strawberry GraphQL, SQLAlchemy Async and PostgreSQL.
3. **Mobile:** React Native with Expo and TypeScript, sharing the same backend and authentication system.

The project should be developed in Antigravity using a coordinated group of specialist agents, with one orchestrator controlling the implementation sequence, code reviews, integration and testing.

## **1. Source archive inspection — important limitation**

I located your uploaded archive:

`Pharma B2B Distribution Platform.zip`

Its size is **144,715,669 bytes (approximately 138 MiB)**. The available file-processing interface rejected it because the maximum materialization size is 100 MiB. I therefore have not yet been able to unzip and inspect all its HTML files, the `project_catalog_complete_item_index_all_981_items/code.html` file, design-kit files or CSS files.

I have inspected the available Pharmacy Fantasy project documentation, including the API, backend, database, project architecture, frontend, roles, screen inventory, deployment and UI/UX audit references.

Those documents establish the main operating model:

- Pharmaceutical wholesale distribution in West Bengal.
- Five established operational roles.
- FEFO inventory allocation.
- GST invoices, delivery challans, returns and advance payments.
- JWT authentication and Strawberry GraphQL.
- PostgreSQL and Redis.
- A Tailwind-free Next.js frontend.

They also identify existing gaps: incomplete RBAC guards, missing logistics services, missing reusable UI components, inadequate responsive styling and incomplete QA.

**Before finalizing the code against all 981 catalogue items, split the ZIP into smaller archives (each under 100 MiB) and upload them.** Include the original directory structure. I will not pretend that the archive's HTML catalogue or design files have already been reviewed.

For now, the following is the implementation-ready V1 foundation and Antigravity execution specification. It deliberately makes the catalogue import a required first-phase task once the archive becomes accessible.

## **2. Target architecture**

## **Pharmacy Fantasy monorepo**

**Web application — Next.js**

Public website · Guest · Shared Account · Support · Super Admin · Operations Admin · Warehouse · Shopkeeper

Next.js App Router · TypeScript · Apollo Client · Pure CSS

**Mobile application — React Native**

Shopkeeper mobile experience · Delivery Rider · Notifications · Camera · Signature/POD

Expo · TypeScript · React Navigation or Expo Router

**Shared API contract**

**Python backend**

FastAPI · Strawberry GraphQL · Service layer · Authentication · RBAC

REST for health, files and selected integrations; GraphQL for domain operations

**PostgreSQL**

Relational source of truth, migrations, audit history

**Redis**

Cache, rate limits, queues and event coordination

**Local infrastructure**

Docker Compose · PostgreSQL · Redis · API · Web · Mobile development server · Test runners

### **Technology decisions**

| Layer             | V1 technology                                            |
| ----------------- | -------------------------------------------------------- |
| Web               | Next.js App Router, TypeScript                           |
| Web styling       | CSS Modules and global semantic CSS; no Tailwind         |
| Mobile            | React Native + Expo                                      |
| Backend           | Python 3.12+, FastAPI                                    |
| GraphQL           | Strawberry                                               |
| ORM               | SQLAlchemy 2.0 Async                                     |
| Database          | PostgreSQL                                               |
| Cache / jobs      | Redis                                                    |
| Migrations        | Alembic                                                  |
| Authentication    | Short-lived JWT access + rotating refresh tokens         |
| Testing           | Pytest, Vitest, Playwright, React Native Testing Library |
| Local deployment  | Docker Compose                                           |
| API documentation | OpenAPI + GraphQL schema                                 |
| CI                | GitHub Actions                                           |

**Important:** use one shared backend and one source of truth. Do not create separate business databases for web and mobile.

## **3. Initial monorepo directory structure**

Create the root folder named `pharmacy-fantasy`.

```plaintext

pharmacy-fantasy/
│
├── apps/
│   ├── web/
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (public)/
│   │   │   │   ├── (auth)/
│   │   │   │   ├── (workspace)/
│   │   │   │   │   ├── super-admin/
│   │   │   │   │   ├── operations/
│   │   │   │   │   ├── warehouse/
│   │   │   │   │   ├── shopkeeper/
│   │   │   │   │   └── support/
│   │   │   │   ├── api/
│   │   │   │   ├── layout.tsx
│   │   │   │   └── globals.css
│   │   │   ├── components/
│   │   │   ├── features/
│   │   │   ├── hooks/
│   │   │   ├── lib/
│   │   │   ├── styles/
│   │   │   └── types/
│   │   ├── tests/
│   │   ├── package.json
│   │   └── tsconfig.json
│   │
│   └── mobile/
│       ├── app/
│       ├── src/
│       │   ├── components/
│       │   ├── features/
│       │   │   ├── auth/
│       │   │   ├── shopkeeper/
│       │   │   ├── delivery/
│       │   │   └── notifications/
│       │   ├── navigation/
│       │   ├── services/
│       │   ├── hooks/
│       │   ├── theme/
│       │   └── types/
│       ├── tests/
│       ├── app.json
│       └── package.json
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── api/
│   │   ├── graphql/
│   │   │   ├── resolvers/
│   │   │   ├── types/
│   │   │   └── schema.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   ├── models/
│   │   │   └── session.py
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── policies/
│   │   ├── events/
│   │   ├── workers/
│   │   └── main.py
│   ├── alembic/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   ├── security/
│   │   └── e2e/
│   ├── scripts/
│   ├── pyproject.toml
│   └── alembic.ini
│
├── packages/
│   ├── api-contracts/
│   ├── shared-types/
│   ├── validation/
│   ├── test-fixtures/
│   └── design-tokens/
│
├── docs/
│   ├── source-catalog/
│   ├── architecture/
│   ├── database/
│   ├── api/
│   ├── roles/
│   ├── screens/
│   ├── workflows/
│   ├── testing/
│   └── deployment/
│
├── infrastructure/
│   ├── docker/
│   ├── scripts/
│   └── monitoring/
│
├── tests/
│   ├── contracts/
│   └── end-to-end/
│
├── .github/
│   └── workflows/
│
├── .env.example
├── .gitignore
├── compose.yaml
├── package.json
├── pnpm-workspace.yaml
├── README.md
└── Makefile

```

### **Architectural boundaries**

- Web and mobile may share generated API types and validation schemas, but not browser-specific components.
- React Native must not import Next.js components or CSS.
- Backend services own business rules, calculations and authorization.
- GraphQL resolvers should remain thin and delegate to services.
- Database changes must use Alembic migrations.
- Every operational action must be recorded in an audit trail where appropriate.
- No secrets, real passwords or private credentials in source control.

## **4. Roles and 1,000-user testing strategy**

There are nine requested audience categories, but they should not all become nine unrestricted backend roles.

| Audience           | Access model                                 |
| ------------------ | -------------------------------------------- |
| Public             | Anonymous public content                     |
| Guest              | Limited anonymous or temporary access        |
| Shared Account     | Account membership and delegated permissions |
| Support & System   | Restricted support permissions               |
| Super Admin        | Global administrator                         |
| Operations Admin   | District-scoped administrator                |
| Warehouse Operator | Assigned warehouse permissions               |
| Shopkeeper         | Own verified pharmacy account                |
| Delivery Rider     | Assigned delivery permissions                |

### **What 1,000 users means**

I recommend building a **1,000-persona automated test population**, not 1,000 privileged production accounts.

Suggested distribution:

| Test persona           | Quantity  |
| ---------------------- | --------- |
| Public visitors        | 100       |
| Guest users            | 100       |
| Shared-account members | 50        |
| Support users          | 20        |
| Super Admin            | 2         |
| Operations Admin       | 20        |
| Warehouse Operators    | 108       |
| Shopkeepers            | 500       |
| Delivery Riders        | 100       |
| **Total**              | **1,000** |

These are test personas, not real users. They must use synthetic identities, isolated test data and non-production credentials.

The Super Admin and Operations Admin tests must include authorization boundaries. In particular, Operations Admin must not create or assign Super Admin accounts.

**District ownership rule:** every active district should have exactly one designated responsible Operations Admin, with historical assignments retained. Temporary vacancy and reassignment need explicit handling. Enforce the rule in the database and service layer, not just the UI.

## **5. Antigravity swarm team**

Use one orchestrator and specialist agents. Agents should work in separate owned folders or branches, not edit the same files concurrently.

**Agent 00 — Chief Orchestrator**

Owns waterfall sequencing, task assignments, dependency tracking, integration gates and final acceptance.

AGENT 01

**Product & Source Analyst**

981-item catalogue, HTML and requirements

AGENT 02

**Architecture Lead**

Monorepo and module boundaries

AGENT 03

**Design System**

CSS, tokens and reusable components

AGENT 04

**Web Frontend**

Next.js pages and workflows

AGENT 05

**Mobile Frontend**

React Native screens and device features

AGENT 06

**Database Architect**

PostgreSQL, ERD and migrations

AGENT 07

**Backend Core**

FastAPI, GraphQL and services

AGENT 08

**RBAC & Security**

Authentication, roles and permissions

AGENT 09

**Inventory & FEFO**

Batches, reservations and allocation

AGENT 10

**Orders & GST**

Order state, invoicing and returns

AGENT 11

**Logistics**

Challans, assignments and POD

AGENT 12

**QA Automation**

Unit, integration and E2E tests

AGENT 13

**DevOps**

Docker, local deployment and backups

AGENT 14

**Performance**

Concurrency, query and load testing

AGENT 15

**Manual QA**

Screen-by-screen verification

### **Agent collaboration rules**

1. Orchestrator owns the master task registry.
2. Each agent has a defined scope, file ownership and acceptance criteria.
3. Agents communicate through written artifacts: architecture decisions, contracts, migration plans, test reports and pull requests.
4. No agent may silently modify another agent's domain.
5. Database schema and API contracts must be approved before dependent frontend implementation.
6. Every agent must report files changed, commands run, tests passed and known defects.
7. The integration agent must reject incompatible API or type changes.
8. A failed phase blocks dependent phases.

## **6. Waterfall delivery phases**

1. **Phase 0 — Source discovery and requirements**

   Unzip, catalogue all HTML, CSS, UI kit, backend and database artifacts. Reconcile the 981 catalogue entries with the screen inventory.

   Gate 0: Source approval
2. **Phase 1 — Architecture and design freeze**

   Approve monorepo architecture, screen registry, roles, district model, workflows and CSS design system.

   Gate 1: Architecture approval
3. **Phase 2 — Database and API**

   Implement ERD, SQLAlchemy models, Alembic migrations, GraphQL contracts and authorization policies.

   Gate 2: Schema and API approval
4. **Phase 3 — Backend implementation**

   Implement auth, RBAC, product master, batches, FEFO, orders, GST, invoices, returns, payments and delivery.

   Gate 3: Backend tests pass
5. **Phase 4 — Web application**

   Build every approved public and authenticated Next.js screen with real API integration and custom CSS.

   Gate 4: Web QA pass
6. **Phase 5 — Mobile application**

   Implement React Native authentication, shopkeeper workflows and rider workflows.

   Gate 5: Mobile QA pass
7. **Phase 6 — Integration and test population**

   Run all workflows across web, mobile and backend with 1,000 synthetic personas.

   Gate 6: Integration pass
8. **Phase 7 — Manual verification and local deployment**

   Manually inspect each screen and each critical action. Verify database, logs, migrations, backup and recovery.

   Gate 7: V1 acceptance

Do not use parallel implementation to bypass the waterfall. Parallel agents may perform independent research or implementation inside an approved phase, but the next dependent phase starts only after the preceding gate passes.

## **7. Antigravity master prompt**

Use this as the first instruction in your Antigravity workspace. It sets the project-wide rules and coordinates the swarm.

# PHARMACY FANTASY — MASTER ANTIGRAVITY SWARM ORCHESTRATION

You are the Chief Software Architect and implementation orchestrator for Pharmacy Fantasy V1.

Create a production-oriented monorepo named `pharmacy-fantasy`.

BUSINESS PURPOSE:\
Build a B2B pharmaceutical wholesale distribution and supply-chain operating system for West Bengal, India.

REQUIRED APPLICATIONS:

1. Next.js App Router web application.
2. Python FastAPI backend with Strawberry GraphQL.
3. React Native mobile application using Expo.
4. PostgreSQL relational database.
5. Redis for caching, background jobs and event coordination.

STYLING:\
The Next.js application must use custom semantic CSS only. No Tailwind CSS. Use reusable CSS files, CSS custom properties, responsive layouts and accessible component states.

BUSINESS ROLES:

- SUPER_ADMIN
- ADMIN (Operations Admin)
- WAREHOUSE
- DELIVERY
- SHOPKEEPER

Additional access categories:

- Public
- Guest
- Shared Account
- Support & System

Do not create unrestricted backend roles for every audience category. Define explicit access policies.

DISTRICT REQUIREMENT:\
Every active district has one designated responsible Operations Admin. Super Admin has global oversight. Operations Admin is restricted to assigned district scope. Retain assignment history and define safe vacancy and reassignment behavior.

CORE BUSINESS MODULES:

- Authentication and RBAC.
- Chemist registration and document verification.
- District and warehouse management.
- User and staff management.
- Product SKU master.
- Medicine catalog.
- Supplier and purchase entry.
- Stock batches and expiry management.
- FEFO allocation.
- Wholesale cart and orders.
- Credit limit checks.
- Picking and packing.
- GST invoicing.
- Delivery challans.
- Challan returns.
- Invoice returns and credit notes.
- Advance payments and ledgers.
- Delivery assignment.
- Rider mobile workflow.
- Digital signature and photo proof of delivery.
- Reports and analytics.
- Audit logs and notifications.

SWARM:\
Create and coordinate specialist agents for:

- Source and requirements analysis.
- Architecture.
- Database.
- Backend.
- RBAC and security.
- Inventory and FEFO.
- Orders and GST.
- Logistics.
- Web frontend.
- Mobile frontend.
- Design system.
- Automated QA.
- Manual QA.
- DevOps.
- Performance.

WATERFALL:\
Follow these strict sequential phases:\
0\. Source discovery.

1. Requirements and architecture approval.
2. Database and API contract approval.
3. Backend implementation.
4. Web implementation.
5. Mobile implementation.
6. Integration and automated testing.
7. Manual QA and local deployment.

Do not start a dependent phase before the previous phase passes its acceptance gate.

SOURCE REQUIREMENTS:\
Inspect all supplied project documents and archives. Preserve existing useful designs and code. Extract and inventory every HTML, CSS, JavaScript, database, backend and screen-design artifact.

The source catalogue contains a file named:\
`project_catalog_complete_item_index_all_981_items/code.html`

Locate and analyze all 981 catalogue items. Create stable identifiers and map each item to:

- Screen or component.
- Role.
- Module.
- Design reference.
- CSS reference.
- API operation.
- Database entities and fields.
- Workflow.
- Test requirement.
- Implementation status.

Do not assume the catalogue item count equals the number of screens.

SOURCE-OF-TRUTH RULE:\
Existing documentation is a specification, not proof of implementation. Inspect actual source code, database schema, API resolvers and tests before declaring a feature implemented.

CONFLICT RESOLUTION:\
If source documents conflict:

1. Record both requirements.
2. Identify their source.
3. Determine whether either is outdated.
4. Apply the latest explicitly approved business rule.
5. Record the decision in `docs/architecture/decisions/`.
6. Do not silently discard functionality.

DATA RULES:\
No fabricated production records or hardcoded business statistics.\
Use synthetic fixtures only in isolated test environments.\
Use empty states when real data does not exist.\
Use error states when an API fails.

QUALITY:

- Strict TypeScript.
- Python typing.
- Alembic migrations.
- Backend-enforced RBAC.
- Transactional stock allocation.
- Idempotent financial and order mutations.
- Audit history.
- Accessible UI.
- Responsive UI.
- Secure secrets management.
- Automated tests.
- Manual screen-by-screen acceptance.

1,000 USER TEST:\
Create exactly 1,000 synthetic test personas across all access categories and operational roles, with valid role and district relationships. Never create 1,000 real production users.

DELIVERABLES:

- Complete monorepo.
- Architecture documentation.
- Database ERD and migrations.
- API schema.
- Web application.
- React Native application.
- Backend services.
- Test suite.
- Test data generator.
- Docker Compose local environment.
- Local install and deployment scripts.
- Health checks.
- Backup and restore scripts.
- QA reports.
- Manual acceptance checklist.

For each task, report:\
Task ID, agent, phase, dependencies, files changed, tests run, result, blockers and evidence.

Do not claim a task is complete without executing its verification.

Begin with Phase 0 only. Do not generate the full application before completing source discovery and requirements reconciliation.

## **8. Specialist prompts for Antigravity**

Each prompt should be assigned to the corresponding specialist agent. These prompts make the work auditable.

# AGENT 01 — SOURCE CATALOGUE AND HTML AUDIT

Inspect all provided project source archives and documentation.

Extract the ZIP files while preserving their directory structure.

Locate and deeply inspect:\
`project_catalog_complete_item_index_all_981_items/code.html`

Inventory all 981 catalogue entries. Extract all embedded or linked:

- HTML pages.
- CSS stylesheets.
- JavaScript.
- Images and icons.
- Design system definitions.
- Component specifications.
- Backend documentation.
- Database diagrams and schema.
- API specifications.
- Workflow descriptions.

Do not treat 981 entries as 981 independent routes.

Create:

- docs/source-catalog/archive-inventory.md
- docs/source-catalog/html-inventory.csv
- docs/source-catalog/css-inventory.csv
- docs/source-catalog/component-inventory.csv
- docs/source-catalog/catalog-981-index.csv
- docs/source-catalog/screen-mapping.csv
- docs/source-catalog/source-conflicts.md

For each catalogue item, record a stable item ID, title, category, file location, design relevance, target screen/component and implementation status.

Identify broken references, duplicate files, missing assets, malformed HTML and inconsistent design patterns.

Produce a traceable report and request orchestrator approval before Phase 1.

# AGENT 02 — ARCHITECTURE AND MONOREPO

Create the `pharmacy-fantasy` monorepo.

Use:

- pnpm workspace for JavaScript and TypeScript projects.
- Next.js for web.
- Expo React Native for mobile.
- Python project configuration using pyproject.toml.
- Docker Compose for local infrastructure.

Create root scripts for:

- install
- dev:web
- dev:mobile
- dev:api
- test
- lint
- typecheck
- build
- migrate
- seed:test
- health

Create architecture boundaries and shared packages.

Define environment variable contracts and secure defaults.

Create:

- README.md
- docs/architecture/system-architecture.md
- docs/architecture/module-boundaries.md
- docs/architecture/decisions/
- docs/architecture/development-workflow\.md

Do not implement business logic until the architecture and source catalogue are approved.

# AGENT 03 — DATABASE ARCHITECT

Inspect the approved business requirements and actual existing schema.

Design PostgreSQL relational models for:

- Users.
- Roles and permissions.
- Account memberships.
- Districts.
- District admin assignments.
- Warehouses.
- Warehouse memberships.
- Shopkeeper profiles.
- Drug licences and GSTIN documents.
- Delivery rider profiles.
- Products.
- Manufacturers.
- Categories.
- Suppliers.
- Purchase invoices and items.
- Stock batches.
- Stock movements.
- Stock reservations.
- Orders and order items.
- Batch allocations.
- Delivery challans and items.
- Challan returns.
- Tax invoices and invoice items.
- Invoice returns and credit notes.
- Payments.
- Advance payments.
- Ledger entries.
- Delivery assignments.
- Delivery proof.
- Notifications.
- Audit events.

Use UUID primary keys, appropriate foreign keys, indexes, unique constraints, Decimal for money, timestamps and explicit status enums.

Implement district assignment constraints so an active district has one designated responsible Operations Admin. Define transactional reassignment and historical records.

Ensure stock allocation is concurrency-safe and prevents negative available stock.

Create Alembic migrations, ERD and data dictionary.

Never store money in floating-point columns.

Do not invent models that duplicate existing tables without a migration plan.

Submit the schema for Gate 2 approval before implementing dependent services.

# AGENT 04 — BACKEND CORE

Implement the Python FastAPI backend.

Use:

- FastAPI.
- Strawberry GraphQL.
- SQLAlchemy 2.0 Async.
- PostgreSQL.
- Alembic.
- Pydantic settings.
- Redis integration.

Implement:

- Application configuration.
- Database lifecycle.
- Session management.
- Error handling.
- Structured logging.
- Health endpoints.
- Authentication middleware.
- Request context.
- GraphQL schema.
- Repository layer.
- Service layer.
- Permission policies.

Keep resolvers thin.

All business rules must be implemented in service functions and tested independently.

Implement domain-specific exceptions and consistent API error responses.

Add request IDs and safe logging. Never log passwords, JWT secrets or sensitive document contents.

Verify migrations against an empty database and an existing supported database state.

Do not declare an API operation implemented until its resolver, service, repository and tests exist.

# AGENT 05 — AUTHENTICATION AND RBAC SECURITY

Implement secure authentication and role-based authorization.

Support:

- Email or phone login.
- Secure password hashing.
- JWT access tokens.
- Refresh-token rotation and revocation.
- Logout.
- Session expiry.
- Password recovery.
- Account activation and suspension.
- Chemist document verification.
- Credit approval as a separate business process.
- Shared Account membership.

Rules:

- Super Admin can govern all roles.
- Operations Admin cannot create or assign Super Admin.
- Warehouse Operator cannot create users.
- Delivery Rider cannot create users.
- Shopkeeper cannot create users.
- Operations Admin is restricted to assigned district.
- Warehouse Operator is restricted to assigned warehouses.
- Delivery Rider sees assigned deliveries only.
- Shopkeeper sees only their own account, orders and financial records.
- Public and Guest have no access to protected wholesale trade information.

Enforce permissions on the backend, not only in frontend navigation.

Write negative authorization tests for every sensitive operation.

Add tests for cross-district, cross-warehouse, cross-shopkeeper and cross-rider access attempts.

Do not use demo quick-login accounts in production.

# AGENT 06 — INVENTORY AND FEFO ENGINE

Implement inventory, batch and stock movement services.

Support:

- Purchase receipt.
- Batch creation.
- Free quantity.
- Expiry tracking.
- Warehouse stock.
- Stock reservation.
- FEFO allocation.
- Picking.
- Dispatch.
- Return.
- Quarantine.
- Stock adjustment.
- Stock reconciliation.

FEFO must select eligible non-expired batches in ascending expiry order.

Use database transactions and appropriate row locking or equivalent concurrency controls.

Prevent double allocation and negative inventory.

Separate:

- Physical quantity.
- Reserved quantity.
- Available quantity.
- Dispatched quantity.
- Quarantined quantity.

Every stock movement must have a reason, source, destination where applicable, responsible user and timestamp.

Test:

- Single-batch allocation.
- Multi-batch allocation.
- Partial availability.
- Insufficient stock.
- Expired stock rejection.
- Concurrent order confirmation.
- Cancellation and reservation release.
- Return and quarantine handling.

# AGENT 07 — ORDERS, GST AND FINANCE

Implement order, credit, invoice and financial services.

Order workflow:\
DRAFT → PLACED → CONFIRMED → PICKING → PACKED → DISPATCHED → DELIVERED.

Support valid cancellation and exception transitions.

Credit validation:\
Outstanding balance + proposed order amount must not exceed approved credit limit.

Use Decimal for all financial calculations.

Implement:

- Trade discount 1.
- Trade discount 2.
- Free quantity.
- Taxable value.
- SGST.
- CGST.
- Invoice rounding.
- Invoice generation.
- Credit notes.
- Advance payments.
- Payment recording.
- Ledger entries.

Do not hardcode one GST rate for every medicine. Store the applicable product tax classification and effective rate, and validate current statutory treatment before production use.

Preserve immutable transaction history. Use idempotency keys for financial operations and order submission.

Test rounding, discounts, partial returns, tax reversals, payment allocation, duplicate submissions and concurrent credit-limit checks.

Obtain domain review before treating generated GST documents as legally production-ready.

# AGENT 08 — LOGISTICS AND DELIVERY

Implement:

- Delivery challans.
- Challan line items.
- Challan returns.
- Delivery assignment.
- Rider trip.
- Pickup confirmation.
- In-transit status.
- Delivery completion.
- Failed delivery.
- Signature capture.
- Photo proof.
- Proof-of-delivery storage.
- Collection recording.

Delivery lifecycle:\
ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED or FAILED.

A delivery must not transition to DELIVERED without required proof.

Use secure file uploads with size and type validation. Store file metadata and object references in the database, not large base64 blobs.

Enforce rider assignment scope.

Write tests for duplicate status transitions, invalid proofs, failed deliveries, upload failures and unauthorized assignments.

# AGENT 09 — WEB APPLICATION AND CSS DESIGN SYSTEM

Build all approved Pharmacy Fantasy web screens in Next.js.

Requirements:

- App Router.
- Strict TypeScript.
- Apollo Client.
- Role-aware navigation.
- Reusable component architecture.
- Accessible forms and tables.
- Responsive desktop, tablet and mobile layouts.
- Light and dark themes.
- Global drawers, modals and notification system.

TAILWIND IS PROHIBITED.

Use semantic custom class names and reusable CSS files.

Build:

- CSS tokens.
- Typography.
- Reset.
- Sidebar.
- Header.
- Application shell.
- Forms.
- Tables.
- Cards.
- Badges.
- Drawers.
- Modals.
- Notifications.
- Empty states.
- Loading skeletons.
- Error states.

Inspect every approved source HTML design and map it to the final route or reusable component.

Use real GraphQL operations. Do not create hardcoded business metrics or fake fallback records.

Maintain a route registry and per-screen QA checklist.

Do not bypass backend permissions through frontend-only role checks.

# AGENT 10 — REACT NATIVE MOBILE APPLICATION

Build the Pharmacy Fantasy mobile application with Expo and React Native.

Use the shared backend API and authentication system.

Build:

- Authentication.
- Role-aware mobile navigation.
- Shopkeeper dashboard.
- Medicine catalog.
- Search and filters.
- Cart.
- Order submission.
- Order tracking.
- Invoice and ledger views.
- Delivery Rider dashboard.
- Assigned delivery list.
- Delivery details.
- Pickup.
- In-transit.
- Customer contact.
- Signature capture.
- Camera-based proof.
- Upload status.
- Collection records.
- Notifications.

Support device permissions and clear permission-denied states.

Use secure device token storage and avoid storing sensitive business data unnecessarily.

Implement network failure, retry and upload-pending behavior.

Do not import Next.js components or CSS into React Native.

Test on Android emulators and at least one physical Android device before final acceptance.

# AGENT 11 — 1,000 PERSONA TEST FACTORY

Create exactly 1,000 synthetic test personas in an isolated test environment.

Use the approved distribution:

- 100 Public visitors.
- 100 Guests.
- 50 Shared Account members.
- 20 Support users.
- 2 Super Admin test identities.
- 20 Operations Admins.
- 108 Warehouse Operators.
- 500 Shopkeepers.
- 100 Delivery Riders.

Ensure that the operational identities have valid district, warehouse, membership and assignment relationships.

Generate:

- Unique emails and phone numbers using reserved test domains and safe synthetic numbering.
- Synthetic pharmacies.
- Synthetic products.
- Synthetic batches.
- Synthetic orders.
- Synthetic delivery assignments.
- Synthetic financial records.

Use a deterministic seed so the test environment can be recreated.

Provide:

- `seed_1000_personas.py`
- `verify_1000_personas.py`
- `cleanup_test_personas.py`
- `persona_manifest.csv`
- `persona_relationship_report.md`

Add negative RBAC scenarios and cross-scope authorization tests.

Never use real patient data or production credentials.

Do not load these personas into production.

# AGENT 12 — QA AND END-TO-END AUTOMATION

Build a comprehensive testing strategy.

BACKEND:

- Pytest unit tests.
- Service integration tests.
- GraphQL tests.
- Database migration tests.
- RBAC negative tests.
- Concurrency tests.
- Financial calculation tests.

WEB:

- TypeScript checks.
- Component tests.
- Route tests.
- Playwright end-to-end tests.
- Accessibility checks.
- Responsive layout checks.

MOBILE:

- React Native Testing Library.
- Navigation tests.
- Authentication tests.
- Offline and retry tests.
- POD upload tests.
- Device permission tests.

CROSS-APPLICATION:\
Test complete journeys:

1. Chemist registration.
2. Document verification.
3. Credit approval.
4. Medicine browsing.
5. Order placement.
6. Credit validation.
7. FEFO allocation.
8. Warehouse picking.
9. Packing and challan.
10. Rider assignment.
11. Pickup.
12. Delivery and signature.
13. Invoice and ledger review.
14. Return and credit note.

Produce machine-readable JUnit results and a human-readable QA report.

Never report success from an unexecuted test.

Block final acceptance on critical failures.

# AGENT 13 — DEVOPS AND LOCAL DEPLOYMENT

Create the complete local development and deployment environment.

Use Docker Compose for:

- PostgreSQL.
- Redis.
- FastAPI.
- Next.js.
- Optional background worker.

Create:

- `.env.example`
- `compose.yaml`
- Dockerfiles.
- Development scripts.
- Migration scripts.
- Seed scripts.
- Health checks.
- Database backup.
- Database restore.
- Log collection.
- Service restart.
- Shutdown.

The developer must be able to start the system with documented commands.

Do not commit real secrets.

Ensure database persistence through Docker volumes.

Provide:

- `scripts/local/preflight`
- `scripts/local/install`
- `scripts/local/start`
- `scripts/local/stop`
- `scripts/local/restart`
- `scripts/local/status`
- `scripts/local/health-check`
- `scripts/local/backup`
- `scripts/local/restore`

Verify clean installation from an empty database.

# AGENT 14 — PERFORMANCE AND SECURITY TESTING

Test the platform with 1,000 synthetic personas.

Measure:

- Login throughput.
- GraphQL response times.
- Product catalog pagination.
- Search performance.
- Order submission.
- Credit validation.
- FEFO allocation.
- Database connection utilization.
- Redis behavior.
- Delivery list loading.
- Concurrent writes.

Test security:

- Broken access control.
- Cross-district leakage.
- Cross-warehouse leakage.
- Cross-account leakage.
- Injection.
- Unsafe file upload.
- Rate limiting.
- Session revocation.
- Refresh-token reuse.
- Sensitive log leakage.

Use realistic workload profiles. Distinguish 1,000 seeded identities from 1,000 simultaneous active requests.

Create a baseline report and identify bottlenecks.

Do not change business behavior to improve benchmark scores.

# AGENT 15 — MANUAL QA AND FINAL ACCEPTANCE

Manually inspect every approved screen in the screen registry.

For each screen:

1. Open the application.
2. Authenticate using an appropriate synthetic test identity.
3. Verify role-specific navigation.
4. Inspect every visible component.
5. Test every button.
6. Test every input.
7. Test every filter.
8. Test every tab.
9. Test every drawer and modal.
10. Verify the correct API response.
11. Verify the database result.
12. Verify audit history.
13. Check responsive behavior.
14. Check accessibility.
15. Record evidence and defects.

Test all critical cross-role workflows.

Record:

- Screen ID.
- Test persona.
- Environment.
- Steps.
- Expected result.
- Actual result.
- Screenshot or recording reference.
- Backend evidence.
- Database evidence.
- PASS/FAIL.

Do not use automated screenshot success as a substitute for manual functional verification.

Block V1 acceptance if a critical workflow fails or an unauthorized user can access protected data.

## **9. Individual waterfall execution prompts**

Do not ask Antigravity to run all phases at once. After the master prompt, use these commands to control the implementation.

# EXECUTION COMMAND — PHASE 0: SOURCE DISCOVERY

Start Pharmacy Fantasy Phase 0.

Activate:

- Chief Orchestrator.
- Source Catalogue Analyst.
- Architecture Analyst.
- Design System Analyst.
- Database Analyst.

Tasks:

1. Inspect every uploaded source archive.
2. Extract all accessible files.
3. Inspect every HTML file.
4. Analyze the 981-item catalogue.
5. Inspect all CSS and design-system files.
6. Inspect backend and database specifications.
7. Inspect existing screen designs.
8. Identify conflicting and outdated requirements.
9. Create complete source inventories.
10. Map source artifacts to required V1 functionality.

Do not build application functionality.

Create a source-to-requirements traceability matrix.

Run file-integrity checks and report inaccessible or missing sources.

Submit the Phase 0 report for approval.

STOP after Phase 0. Do not begin Phase 1 automatically.

# EXECUTION COMMAND — PHASE 1: ARCHITECTURE APPROVAL

Start Phase 1 only after Phase 0 approval.

Activate Architecture, Database, Backend, Web, Mobile, Design System and Security agents.

Produce:

- Approved monorepo architecture.
- Application module map.
- Role and permission matrix.
- District ownership model.
- Screen registry.
- CSS Design Kit.
- API architecture.
- Database ERD proposal.
- Cross-platform integration contracts.
- Waterfall dependency plan.

Resolve all source conflicts.

Freeze the approved V1 scope.

Do not begin full implementation until architecture approval is recorded.

# EXECUTION COMMAND — PHASE 2: DATABASE AND API CONTRACT

Implement the approved database and API design.

Activate Database, Backend Architecture and Security agents.

Tasks:

1. Create SQLAlchemy models.
2. Create PostgreSQL constraints and indexes.
3. Create Alembic migrations.
4. Create Strawberry GraphQL types.
5. Define all V1 queries and mutations.
6. Define API authorization rules.
7. Define input validation.
8. Define error handling.
9. Generate GraphQL schema documentation.
10. Verify migrations against a clean database.

Write contract tests before frontend integration.

Do not start dependent frontend business workflows until the contract passes.

Submit Gate 2 evidence.

# EXECUTION COMMAND — PHASE 3: BACKEND IMPLEMENTATION

Start backend implementation using the approved contracts.

Activate:

- Backend Core.
- RBAC Security.
- Inventory and FEFO.
- Orders and GST.
- Logistics.
- Backend QA.

Implement the complete V1 backend.

For every feature:

- Repository.
- Service.
- Resolver or REST endpoint.
- Permission policy.
- Input validation.
- Transaction handling.
- Audit event.
- Unit tests.
- Integration tests.

Run migrations and verify all critical business workflows.

Do not use mock API responses as substitutes for unfinished services.

Submit the backend implementation report and Gate 3 test evidence.

# EXECUTION COMMAND — PHASE 4: NEXT.JS WEB IMPLEMENTATION

Start the Next.js web application using the approved screen registry and Design Kit.

Activate:

- Web Frontend.
- Design System.
- API Integration.
- Web QA.

Implement every approved web screen.

For every screen:

- Use the shared application shell.
- Use the approved CSS components.
- Use custom CSS only.
- Remove all Tailwind usage.
- Connect real GraphQL operations.
- Implement role-based visibility.
- Implement backend permission-aware interactions.
- Implement loading, empty, success and error states.
- Implement responsive layouts.
- Implement accessibility.
- Complete its screen-specific checklist.

Test every route and critical action.

Do not claim completion based on screenshots alone.

Submit Gate 4 evidence.

# EXECUTION COMMAND — PHASE 5: REACT NATIVE MOBILE IMPLEMENTATION

Implement the approved Expo mobile application.

Activate:

- Mobile Frontend.
- Backend Integration.
- Mobile QA.

Implement Shopkeeper and Delivery Rider workflows first.

Connect the shared API.

Verify:

- Login and logout.
- Token refresh.
- Medicine catalog.
- Cart and ordering.
- Order tracking.
- Rider assignments.
- Pickup.
- In-transit status.
- Signature capture.
- Camera capture.
- Secure upload.
- Collection records.
- Notifications.
- Network failure recovery.

Run emulator tests and physical-device tests.

Submit Gate 5 evidence.

# EXECUTION COMMAND — PHASE 6: 1,000 PERSONA AND END-TO-END TESTING

Start integration testing after web, mobile and backend acceptance.

Create exactly 1,000 synthetic test personas in an isolated environment.

Verify the persona count and relationship integrity.

Run:

1. Role-specific authentication.
2. District access.
3. Warehouse access.
4. Chemist verification.
5. Credit approval.
6. Medicine browsing.
7. Order placement.
8. Credit validation.
9. FEFO allocation.
10. Picking and packing.
11. Delivery assignment.
12. Rider pickup.
13. Delivery proof.
14. Invoice generation.
15. Payment and ledger.
16. Returns and credit notes.
17. Audit logging.
18. Unauthorized access attempts.

Run concurrency and performance tests separately from functional tests.

Produce a detailed test report.

Do not proceed if any critical authorization, inventory, financial or delivery test fails.

# EXECUTION COMMAND — PHASE 7: LOCAL DEPLOYMENT AND MANUAL ACCEPTANCE

Deploy the complete Pharmacy Fantasy monorepo locally.

Start:

- PostgreSQL.
- Redis.
- FastAPI.
- Next.js.
- Required workers.

Apply Alembic migrations.

Verify service health.

Run the 1,000-persona test setup in the test environment.

Then manually inspect every screen using the screen registry.

For each screen, check:

- Correct role.
- Correct navigation.
- Correct CSS.
- Correct API.
- Correct data.
- Correct permissions.
- Correct actions.
- Correct responsive behavior.
- Correct error handling.

Perform real end-to-end transactions using synthetic records.

Verify that database state matches every successful UI action.

Run backup and restore verification.

Create the final V1 acceptance report.

Do not declare V1 complete until all critical tests pass and every screen has an explicit QA result.

## **10. Local deployment commands**

Ask the DevOps agent to support the following developer workflow.

```bash

# Install workspace dependencies
pnpm install

# Start PostgreSQL and Redis
docker compose up -d postgres redis

# Configure environment
cp .env.example .env

# Run database migrations
pnpm db:migrate

# Start backend
pnpm dev:api

# Start Next.js web
pnpm dev:web

# Start React Native / Expo
pnpm dev:mobile

# Run automated tests
pnpm test

# Type-check and lint
pnpm typecheck
pnpm lint

# Build web application
pnpm build

# Run full health checks
pnpm health

```

These commands are the required workspace interface; Antigravity must implement and verify the scripts rather than assume they exist.

## **11. Manual QA tracker**

Use this as the final acceptance registry.

**V1 acceptance checklist**

# **0/36**

**Infrastructure**

PostgreSQL starts and persists data

Redis starts and responds

Backend health endpoint works

Next.js web starts

Expo mobile starts

Database migrations succeed

**Security**

Login and logout work

Refresh-token rotation works

Super Admin permissions work

Operations Admin cannot create Super Admin

District isolation works

Warehouse isolation works

Shopkeeper data isolation works

Rider assignment isolation works

**Business workflows**

Chemist registration and verification

Credit approval

Medicine search and catalog

Wholesale cart and order placement

Credit limit enforcement

FEFO batch allocation

Picking and packing

GST invoice generation

Delivery challan generation

Rider pickup and delivery

Signature and POD upload

Payment and advance receipt

Returns and credit notes

Ledger reconciliation

**Quality**

All web screens individually reviewed

All mobile screens individually reviewed

Tailwind-free CSS verified in source

Responsive layout verified

Accessibility checks passed

API failures handled correctly

Backup and restore verified

1,000 test personas validated

Reset checklistUse this as a manual record. Antigravity must also save the actual test evidence in the repository.

## **12. V1 acceptance criteria**

The V1 is accepted only when all of these conditions hold:

| Acceptance area | Required outcome                                      |
| --------------- | ----------------------------------------------------- |
| Source coverage | 981 catalogue entries mapped and reviewed             |
| Web             | All approved routes implemented                       |
| Mobile          | Shopkeeper and Delivery Rider workflows operational   |
| Backend         | Core business services implemented                    |
| Database        | Migrations and relationships verified                 |
| Security        | RBAC and district/warehouse isolation tested          |
| Inventory       | FEFO and stock concurrency tests pass                 |
| Finance         | GST, returns and ledger reconciliation pass           |
| Test users      | Exactly 1,000 synthetic personas created and verified |
| E2E             | Critical cross-role workflows pass                    |
| CSS             | No Tailwind dependencies in web source                |
| Deployment      | Local installation and restart verified               |
| Manual QA       | Every screen inspected individually                   |
| Recovery        | Backup and restore tested                             |

**One important business safeguard:** the project is pharmaceutical distribution software, not a clinical decision-support system. V1 medicine information and research pages must use verified sources and appropriate editorial review. GST, drug-licence and controlled-medicine compliance must also receive qualified domain review before live commercial deployment.

## **What I need next to make the codebase source-accurate**

Please upload the original ZIP in smaller parts, keeping the original folder structure. The archive is currently too large for direct extraction through the available file interface.

The most important first part is the folder containing:

`project_catalog_complete_item_index_all_981_items/code.html`

Also include the original CSS/design-kit files and backend/database folders. Once accessible, the source-analysis phase can produce the actual 981-item mapping, exact screen inventory, final database schema and code-generation specification instead of relying on assumptions.