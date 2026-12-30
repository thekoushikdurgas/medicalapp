# Phase 2 gate report: database and API contract

Date: 2026-12-23. Gate: contract review and migration dry run.

## Decision

**PASS** for the automated gate: the migration dry run on a real PostgreSQL 16 passed and all 51/51 contract validator checks passed.
**Phase 3 does not start until you approve this gate.** The contract review part of the gate is yours: the checklist below lists what to look at, and section "Decisions to approve" lists the choices that need your answer.

Status vocabulary: the schema is `IMPLEMENTED_NOT_VERIFIED` as DDL and `VERIFIED_MIGRATION_DRY_RUN` for what the dry run proves (see limits); the API contract is `PROPOSED` (no resolvers exist; it is checked structurally, not by execution).

## Deliverables

| Deliverable | Location |
|---|---|
| Schema DSL and specs | scripts/phase2/ddl_dsl.py, spec_a.py, spec_b.py, spec_c.py, schema.py |
| Migrations (16 revisions) | backend/alembic/versions/0001 .. 0016 |
| Data dictionary, table and FK registers, source mapping | docs/architecture/data-dictionary.md/.csv, table-register-v1.csv, foreign-key-register.csv, source-table-mapping.csv |
| ERDs | docs/architecture/erd/*.md (14 modules plus overview) |
| Migration plan | docs/architecture/migration-plan.md |
| ADRs | docs/architecture/adr/phase2/ADR-0115, ADR-0116 |
| Assumptions, decisions, open questions | docs/architecture/phase2-assumptions-and-open-questions.md |
| GraphQL contract | packages/contracts/schema.graphql (copy in docs/architecture/api/) |
| Operation catalogue | docs/architecture/api/operation-catalogue-v1.csv/.md |
| Error model | docs/architecture/api/error-model.md, errors-v1.csv |
| Idempotency contract | docs/architecture/api/idempotency-contract.md |
| Event contract and JSON Schema | docs/architecture/api/event-contract.md, events-v1.csv, events.schema.json (copy in packages/contracts/) |
| REST edge | packages/contracts/openapi.yaml (copy in docs/architecture/api/) |
| Traceability | api/requirement-to-operation.csv, api/requirement-trace-phase2.csv, api/route-operation-map.csv, api/source-operation-map.csv |
| API-00 reconciliation | docs/architecture/api/api-reconciliation.md |
| Evidence | docs/architecture/phase2-evidence/ (alembic output, constraint tests, dry-run summary, validator output) |
| Generators and validator | scripts/phase2/p2_01 .. p2_08, run_all.ps1, pg_local.ps1 |

## What was built, in numbers (from the generated artefacts)

- **Schema:** 118 tables in 14 modules (organisation 9, identity 11, platform 6, onboarding 10, credit 4, catalogue 8, inventory 10, procurement 5, orders 13, finance 10, delivery 11, returns 6, comms 11, governance 4). Kinds: 92 mutable, 18 append-only, 8 link. 1358 columns, 293 foreign keys, 486 indexes, 338 CHECK constraints (329 declared in the DSL plus 9 generated type checks for currency and SHA-256 columns), 1 exclusion constraint, 118 table comments. All 110 source table names map to the canonical schema; 42 tables are new (derived from Phase 1 requirements, listed in `_new-tables-not-in-source.txt`).
- **API:** 164 operations (55 queries, 108 mutations, 1 subscription); origin: 54 kept from API-00, 61 named in Phase 1 requirements, 49 added in Phase 2 to close gaps. 101 generated record types, 98 enums, 2630 SDL lines.
- **Mutation idempotency classes:** NATURAL 58, PROTOCOL 1, REQUIRED 42, SAFE_REPEAT 1, VERSIONED 6.
- **Errors:** 53 codes. **Events:** 61 events, each with a JSON Schema validated by a positive and a negative sample.
- **REST edge:** 8 paths, validated with `openapi-spec-validator`.
- **Traceability:** 91/91 functional requirements have an operation; 87/91 have schema status `VERIFIED_MIGRATION_DRY_RUN` (the other 4 are read-model reports over existing tables: FR-PRC-06, FR-DLV-09, FR-FIN-09, FR-GOV-02). 411/419 manifest routes have at least one operation available to their role, 5 are recorded as having no API (bundled help content), and the remaining 3 are routes with role SYSTEM (no user operation expected).
- **Source screen operations:** 180 distinct names on source screens, all resolved: DEFERRED 2, MAPPED 103, REST 1, SAME 63, SPLIT 11.


## Commands run and real output

Environment: Windows 11, Python 3.13, PostgreSQL 16.9 (EDB Windows build, local throwaway cluster on port 55432, data in git-ignored `.tools/`). Reproduce everything with:

```
powershell -NoProfile -File scripts\phase2\pg_local.ps1 start
powershell -NoProfile -File scripts\phase2\run_all.ps1
```

`run_all.ps1` runs p2_01 (migrations), p2_03 (SDL and catalogue), p2_04 (contracts), p2_05 (dry run), p2_02 (dictionary), p2_07 (trace), p2_06 (docs) p2_99 (validator) and p2_08 (this report) and stops at the first failure.

### Migration dry run (`scripts/phase2/p2_05_dry_run.py`), summary from `phase2-evidence/dry-run-summary.json`

```
{
  "started_at": "2026-12-23T06:40:54.731096+00:00",
  "dsn_host": "localhost:55432 (local only)",
  "steps": {
    "upgrade_head": 0,
    "downgrade_base": 0,
    "upgrade_head_again": 0
  },
  "postgres_version": "PostgreSQL 16.9, compiled by Visual C++ build 1943, 64-bit",
  "tables_spec": 118,
  "tables_live": 118,
  "columns_compared": 1358,
  "column_mismatches": 0,
  "pk_mismatches": [],
  "fk_spec": 293,
  "fk_live": 293,
  "check_constraints_live": 338,
  "check_constraints_from_spec_columns_and_table_checks": 329,
  "immutable_tables": 18,
  "mutable_tables": 92,
  "indexes_live": 486,
  "comments_on_tables": 118,
  "seed_counts": {
    "roles": 5,
    "permissions": 98,
    "role_permissions": 272,
    "system_settings": 13,
    "tax_rates": 0
  },
  "seed_expected": {
    "roles": 5,
    "permissions": 98,
    "role_permissions": 272,
    "settings": 13,
    "tables": 118,
    "enums": 98
  },
  "tests_passed": 12,
  "tests_total": 12,
  "tables_after_downgrade": 0,
  "pf_functions_after_downgrade": 0,
  "tables_after_second_upgrade": 118,
  "alembic_head": "0016",
  "result": "PASS",
  "failure_count": 0,
  "finished_at": "2026-12-23T06:42:19.859971+00:00"
}
```

Behaviour tests (`phase2-evidence/02-constraint-tests.json`):

| Test | Result | Detail |
|---|---|---|
| `accepts_valid_row:all` | PASS | 118/118 tables |
| `fk_enforced:all` | PASS | 293/293 foreign keys reject a dangling reference |
| `enum_check:all` | PASS | 119/119 enum columns reject unknown values |
| `numeric_check:all` | PASS | 149/149 numeric CHECKs reject a violating value |
| `check_constraints_by_name` | PASS | 329/329 declared CHECKs present; missing [] |
| `checks_validated` | PASS | 0 not validated |
| `unique:all` | PASS | 74/74 non-partial unique constraints reject a duplicate |
| `immutable:all` | PASS | 18/18 append-only tables block UPDATE, DELETE and TRUNCATE |
| `touch_trigger:tax_rates` | PASS | version 1->2 |
| `exclusion_constraints_present` | PASS | 1 exclusion constraint(s) |
| `price_windows_cannot_overlap` | PASS | {"overlap": "23P01", "adjacent": "accepted"} |
| `seed_each_role_has_grants` | PASS | {"ADMIN": 79, "DELIVERY": 23, "SHOPKEEPER": 36, "SUPER_ADMIN": 76, "WAREHOUSE": 58} |

Alembic output is stored in `phase2-evidence/01-upgrade-head.txt`, `03-downgrade-base.txt` and `04-upgrade-head-again.txt` (exit codes 0, current revision `0016 (head)` after upgrade, and the revision chain).

### Contract validator (`scripts/phase2/p2_99_validate.py`), `phase2-evidence/05-validator-output.txt`

```
PASS  all Phase 2 artefacts exist  
PASS  16 alembic revisions with a linear chain  16
PASS  schema model validates (FK order, types, enums, pks)  
PASS  118 tables  118
PASS  data dictionary has one row per column  1358 vs 1358
PASS  table register has 118 rows  118
PASS  every table has a description and at least one requirement  
PASS  table requirement references resolve  
PASS  all 110 source table names are mapped  110
PASS  money columns are numeric(14,2) (no float types in schema)  
PASS  all timestamps are timestamptz  
PASS  no float/double/real column types in migrations  
PASS  ERD per module exists (Mermaid)  14 files for 14 modules
PASS  GraphQL SDL builds with graphql-core  
PASS  packages/contracts copy equals docs copy  
PASS  no Float anywhere in the contract  
PASS  no secret column is exposed as a GraphQL field  
PASS  catalogue rows equal api_ops rows  164 vs 164
PASS  every operation exists in the SDL  
PASS  every operation has at least one role or is public  
PASS  catalogue roles are valid role codes  
PASS  public operations are exactly the approved allow-list  extra=[] missing=[]
PASS  every mutation has an idempotency class  
PASS  REQUIRED mutations expose a mandatory idempotencyKey argument  
PASS  list operations expose filter, first and after  
PASS  money-like arguments use Decimal  []
PASS  non-public mutations audit or have a documented exemption  
PASS  every mutation declares tables written, all of which exist  
PASS  write-table lists name only real tables for all operations  
PASS  all 91 requirements have an operation  
PASS  requirements without tables are only the 4 read-model reports  FR-PRC-06,FR-DLV-09,FR-FIN-09,FR-GOV-02
PASS  schema status VERIFIED_MIGRATION_DRY_RUN for every requirement that owns tables  
PASS  every in-scope route has an operation or a recorded reason  
PASS  every source-screen operation name is mapped or deferred with a reason  180
PASS  mapped source operations point to catalogue operations  
PASS  error codes are unique and every operation error is declared  
PASS  event JSON Schema is valid draft 2020-12  61 events
PASS  event producers are operations or declared jobs  
PASS  every event is emitted by at least one producer  
PASS  OpenAPI declares only health, readiness, graphql, files, documents and exports  
PASS  dry run result PASS  failures=0
PASS  dry run used PostgreSQL 16  PostgreSQL 16.9, compiled by Visual C++ build 1943, 64-bit
PASS  live schema equals spec: 118 tables, 0 column mismatches, FKs equal  
PASS  dry run verified all 118 tables with a valid row  118
PASS  all dry-run behaviour tests pass  12/12
PASS  downgrade to base leaves nothing and second upgrade restores 118 tables  
PASS  seed counts as expected (5 roles, 98 permissions, 272 grants, 13 settings)  {'roles': 5, 'permissions': 98, 'role_permissions': 272, 'system_settings': 13, 'tax_rates': 0}
PASS  data dictionary marks tables VERIFIED_MIGRATION_DRY_RUN  
PASS  no secrets in Phase 2 artefacts (private keys, local DB password)  
PASS  .gitignore covers .tools/, .env.* and *.pem  
PASS  Phase 1 validator still passes (regression)  39/39 checks passed

Phase 2 validator: 51/51 checks passed
```

The validator also re-runs the Phase 1 validator as a regression check (39/39 passed in that run).


## Contract review checklist

Please check these. Each item has the evidence file to open.

| # | Review item | Where to look | Automated evidence |
|---|---|---|---|
| 1 | Table list, names and the 42 new tables are acceptable; the dropped or deferred source tables (`api_keys`, `feature_flags`, `refunds`, `supplier_quotations`) are the right call | `source-table-mapping.csv`, `data-dictionary.md` | All 110 source names mapped; 118 tables created and compared with the spec |
| 2 | Money, quantities, timestamps, currency and rounding conventions | ADR-0115 | No float columns; money numeric(14,2); all timestamps timestamptz; total-identity CHECKs on 9 tables |
| 3 | Append-only tables (18) are the ones that must never change | ADR-0115, data dictionary (kind `imm`) | All 18 reject UPDATE, DELETE and TRUNCATE |
| 4 | Operation list, names and semantics changes against API-00 | `operation-catalogue-v1.md`, `api-reconciliation.md` | 91/91 requirements covered; 180 source names resolved |
| 5 | Roles per operation (derived from the Phase 1 matrix plus overrides) | catalogue `roles` and `role_scope` columns; `_roles-vs-api00-diff.csv` | Public allow-list is exactly the 12 approved operations; 10 differences from API-00 each have a recorded reason |
| 6 | Idempotency class of every mutation and the key lifecycle | `idempotency-contract.md` | Every REQUIRED mutation has a mandatory `idempotencyKey` argument and writes `idempotency_keys` |
| 7 | Error codes and envelope | `error-model.md` | Every error code used by an operation is declared |
| 8 | Event list, payloads, notification audiences | `event-contract.md`, `events.schema.json` | Schemas valid; positive and negative sample per event; every event has an emitting operation or job |
| 9 | REST surface limited to health, files, documents and exports | `openapi.yaml` | Validated with openapi-spec-validator |
| 10 | Migration order, rollback policy, rules for later migrations | `migration-plan.md` | Upgrade, downgrade to base and second upgrade executed |
| 11 | Assumptions A1 to A8, new open questions OQ-17 and OQ-18, decisions DEC-023 to DEC-027 | `phase2-assumptions-and-open-questions.md` | Not applicable (your decision) |


## Defects found and fixed during Phase 2 (evidence that the checks bite)

- The first valid-row test run accepted 101 of 118 tables; the 17 rejections were real constraint interactions (format checks, document total identities, XOR checks) that the overrides now satisfy deliberately. The first run of the immutability test covered only 13 of 18 tables for the same reason.
- `updated_at` used `now()` and did not change within one transaction. The trigger now uses `clock_timestamp()`. Found by the touch-trigger test.
- The first draft of the idempotency contract stored the key row inside the business transaction, which would make `IDEMPOTENCY_IN_PROGRESS` unobservable, and promised actor-less keys for a public mutation although `idempotency_keys.actor_user_id` is NOT NULL. The contract now matches the table (committed `IN_PROGRESS` claim, `COMPLETED` mark inside the business transaction) and `registerChemist` is `NATURAL` instead.
- Seven REQUIRED-idempotency mutations did not list `idempotency_keys` among their writes and 19 mutations had no audit declaration. Fixed; the generator now fails if either rule is violated, and 17 operations carry a written audit exemption reason.
- A first pass of derived roles gave SHOPKEEPER the staff retailer list, DELIVERY the order list, and let WAREHOUSE approve stock adjustments. 55 operations carry an explicit role override and each remaining difference from API-00 is recorded.
- 18 routes had no operation for their role; these led to 9 new list operations (`branches`, `creditApplications`, `riderProfiles`, `deliveryTrips`, `challans`, `stockMovements`, `stockAudits`, `quarantineHolds`) and `acknowledgeHandover` plus the column `delivery_trips.rider_acknowledged_at`.


## Known limits (what this gate does not prove)

1. **The contract is not executed.** `schema.graphql` is checked by `graphql-core` (it builds, root fields exist, argument shapes). No resolver, policy layer or database access exists, so nothing here shows that an operation works. Phase 3 writes the executable contract tests.
2. **Roles and scopes are catalogue data, not enforcement.** The role lists are a derivation of the Phase 1 matrix with explicit overrides. The scope rule per role is recorded, but how a scope applies to each query (for example "shops the warehouse serves") is defined in Phase 3 in the policy layer.
3. **The dry run uses generic tests.** It proves the DDL runs, matches the DSL, accepts valid rows, and enforces foreign keys, enums, numeric CHECKs, plain unique constraints, immutability and the price-window exclusion. The 74 non-partial unique constraints were tested; partial unique indexes (for example UTR and supplier invoice number) exist but were not exercised. Table-level CHECKs are exercised only through the valid-row test and the numeric-violation test. Foreign keys were bypassed (replica role) when inserting valid rows so that each table could be tested alone.
4. **Business rules are not database rules.** FEFO, credit checks, GST computation, workflow transitions and scope filters are backend logic tested from Phase 3. Concurrency (lock order, outbox relay) is Phase 3 and Phase 6; index performance is Phase 6.
5. **The PostgreSQL used is the Windows build 16.9**, not the Docker image in `docker-compose.yml`. Re-running `p2_05_dry_run.py` against that image is a Phase 3 CI task.
6. **Dictionary status wording.** `VERIFIED_MIGRATION_DRY_RUN` means only what limit 3 describes. No requirement is `VERIFIED` end to end yet.
7. **GraphQL N+1 and cost.** Generated record types expose forward relations and children; query depth and cost limits (`QUERY_TOO_COMPLEX`) and dataloaders are Phase 3 work and not yet specified numerically.
8. **Open owner questions still shape the schema:** OQ-02 (retention, nothing deleted), OQ-03 (OTP channel), OQ-05, OQ-07, OQ-08, OQ-13 and the new OQ-17 (rider earnings rules) and OQ-18 (help content). The schema uses the stated defaults; changes are new migrations.
9. **Repository hygiene items need you** (not changed by me): `backend/alembic.ini` and `docker-compose.yml` contain development password literals; `frontend/.env.online` is tracked by git (contents not read); `contact360app.pem` is untracked and now ignored. Rotate anything that was ever shared.
10. The pre-existing git deletions and modifications in the working tree (931 entries) were not touched.


## Decisions to approve

1. Approve the 118-table schema and the 16 migrations as the baseline (DEC-023), including the 4 dropped or deferred source tables.
2. Approve the 164-operation contract and the API-00 semantic changes (DEC-024, `api-reconciliation.md`).
3. Approve the role derivation rule and the 10 recorded differences from API-00 (DEC-025).
4. Approve deferring catalogue CSV import and live rider GPS streaming (DEC-026), and the two-party handover (DEC-027).
5. Approve ADR-0115 and ADR-0116 and assumptions A1 to A8.
6. Answer or accept the defaults for OQ-17 (rider earnings) and OQ-18 (help content source).

## Next phase

Phase 3 (design system, foundation, auth, shared platform) starts only after your approval. Its first tasks, if approved: ORM models generated from the same DSL with a drift check, the policy layer and the first executable contract tests (authentication, permissions, idempotency), CI running `run_all.ps1` against the `postgres:16` image, and the design-system tokens.
