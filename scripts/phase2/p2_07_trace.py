"""Phase 2 traceability: requirement -> operations -> tables (owned and written) -> events, with schema evidence status."""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import schema as S  # noqa: E402
from api_ops import OPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/architecture/api"
ev_path = ROOT / "docs/architecture/phase2-evidence/dry-run-summary.json"
ev = json.loads(ev_path.read_text(encoding="utf-8")) if ev_path.exists() else {}
verified = set(ev.get("tables_verified", [])) if ev.get("result") == "PASS" else set()

frs = [r["req_id"] for r in csv.DictReader(open(ROOT / "docs/requirements/functional-requirements.csv", encoding="utf-8"))]
owned = defaultdict(set)
for t in S.TABLES:
    for f in t.fr:
        owned[f].add(t.name)
ops_by = defaultdict(list)
written = defaultdict(set)
events = defaultdict(set)
for o in OPS:
    for f in [x.strip() for x in o["frs"].split(",") if x.strip()]:
        ops_by[f].append(o["name"])
        for w in [x.strip() for x in o["writes"].split(",") if x.strip()]:
            written[f].add(w)
        for e in [x.strip() for x in o["events"].split(",") if x.strip()]:
            events[f].add(e)
rows = []
no_table = []
for f in frs:
    tabs = owned[f] | written[f]
    ok = bool(tabs) and tabs <= verified
    if not tabs:
        no_table.append(f)
    rows.append([f, "|".join(sorted(set(ops_by[f]))), "|".join(sorted(owned[f])), "|".join(sorted(written[f])), "|".join(sorted(events[f])),
                 "PROPOSED" if ops_by[f] else "NONE",
                 "VERIFIED_MIGRATION_DRY_RUN" if ok else ("PARTIAL" if tabs & verified else "NONE"),
                 "Business rules and API behaviour untested until Phase 3"])
with open(OUT / "requirement-trace-phase2.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["requirement", "operations", "tables_owned", "tables_written_by_operations", "events", "contract_status", "schema_status", "limit"])
    w.writerows(rows)
print(f"FRs={len(frs)} with_operation={sum(1 for r in rows if r[1])} with_tables={sum(1 for r in rows if r[2] or r[3])} schema_verified={sum(1 for r in rows if r[6]=='VERIFIED_MIGRATION_DRY_RUN')}")
print("FRs without any table:", no_table)
