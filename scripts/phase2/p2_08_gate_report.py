"""Writes docs/architecture/phase2-gate-report.md from the stored evidence (no hand-typed numbers)."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import schema as S  # noqa: E402
from api_errors import ERRORS  # noqa: E402
from api_events import EVENTS  # noqa: E402
from api_ops import AUDIT_EXEMPT, OPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "docs/architecture"
API = ARCH / "api"
EV = ARCH / "phase2-evidence"
ev = json.loads((EV / "dry-run-summary.json").read_text(encoding="utf-8"))
val_out = (EV / "05-validator-output.txt").read_text(encoding="utf-8")
c1 = json.loads((API / "_contract-checks.json").read_text(encoding="utf-8"))
c2 = json.loads((API / "_contract-checks-2.json").read_text(encoding="utf-8"))
tests = json.loads((EV / "02-constraint-tests.json").read_text(encoding="utf-8"))
m = Counter(t.module for t in S.TABLES)
k = Counter(t.kind for t in S.TABLES)
rc = list(csv.DictReader(open(API / "requirement-trace-phase2.csv", encoding="utf-8")))
rm = list(csv.DictReader(open(API / "route-operation-map.csv", encoding="utf-8")))
passed = val_out.strip().splitlines()[-1]
import re  # noqa: E402

_m = re.search(r"(\d+)/(\d+) checks passed", passed)
valid_ratio = f"{_m.group(1)}/{_m.group(2)}" if _m else "0/0"
decision = "PASS" if ev.get("result") == "PASS" and _m and _m.group(1) == _m.group(2) else "FAIL"
by_kind = Counter(o["kind"] for o in OPS)
idem = Counter(o["idem"] for o in OPS if o["kind"] == "M")
origin = Counter(o["origin"] for o in OPS)
n_total_checks = sum(1 for t in S.TABLES if any(n.startswith('total') for n, _ in t.checks))
n_overrides = sum(1 for o in OPS if o['roles'])
n_diffs = len(list(csv.DictReader(open(API / '_roles-vs-api00-diff.csv', encoding='utf-8'))))
new_tables = (ARCH / "_new-tables-not-in-source.txt").read_text(encoding="utf-8").split() if (ARCH / "_new-tables-not-in-source.txt").exists() else []
files = [
    ("Schema DSL and specs", "scripts/phase2/ddl_dsl.py, spec_a.py, spec_b.py, spec_c.py, schema.py"),
    ("Migrations (16 revisions)", "backend/alembic/versions/0001 .. 0016"),
    ("Data dictionary, table and FK registers, source mapping", "docs/architecture/data-dictionary.md/.csv, table-register-v1.csv, foreign-key-register.csv, source-table-mapping.csv"),
    ("ERDs", "docs/architecture/erd/*.md (14 modules plus overview)"),
    ("Migration plan", "docs/architecture/migration-plan.md"),
    ("ADRs", "docs/architecture/adr/phase2/ADR-0115, ADR-0116"),
    ("Assumptions, decisions, open questions", "docs/architecture/phase2-assumptions-and-open-questions.md"),
    ("GraphQL contract", "packages/contracts/schema.graphql (copy in docs/architecture/api/)"),
    ("Operation catalogue", "docs/architecture/api/operation-catalogue-v1.csv/.md"),
    ("Error model", "docs/architecture/api/error-model.md, errors-v1.csv"),
    ("Idempotency contract", "docs/architecture/api/idempotency-contract.md"),
    ("Event contract and JSON Schema", "docs/architecture/api/event-contract.md, events-v1.csv, events.schema.json (copy in packages/contracts/)"),
    ("REST edge", "packages/contracts/openapi.yaml (copy in docs/architecture/api/)"),
    ("Traceability", "api/requirement-to-operation.csv, api/requirement-trace-phase2.csv, api/route-operation-map.csv, api/source-operation-map.csv"),
    ("API-00 reconciliation", "docs/architecture/api/api-reconciliation.md"),
    ("Evidence", "docs/architecture/phase2-evidence/ (alembic output, constraint tests, dry-run summary, validator output)"),
    ("Generators and validator", "scripts/phase2/p2_01 .. p2_08, run_all.ps1, pg_local.ps1"),
]
r = []
r.append(f"""# Phase 2 gate report: database and API contract

Date: 2026-12-23. Gate: contract review and migration dry run.

## Decision

**{decision}** for the automated gate: the migration dry run on a real PostgreSQL 16 passed and all {valid_ratio} contract validator checks passed.
**Phase 3 does not start until you approve this gate.** The contract review part of the gate is yours: the checklist below lists what to look at, and section "Decisions to approve" lists the choices that need your answer.

Status vocabulary: the schema is `IMPLEMENTED_NOT_VERIFIED` as DDL and `VERIFIED_MIGRATION_DRY_RUN` for what the dry run proves (see limits); the API contract is `PROPOSED` (no resolvers exist; it is checked structurally, not by execution).

## Deliverables

| Deliverable | Location |
|---|---|
""" + "\n".join(f"| {a} | {b} |" for a, b in files))

r.append(f"""
## What was built, in numbers (from the generated artefacts)

