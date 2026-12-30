"""Phase 1 / Step 2: render functional requirements (md + csv) and check them against the frozen manifest and API-00."""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARCH_DIR, REQ_DIR, read_csv, write_csv  # noqa: E402
from requirements_data import REQS, WF_ORIGIN, WF_TITLES  # noqa: E402

man = read_csv(REQ_DIR / "canonical-route-manifest-v1.csv")
code_to_row: dict[str, dict] = {}
for r in man:
    code_to_row[r["canonical_code"]] = r
    for a in filter(None, r["alias_codes"].split(";")):
        code_to_row[a] = r
api = {o["name"]: o for o in read_csv(ARCH_DIR / "api-operation-register.csv")}

errors: list[str] = []
ids = [f.id for f in REQS]
if len(ids) != len(set(ids)):
    errors.append("duplicate FR ids: " + ", ".join(i for i, n in Counter(ids).items() if n > 1))
for f in REQS:
    if not (f.ac and f.authz and f.validation and f.statement and f.actors):
        errors.append(f"{f.id}: missing acceptance/authz/validation/statement/actors")
    for s in f.screens:
        if s not in code_to_row:
            errors.append(f"{f.id}: unknown screen {s}")
    for o in f.ops:
        if o.startswith("NEW:"):
            if o[4:] in api:
                errors.append(f"{f.id}: {o} already exists in API-00")
        elif o not in api:
            errors.append(f"{f.id}: operation {o} not in API-00")
    if f.wf not in WF_TITLES:
        errors.append(f"{f.id}: bad workflow {f.wf}")
if errors:
    print("\n".join(errors))
    sys.exit(1)

# ---------------- CSV
rows = []
for f in REQS:
    rows.append({
        "req_id": f.id, "workflow": f.wf, "title": f.title, "actors": f.actors, "statement": f.statement,
        "acceptance_criteria": " || ".join(f.ac), "authorization": f.authz, "validation": f.validation,
        "api_operations": ";".join(f.ops), "screens": ";".join(f.screens), "special_states": f.states, "open_question": f.open_q,
        "status": "APPROVED",
    })
write_csv(REQ_DIR / "functional-requirements.csv", list(rows[0].keys()), rows)

# ---------------- MD
L = ["# Functional requirements (Phase 1)", ""]
L += ["Status of every requirement: `APPROVED` (owner approval 2026-12-23; thresholds marked PROPOSED were approved as configurable defaults). Nothing here is implemented (`DOCUMENTED_ONLY`).",
      "Data: `functional-requirements.csv`; authored in `scripts/phase1/requirements_data.py`; checked by `p1_03_requirements.py` against the frozen manifest and API-00.", "",
      "## Common rules (apply to every requirement)", "",
      "1. The backend decides authorisation, pricing, stock, credit, financial and warehouse-scope outcomes; clients display only.",
      "2. Money is Decimal with explicit currency (INR) and tax metadata; timestamps are timezone-aware.",
      "3. Mutations of stock, ledger or payments are transactional, audited and idempotent when retried.",
      "4. Every screen implements loading, empty, error, success and permission-denied states, and offline where the app supports it (NFR-UX-01).",
      "5. No operation, table, screen or integration listed here is claimed to exist. `NEW:` operations must be defined in Phase 2; operations without `NEW:` are named in API-00 (itself `DOCUMENTED_ONLY`).",
      "6. Numeric thresholds marked PROPOSED come from nowhere in the source; they are defaults for you to confirm or change.", ""]
by_wf = defaultdict(list)
for f in REQS:
    by_wf[f.wf].append(f)
L += ["## Index", "", "| Workflow | Title | Origin | Requirements |", "|---|---|---|---|"]
for wf in WF_TITLES:
    L.append(f"| {wf} | {WF_TITLES[wf]} | {WF_ORIGIN[wf]} | {len(by_wf[wf])} |")
L.append(f"| | **Total** | | **{len(REQS)}** |")
L.append("")
for wf in WF_TITLES:
    L += [f"## {wf} {WF_TITLES[wf]}", ""]
    for f in by_wf[wf]:
        L += [f"### {f.id} {f.title}", "",
              f"- **Actors:** {f.actors}", f"- **Requirement:** {f.statement}", "- **Acceptance criteria:**"]
        L += [f"  {i}. {a}" for i, a in enumerate(f.ac, 1)]
        L += [f"- **Authorisation:** {f.authz}", f"- **Validation:** {f.validation}"]
        if f.states:
            L.append(f"- **Special states:** {f.states}")
        L.append("- **API:** " + (", ".join(f"`{o}`" for o in f.ops) if f.ops else "none"))
        scr = ", ".join(f"`{s}`" for s in f.screens) if f.screens else "none"
        L.append(f"- **Screens:** {scr}")
        if f.open_q:
            L.append(f"- **Open question:** {f.open_q}")
        L.append("")
(REQ_DIR / "functional-requirements.md").write_text("\n".join(L), encoding="utf-8")

# ---------------- coverage of the frozen manifest
covered = {code_to_row[s]["route_id"] for f in REQS for s in f.screens}
impl = [r for r in man if r["v1_scope"] == "IN_SCOPE_PROPOSED"]
unc = [r for r in impl if r["route_id"] not in covered]
write_csv(REQ_DIR / "_manifest-uncovered-by-fr.csv", ["route_id", "route", "canonical_code", "title", "role", "workflow", "target_app"],
          [{k: r[k] for k in ("route_id", "route", "canonical_code", "title", "role", "workflow", "target_app")} for r in unc])
print(f"{len(REQS)} requirements; in-scope routes {len(impl)}; covered {len(impl) - len(unc)}; uncovered {len(unc)}")
ops_used = {o[4:] if o.startswith('NEW:') else o for f in REQS for o in f.ops}
print("API-00 ops referenced:", len([o for o in ops_used if o in api]), "of", len(api), "; NEW ops:", len({o for f in REQS for o in f.ops if o.startswith('NEW:')}))
print("unreferenced API-00 ops:", sorted(set(api) - ops_used))
