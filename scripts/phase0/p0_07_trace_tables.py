"""Phase 0 / Step 7: workflow x role counts and API-00 op counts per workflow (feeds the traceability report)."""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from common import ARCH_DIR, REQ_DIR, read_csv

man = [e for e in read_csv(REQ_DIR / "canonical-route-manifest.csv") if e["entity_class"] in ("SCREEN", "WORKSPACE_HUB")]
ops = read_csv(ARCH_DIR / "api-operation-register.csv")
mat = read_csv(ARCH_DIR / "screen-data-api-db-matrix.csv")

DOMAIN_WF = {
    "Authentication": "WF0", "Users": "WF0", "Roles and permissions": "WF0", "Organizations": "WF11", "Warehouses": "WF4",
    "Shopkeepers": "WF1/WF2", "Verification": "WF1", "Products": "WF5", "Categories and brands": "WF5", "Suppliers": "WF3",
    "Procurement": "WF3", "Inventory": "WF4", "Stock batches": "WF4", "Transfers": "WF4", "Orders": "WF5",
    "Picking and packing": "WF4", "Invoices": "WF8", "Challans": "WF8", "Returns": "WF7", "Credit notes": "WF7",
    "Payments": "WF8", "Ledger": "WF8", "Delivery": "WF6", "POD": "WF6", "Notifications": "WF10", "Reports": "WF11",
    "Audit logs": "WF11", "Settings": "WF11",
}
wf_roles: dict[str, Counter] = defaultdict(Counter)
for e in man:
    wf_roles[e["workflow"].split("_")[0]][e["role"]] += 1
op_by_wf: dict[str, list] = defaultdict(list)
for o in ops:
    for w in DOMAIN_WF[o["domain"]].split("/"):
        op_by_wf[w].append(o)
mapped_codes = {r["screen_code"] for r in mat}
ent_mapped = Counter()
ent_total = Counter()
for e in man:
    w = e["workflow"].split("_")[0]
    ent_total[w] += 1
    if e["screen_code"] in mapped_codes:
        ent_mapped[w] += 1

lines = ["| Workflow tag | Screen entities | of which with any API/table mapping | Roles (entities) | API-00 ops (documented / proposed / future / missing) |", "|---|---|---|---|---|"]
for w in sorted(ent_total, key=lambda s: int(s[2:])):
    roles = ", ".join(f"{r} {n}" for r, n in wf_roles[w].most_common())
    st = Counter(o["status"] for o in op_by_wf.get(w, []))
    lines.append(f"| {w} | {ent_total[w]} | {ent_mapped[w]} | {roles} | {len(op_by_wf.get(w, []))} ({st.get('DOCUMENTED',0)}/{st.get('PROPOSED',0)}/{st.get('FUTURE',0)}/{st.get('MISSING',0)}) |")
md = "\n".join(lines)
(REQ_DIR / "_workflow-tables.md").write_text(md, encoding="utf-8")
print(md)