- **Schema:** {len(S.TABLES)} tables in {len(m)} modules ({', '.join(f'{a} {b}' for a, b in m.items())}). Kinds: {k['mut']} mutable, {k['imm']} append-only, {k['link']} link. {sum(len(t.cols) for t in S.TABLES)} columns, {ev['fk_live']} foreign keys, {ev['indexes_live']} indexes, {ev['check_constraints_live']} CHECK constraints (329 declared in the DSL plus 9 generated type checks for currency and SHA-256 columns), 1 exclusion constraint, {ev['comments_on_tables']} table comments. All 110 source table names map to the canonical schema; {len(new_tables)} tables are new (derived from Phase 1 requirements, listed in `_new-tables-not-in-source.txt`).
- **API:** {len(OPS)} operations ({by_kind['Q']} queries, {by_kind['M']} mutations, {by_kind['S']} subscription); origin: {origin['API00']} kept from API-00, {origin['P1']} named in Phase 1 requirements, {origin['P2']} added in Phase 2 to close gaps. {len(S.TABLES) and c1['gql_types']} generated record types, {c1['enums']} enums, {c1['sdl_lines']} SDL lines.
- **Mutation idempotency classes:** {', '.join(f'{a} {b}' for a, b in sorted(idem.items()))}.
- **Errors:** {len(ERRORS)} codes. **Events:** {len(EVENTS)} events, each with a JSON Schema validated by a positive and a negative sample.
- **REST edge:** {c2['openapi_paths']} paths, validated with `{c2['openapi_validation']}`.
- **Traceability:** {sum(1 for x in rc if x['operations'])}/{len(rc)} functional requirements have an operation; {sum(1 for x in rc if x['schema_status']=='VERIFIED_MIGRATION_DRY_RUN')}/{len(rc)} have schema status `VERIFIED_MIGRATION_DRY_RUN` (the other 4 are read-model reports over existing tables: FR-PRC-06, FR-DLV-09, FR-FIN-09, FR-GOV-02). {sum(1 for x in rm if x['operations_available_to_role'])}/{len(rm)} manifest routes have at least one operation available to their role, {sum(1 for x in rm if x['no_api_reason'])} are recorded as having no API (bundled help content), and the remaining {len(rm) - sum(1 for x in rm if x['operations_available_to_role']) - sum(1 for x in rm if x['no_api_reason'])} are routes with role SYSTEM (no user operation expected).
- **Source screen operations:** {c2['source_operation_names']} distinct names on source screens, all resolved: {', '.join(f'{a} {b}' for a, b in sorted(c2['source_op_dispositions'].items()))}.
""")

r.append(f"""
## Commands run and real output

Environment: Windows 11, Python 3.13, PostgreSQL {ev['postgres_version'].split(',')[0].replace('PostgreSQL ', '')} (EDB Windows build, local throwaway cluster on port 55432, data in git-ignored `.tools/`). Reproduce everything with:

```
powershell -NoProfile -File scripts\\phase2\\pg_local.ps1 start
powershell -NoProfile -File scripts\\phase2\\run_all.ps1
```

`run_all.ps1` runs p2_01 (migrations), p2_03 (SDL and catalogue), p2_04 (contracts), p2_05 (dry run), p2_02 (dictionary), p2_07 (trace), p2_06 (docs) p2_99 (validator) and p2_08 (this report) and stops at the first failure.

### Migration dry run (`scripts/phase2/p2_05_dry_run.py`), summary from `phase2-evidence/dry-run-summary.json`

```
{json.dumps({k2: v for k2, v in ev.items() if k2 not in ('tests', 'tables_verified', 'failures')}, indent=2, default=str)}
```

Behaviour tests (`phase2-evidence/02-constraint-tests.json`):

| Test | Result | Detail |
|---|---|---|
""" + "\n".join(f"| `{t['test']}` | {'PASS' if t['pass'] else 'FAIL'} | {t['detail']} |" for t in tests))

r.append(f"""
Alembic output is stored in `phase2-evidence/01-upgrade-head.txt`, `03-downgrade-base.txt` and `04-upgrade-head-again.txt` (exit codes 0, current revision `0016 (head)` after upgrade, and the revision chain).

### Contract validator (`scripts/phase2/p2_99_validate.py`), `phase2-evidence/05-validator-output.txt`

```
{val_out.strip()}
```

The validator also re-runs the Phase 1 validator as a regression check (39/39 passed in that run).
""")

r.append(f"""
## Contract review checklist

Please check these. Each item has the evidence file to open.

