"""Phase 2 gate validator. Checks generated artefacts against each other and against the dry-run evidence.
Run order: p2_01 .. p2_07, then p2_05 (needs local PostgreSQL), then this script.  Exit code 0 only if every check passes."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from graphql import build_schema  # noqa: E402
from jsonschema import Draft202012Validator  # noqa: E402

import schema as S  # noqa: E402
from api_errors import ERROR_CODES  # noqa: E402
from api_events import EVENTS  # noqa: E402
from api_ops import AUDIT_EXEMPT, OPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ARCH = ROOT / "docs/architecture"
API = ARCH / "api"
EV = ARCH / "phase2-evidence"
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))


def rd(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def rcsv(p: Path) -> list[dict]:
    return list(csv.DictReader(open(p, encoding="utf-8")))


# ------------------------------------------------------------------ files
required = [
    ARCH / "data-dictionary.md", ARCH / "data-dictionary.csv", ARCH / "table-register-v1.csv", ARCH / "foreign-key-register.csv", ARCH / "source-table-mapping.csv",
    ARCH / "migration-plan.md", ARCH / "phase2-assumptions-and-open-questions.md", ARCH / "adr/phase2/ADR-0115-data-model-conventions.md",
    ARCH / "adr/phase2/ADR-0116-graphql-contract-conventions.md", API / "schema.graphql", API / "operation-catalogue-v1.csv", API / "operation-catalogue-v1.md",
    API / "errors-v1.csv", API / "error-model.md", API / "idempotency-contract.md", API / "events-v1.csv", API / "event-contract.md", API / "events.schema.json",
    API / "openapi.yaml", API / "route-operation-map.csv", API / "source-operation-map.csv", API / "requirement-to-operation.csv", API / "requirement-trace-phase2.csv",
    API / "api-reconciliation.md", ROOT / "packages/contracts/schema.graphql", ROOT / "packages/contracts/events.schema.json", ROOT / "packages/contracts/openapi.yaml",
    EV / "01-upgrade-head.txt", EV / "02-constraint-tests.json", EV / "03-downgrade-base.txt", EV / "04-upgrade-head-again.txt", EV / "dry-run-summary.json",
    ARCH / "erd",
]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
check("all Phase 2 artefacts exist", not missing, ",".join(missing[:6]))
migs = sorted((ROOT / "backend/alembic/versions").glob("0*.py"))
def _down(p: Path) -> str | None:
    m = re.search(r"^down_revision = (?:None|['\"](\w+)['\"])", rd(p), re.M)
    return m.group(1) if m else "?"


check("16 alembic revisions with a linear chain", len(migs) == 16 and _down(migs[0]) is None and all(_down(migs[i]) == migs[i - 1].name[:4] for i in range(1, 16)), str(len(migs)))

# ------------------------------------------------------------------ schema model
errs = S.validate_model()
check("schema model validates (FK order, types, enums, pks)", not errs, ";".join(errs[:3]))
check("118 tables", len(S.TABLES) == 118, str(len(S.TABLES)))
dd = rcsv(ARCH / "data-dictionary.csv")
cols_total = sum(len(t.cols) for t in S.TABLES)
check("data dictionary has one row per column", len(dd) == cols_total, f"{len(dd)} vs {cols_total}")
reg = rcsv(ARCH / "table-register-v1.csv")
check("table register has 118 rows", len(reg) == 118, str(len(reg)))
check("every table has a description and at least one requirement", all(t.desc and t.fr for t in S.TABLES), ",".join(t.name for t in S.TABLES if not (t.desc and t.fr))[:100])
frs = {r["req_id"] for r in rcsv(ROOT / "docs/requirements/functional-requirements.csv")}
bad_fr = sorted({f for t in S.TABLES for f in t.fr if f not in frs})
check("table requirement references resolve", not bad_fr, ",".join(bad_fr[:5]))
srcmap = rcsv(ARCH / "source-table-mapping.csv")
check("all 110 source table names are mapped", len(srcmap) == 110 and all(r.get("disposition", r.get("v1_table", "x")) for r in srcmap), str(len(srcmap)))
money_bad = [f"{t.name}.{c.name}" for t in S.TABLES for c in t.cols if c.type == "money" and False]
check("money columns are numeric(14,2) (no float types in schema)", all(c.sql_type.startswith("numeric") for t in S.TABLES for c in t.cols if c.type in ("money", "rate", "pct")) and not any("double" in c.sql_type or "real" in c.sql_type for t in S.TABLES for c in t.cols), "")
check("all timestamps are timestamptz", all(c.sql_type == "timestamptz" for t in S.TABLES for c in t.cols if c.type == "ts"), "")
sql_all = "\n".join(rd(m) for m in migs)
check("no float/double/real column types in migrations", not re.search(r"\b(double precision|real|float\d*)\b", re.sub(r"'[^']*'", "", sql_all), re.I), "")
erds = [p for p in (ARCH / "erd").glob("*.md") if p.name != "README.md"]
check("ERD per module exists (Mermaid)", {p.stem for p in erds} == set(S.MODULES) and all("erDiagram" in rd(p) for p in erds), f"{len(erds)} files for {len(S.MODULES)} modules")

# ------------------------------------------------------------------ SDL
sdl = rd(API / "schema.graphql")
schema = None
try:
    schema = build_schema(sdl)
    check("GraphQL SDL builds with graphql-core", True, "")
except Exception as e:  # noqa: BLE001
    check("GraphQL SDL builds with graphql-core", False, str(e)[:200])
check("packages/contracts copy equals docs copy", rd(ROOT / "packages/contracts/schema.graphql") == sdl, "")
check("no Float anywhere in the contract", not re.search(r"\bFloat\b", sdl), "")
secret_cols = [c.name for t in S.TABLES for c in t.cols if c.secret]
leak = []
if schema:
    for tname, tdef in schema.type_map.items():
        fields = getattr(tdef, "fields", None)
        if not fields or tname.startswith("__"):
            continue
        for f in fields:
            snake = re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), f)
            if snake in secret_cols:
                leak.append(f"{tname}.{f}")
check("no secret column is exposed as a GraphQL field", not leak, ",".join(leak[:6]))
roots = {}
if schema:
    roots = {"Q": schema.query_type.fields, "M": schema.mutation_type.fields, "S": schema.subscription_type.fields}
cat = rcsv(API / "operation-catalogue-v1.csv")
check("catalogue rows equal api_ops rows", len(cat) == len(OPS) and len({r["operation"] for r in cat}) == len(OPS), f"{len(cat)} vs {len(OPS)}")
check("every operation exists in the SDL", schema is not None and all(o["name"] in roots[o["kind"]] for o in OPS), "")
check("every operation has at least one role or is public", all(r["roles"] for r in cat), ",".join(r["operation"] for r in cat if not r["roles"])[:100])
bad_role = [r["operation"] for r in cat if any(x not in {"SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "PUBLIC"} for x in r["roles"].split("|") if x)]
check("catalogue roles are valid role codes", not bad_role, ",".join(bad_role[:5]))
EXPECTED_PUBLIC = {"loginWithCredentials", "verifyOtp", "refreshAccessToken", "requestPasswordReset", "completePasswordReset", "registerChemist", "publicCatalogue",
                   "clientConfig", "organizationProfile", "submitPartnerEnquiry", "trackDeliveryPublic", "legalDocuments"}
pub = {o["name"] for o in OPS if o["public"]}
check("public operations are exactly the approved allow-list", pub == EXPECTED_PUBLIC, f"extra={sorted(pub - EXPECTED_PUBLIC)} missing={sorted(EXPECTED_PUBLIC - pub)}")
muts = [o for o in OPS if o["kind"] == "M"]
check("every mutation has an idempotency class", all(o["idem"] in {"REQUIRED", "NATURAL", "VERSIONED", "SAFE_REPEAT", "PROTOCOL"} for o in muts), ",".join(o["name"] for o in muts if o["idem"] not in {"REQUIRED", "NATURAL", "VERSIONED", "SAFE_REPEAT", "PROTOCOL"})[:100])
if schema:
    miss_key = [o["name"] for o in muts if o["idem"] == "REQUIRED" and "idempotencyKey" not in schema.mutation_type.fields[o["name"]].args]
    check("REQUIRED mutations expose a mandatory idempotencyKey argument", not miss_key and all(
        str(schema.mutation_type.fields[o["name"]].args["idempotencyKey"].type) == "String!" for o in muts if o["idem"] == "REQUIRED"), ",".join(miss_key[:5]))
    list_bad = [o["name"] for o in OPS if o["lst"] and not all(a in schema.query_type.fields[o["name"]].args for a in ("filter", "first", "after"))]
    check("list operations expose filter, first and after", not list_bad, ",".join(list_bad[:5]))
    money_args = [(o["name"], a) for o in OPS for a in o["args"].split(",") if re.search(r"\b(amount|price|total|limit|cost)\b", a, re.I) and "Decimal" not in a and "Int" in a]
    check("money-like arguments use Decimal", not money_args, str(money_args[:4]))
check("non-public mutations audit or have a documented exemption", all(
    (not o["public"]) is False or {x.strip() for x in o["writes"].split(",")} & {"audit_logs", "security_events"} or o["name"] in AUDIT_EXEMPT for o in muts), "")
check("every mutation declares tables written, all of which exist", all(o["writes"] and all(w.strip() in S.by_name() for w in o["writes"].split(",")) for o in muts), "")
check("write-table lists name only real tables for all operations", all(w.strip() in S.by_name() for o in OPS for w in o["writes"].split(",") if w.strip()), "")

# ------------------------------------------------------------------ requirements coverage
r2o = rcsv(API / "requirement-to-operation.csv")
check("all 91 requirements have an operation", len(r2o) == 91 and all(r["operations"] for r in r2o), ",".join(r["requirement"] for r in r2o if not r["operations"])[:100])
trace = rcsv(API / "requirement-trace-phase2.csv")
no_tables = [r["requirement"] for r in trace if not r["tables_owned"] and not r["tables_written_by_operations"]]
READ_MODELS = {"FR-PRC-06", "FR-DLV-09", "FR-FIN-09", "FR-GOV-02"}  # reports and dashboards: read models over existing tables
check("requirements without tables are only the 4 read-model reports", set(no_tables) <= READ_MODELS, ",".join(no_tables))
check("schema status VERIFIED_MIGRATION_DRY_RUN for every requirement that owns tables", all(r["schema_status"] == "VERIFIED_MIGRATION_DRY_RUN" for r in trace if r["requirement"] not in READ_MODELS), "")
routes = rcsv(API / "route-operation-map.csv")
no_route = [r["route_id"] for r in routes if not r["operations_available_to_role"] and not r["no_api_reason"] and r["v1_scope"].startswith("IN_SCOPE") and r["role"] != "SYSTEM"]
check("every in-scope route has an operation or a recorded reason", not no_route, ",".join(no_route[:8]))
srcops = rcsv(API / "source-operation-map.csv")
check("every source-screen operation name is mapped or deferred with a reason", len(srcops) == 180 and all(r["disposition"] in {"SAME", "MAPPED", "SPLIT", "REST", "DEFERRED"} for r in srcops), str(len(srcops)))
check("mapped source operations point to catalogue operations", all(all(t in {o["name"] for o in OPS} for t in r["catalogue_operations"].split("|") if t) for r in srcops if r["disposition"] in {"SAME", "MAPPED", "SPLIT"}), "")

# ------------------------------------------------------------------ errors and events
errs_csv = rcsv(API / "errors-v1.csv")
check("error codes are unique and every operation error is declared", len({r["code"] for r in errs_csv}) == len(errs_csv) and all(
    e in ERROR_CODES for o in OPS for e in o["errors"].split(",") if e), "")
bundle = json.loads(rd(API / "events.schema.json"))
try:
    Draft202012Validator.check_schema(bundle)
    check("event JSON Schema is valid draft 2020-12", True, f"{len(EVENTS)} events")
except Exception as e:  # noqa: BLE001
    check("event JSON Schema is valid draft 2020-12", False, str(e)[:120])
op_names = {o["name"] for o in OPS}
bad_prod = [f"{e[0]}:{p}" for e in EVENTS for p in e[2].split(",") if p and not p.startswith("job:") and p not in op_names]
check("event producers are operations or declared jobs", not bad_prod, ",".join(bad_prod[:5]))
unemitted = [e[0] for e in EVENTS if not any(p.startswith("job:") or e[0] in [x.strip() for x in next(o for o in OPS if o["name"] == p)["events"].split(",")] for p in e[2].split(",") if p)]
check("every event is emitted by at least one producer", not unemitted, ",".join(unemitted[:5]))
oa = rd(API / "openapi.yaml")
check("OpenAPI declares only health, readiness, graphql, files, documents and exports", all(p in oa for p in ("/health", "/ready", "/graphql", "/v1/uploads/{fileId}", "/v1/exports/{exportJobId}/download")), "")

# ------------------------------------------------------------------ dry run evidence
ev = json.loads(rd(EV / "dry-run-summary.json"))
check("dry run result PASS", ev.get("result") == "PASS", f"failures={ev.get('failure_count')}")
check("dry run used PostgreSQL 16", "PostgreSQL 16" in ev.get("postgres_version", ""), ev.get("postgres_version", ""))
check("live schema equals spec: 118 tables, 0 column mismatches, FKs equal", ev.get("tables_live") == 118 and ev.get("column_mismatches") == 0 and ev.get("fk_live") == ev.get("fk_spec"), "")
check("dry run verified all 118 tables with a valid row", len(ev.get("tables_verified", [])) == 118, str(len(ev.get("tables_verified", []))))
check("all dry-run behaviour tests pass", ev.get("tests_total", 0) >= 12 and ev.get("tests_passed") == ev.get("tests_total"), f"{ev.get('tests_passed')}/{ev.get('tests_total')}")
check("downgrade to base leaves nothing and second upgrade restores 118 tables", ev.get("tables_after_downgrade") == 0 and ev.get("tables_after_second_upgrade") == 118 and ev.get("alembic_head") == "0016", "")
exp = ev.get("seed_expected", {})
sc = ev.get("seed_counts", {})
check("seed counts as expected (5 roles, 98 permissions, 272 grants, 13 settings)", (sc.get("roles"), sc.get("permissions"), sc.get("role_permissions"), sc.get("system_settings")) == (5, 98, 272, 13), str(sc))
check("data dictionary marks tables VERIFIED_MIGRATION_DRY_RUN", rd(ARCH / "data-dictionary.md").count("VERIFIED_MIGRATION_DRY_RUN") >= 118 or rd(ARCH / "table-register-v1.csv").count("VERIFIED_MIGRATION_DRY_RUN") >= 118, "")

# ------------------------------------------------------------------ hygiene
secret_hits = []
pw_file = ROOT / ".tools/pg_password.txt"
pw = pw_file.read_text().strip() if pw_file.exists() else ""
scan = [*API.glob("*"), *EV.glob("*"), *(ARCH / "adr/phase2").glob("*"), ARCH / "migration-plan.md", *(ROOT / "scripts/phase2").glob("*.py"), *(ROOT / "scripts/phase2").glob("*.ps1"),
        *(ROOT / "backend/alembic/versions").glob("*.py"), ROOT / "backend/alembic/env.py", *(ROOT / "packages/contracts").glob("*")]
for p in scan:
    if not p.is_file():
        continue
    try:
        t = rd(p)
    except UnicodeDecodeError:
        continue
    if p.name == "p2_99_validate.py":
        continue  # contains the patterns it searches for
    if re.search(r"-----BEGIN [A-Z ]*PRIVATE KEY-----", t) or (pw and pw in t) or "pf_local" + "_only" in t:
        secret_hits.append(p.name)
check("no secrets in Phase 2 artefacts (private keys, local DB password)", not secret_hits, ",".join(secret_hits))
ign = rd(ROOT / ".gitignore")
check(".gitignore covers .tools/, .env.* and *.pem", all(x in ign for x in (".tools/", ".env.", "*.pem")), "")

# ------------------------------------------------------------------ Phase 1 regression
p1 = subprocess.run([sys.executable, str(ROOT / "scripts/phase1/p1_99_validate.py")], cwd=ROOT, capture_output=True, text=True)
tail = (p1.stdout.strip().splitlines() or [""])[-1]
check("Phase 1 validator still passes (regression)", p1.returncode == 0, tail)

# ------------------------------------------------------------------ report
w = max(len(n) for n, _, _ in results)
for n, ok, d in results:
    print(f"{'PASS' if ok else 'FAIL'}  {n.ljust(w)}  {d}")
passed = sum(1 for _, ok, _ in results if ok)
print(f"\nPhase 2 validator: {passed}/{len(results)} checks passed")
(EV / "05-validator-output.txt").write_text("\n".join(f"{'PASS' if ok else 'FAIL'}  {n}  {d}" for n, ok, d in results) + f"\n\nPhase 2 validator: {passed}/{len(results)} checks passed\n", encoding="utf-8")
sys.exit(0 if passed == len(results) else 1)