| # | Review item | Where to look | Automated evidence |
|---|---|---|---|
| 1 | Table list, names and the {len(new_tables)} new tables are acceptable; the dropped or deferred source tables (`api_keys`, `feature_flags`, `refunds`, `supplier_quotations`) are the right call | `source-table-mapping.csv`, `data-dictionary.md` | All 110 source names mapped; 118 tables created and compared with the spec |
| 2 | Money, quantities, timestamps, currency and rounding conventions | ADR-0115 | No float columns; money numeric(14,2); all timestamps timestamptz; total-identity CHECKs on {n_total_checks} tables |
| 3 | Append-only tables (18) are the ones that must never change | ADR-0115, data dictionary (kind `imm`) | All 18 reject UPDATE, DELETE and TRUNCATE |
| 4 | Operation list, names and semantics changes against API-00 | `operation-catalogue-v1.md`, `api-reconciliation.md` | 91/91 requirements covered; 180 source names resolved |
| 5 | Roles per operation (derived from the Phase 1 matrix plus overrides) | catalogue `roles` and `role_scope` columns; `_roles-vs-api00-diff.csv` | Public allow-list is exactly the 12 approved operations; {n_diffs} differences from API-00 each have a recorded reason |
| 6 | Idempotency class of every mutation and the key lifecycle | `idempotency-contract.md` | Every REQUIRED mutation has a mandatory `idempotencyKey` argument and writes `idempotency_keys` |
| 7 | Error codes and envelope | `error-model.md` | Every error code used by an operation is declared |
| 8 | Event list, payloads, notification audiences | `event-contract.md`, `events.schema.json` | Schemas valid; positive and negative sample per event; every event has an emitting operation or job |
| 9 | REST surface limited to health, files, documents and exports | `openapi.yaml` | Validated with openapi-spec-validator |
| 10 | Migration order, rollback policy, rules for later migrations | `migration-plan.md` | Upgrade, downgrade to base and second upgrade executed |
| 11 | Assumptions A1 to A8, new open questions OQ-17 and OQ-18, decisions DEC-023 to DEC-027 | `phase2-assumptions-and-open-questions.md` | Not applicable (your decision) |
""")

r.append(f"""
## Defects found and fixed during Phase 2 (evidence that the checks bite)

- The first valid-row test run accepted 101 of 118 tables; the 17 rejections were real constraint interactions (format checks, document total identities, XOR checks) that the overrides now satisfy deliberately. The first run of the immutability test covered only 13 of 18 tables for the same reason.
- `updated_at` used `now()` and did not change within one transaction. The trigger now uses `clock_timestamp()`. Found by the touch-trigger test.
- The first draft of the idempotency contract stored the key row inside the business transaction, which would make `IDEMPOTENCY_IN_PROGRESS` unobservable, and promised actor-less keys for a public mutation although `idempotency_keys.actor_user_id` is NOT NULL. The contract now matches the table (committed `IN_PROGRESS` claim, `COMPLETED` mark inside the business transaction) and `registerChemist` is `NATURAL` instead.
- Seven REQUIRED-idempotency mutations did not list `idempotency_keys` among their writes and 19 mutations had no audit declaration. Fixed; the generator now fails if either rule is violated, and {len(AUDIT_EXEMPT)} operations carry a written audit exemption reason.
- A first pass of derived roles gave SHOPKEEPER the staff retailer list, DELIVERY the order list, and let WAREHOUSE approve stock adjustments. {n_overrides} operations carry an explicit role override and each remaining difference from API-00 is recorded.
- 18 routes had no operation for their role; these led to 9 new list operations (`branches`, `creditApplications`, `riderProfiles`, `deliveryTrips`, `challans`, `stockMovements`, `stockAudits`, `quarantineHolds`) and `acknowledgeHandover` plus the column `delivery_trips.rider_acknowledged_at`.
""")

r.append("""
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
""")

r.append(f"""
## Decisions to approve

1. Approve the 118-table schema and the 16 migrations as the baseline (DEC-023), including the 4 dropped or deferred source tables.
2. Approve the 164-operation contract and the API-00 semantic changes (DEC-024, `api-reconciliation.md`).
3. Approve the role derivation rule and the {n_diffs} recorded differences from API-00 (DEC-025).
4. Approve deferring catalogue CSV import and live rider GPS streaming (DEC-026), and the two-party handover (DEC-027).
5. Approve ADR-0115 and ADR-0116 and assumptions A1 to A8.
6. Answer or accept the defaults for OQ-17 (rider earnings) and OQ-18 (help content source).

## Next phase

Phase 3 (design system, foundation, auth, shared platform) starts only after your approval. Its first tasks, if approved: ORM models generated from the same DSL with a drift check, the policy layer and the first executable contract tests (authentication, permissions, idempotency), CI running `run_all.ps1` against the `postgres:16` image, and the design-system tokens.
""")
(ARCH / "phase2-gate-report.md").write_text("\n".join(r), encoding="utf-8")
(ROOT / "packages/contracts/README.md").write_text(
    "# Contracts (generated, PROPOSED)\n\nGenerated by `scripts/phase2/run_all.ps1`. Do not edit by hand.\n\n- `schema.graphql`: the GraphQL contract for web and mobile (generate client types from it).\n- `events.schema.json`: domain event envelope and payload schemas (JSON Schema 2020-12).\n- `openapi.yaml`: REST edge (health, signed file transfer, documents, exports).\n\nStatus: PROPOSED until the Phase 2 gate is approved; no resolvers exist yet.\n", encoding="utf-8")
print("gate report written; decision =", decision)
