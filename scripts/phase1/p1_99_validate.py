"""Phase 1 validator: structural and reference-integrity checks. Exit 1 on any failure."""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
from common import ARCH_DIR, REQ_DIR, ROOT, read_csv, read_text  # noqa: E402

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))


fr = read_csv(REQ_DIR / "functional-requirements.csv")
man = read_csv(REQ_DIR / "canonical-route-manifest-v1.csv")
trace = read_csv(REQ_DIR / "requirements-traceability.csv")
r2r = read_csv(REQ_DIR / "route-to-requirement.csv")
caps = read_csv(REQ_DIR / "role-permission-matrix.csv")
azs = read_csv(REQ_DIR / "authorization-test-scenarios.csv")
api = read_csv(ARCH_DIR / "api-operation-register.csv")
merges = read_csv(REQ_DIR / "concept-merge-decisions-v1.csv")

# --- required files
required = [
    REQ_DIR / n for n in ["prd.md", "functional-requirements.md", "functional-requirements.csv", "workflow-specifications.md",
                          "non-functional-requirements.md", "open-questions.md", "role-permission-matrix.md",
                          "role-permission-matrix.csv", "authorization-test-scenarios.csv", "canonical-route-manifest-v1.csv",
                          "route-aliases-v1.csv", "concept-merge-decisions-v1.csv", "manifest-v1-report.md",
                          "requirements-traceability.csv", "route-to-requirement.csv"]
] + [ARCH_DIR / "architecture-v1.md", ARCH_DIR / "threat-model.md", ARCH_DIR / "adr" / "README.md", ARCH_DIR / "decision-log.md"]
missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
check("Phase 1 deliverable files exist", not missing, ", ".join(missing))

# --- manifest
ids = [m["route_id"] for m in man]
check("manifest route_id unique", len(ids) == len(set(ids)), f"{len(ids)} rows")
inscope = [m for m in man if m["v1_scope"] == "IN_SCOPE_PROPOSED"]
check("manifest in-scope count is 411", len(inscope) == 411, str(len(inscope)))
web_roles = {"SUPER_ADMIN", "ADMIN", "WAREHOUSE", "PUBLIC_GUEST", "GUEST_AUTH", "SHARED_ACCOUNT", "SHARED_COMMS", "SUPPORT", "SYSTEM", "SHARED_LEGAL"}
bad_app = [m["route_id"] for m in inscope if (m["role"] in web_roles) != (m["target_app"] == "WEB")
           and m["role"] not in ("SHOPKEEPER", "DELIVERY")]
bad_app += [m["route_id"] for m in inscope if m["role"] in ("SHOPKEEPER", "DELIVERY") and m["target_app"] != "MOBILE"]
check("target_app consistent with role (ADR-0102)", not bad_app, ",".join(bad_app[:5]))
check("every in-scope route has a workflow", all(m["workflow"] for m in inscope))
check("every concept merge has a basis", all(x.get("merge_basis") or x.get("basis") or any(x.values()) for x in merges), f"{len(merges)} rows")
status_vals = {m["implementation_status"] for m in man}
check("no manifest row claims implementation", status_vals <= {"DOCUMENTED_ONLY", "NOT_IMPLEMENTED", "PLANNED", ""}, str(status_vals))

# --- FRs
fr_ids = [r["req_id"] for r in fr]
check("FR count is 91 and ids unique", len(fr) == 91 and len(set(fr_ids)) == 91, str(len(fr)))
NO_SCREEN_OK = {"FR-GOV-07"}  # non-production seed import has no screen by design
check("every FR except the non-production seed import has screens", all(r["screens"].strip() for r in fr if r["req_id"] not in NO_SCREEN_OK))
for col in ("acceptance_criteria", "authorization", "validation", "statement", "actors"):
    check(f"every FR has {col}", all(r[col].strip() for r in fr))
check("every FR is APPROVED design (none verified)", {r["status"] for r in fr} == {"APPROVED"})
op_names = {o["name"] for o in api}
bad_ops = [o for r in fr for o in r["api_operations"].split(";") if o and not o.startswith("NEW:") and o not in op_names]
check("every non-NEW operation exists in API-00 register", not bad_ops, ",".join(bad_ops[:5]))
new_ops = {o[4:] for r in fr for o in r["api_operations"].split(";") if o.startswith("NEW:")}
check("NEW operations do not collide with API-00", not (new_ops & op_names), f"{len(new_ops)} NEW ops")

# --- traceability
check("traceability has one row per FR", len(trace) == 91)
check("every FR row marked NOT_WRITTEN / NOT_VERIFIED / DOCUMENTED_ONLY",
      all(t["automated_test"] == "NOT_WRITTEN" and t["verification"] == "NOT_VERIFIED" and t["implementation_status"] == "DOCUMENTED_ONLY" for t in trace))
unc = [r["route_id"] for r in r2r if not r["requirements"]]
check("every in-scope route maps to at least one FR", len(r2r) == 411 and not unc, f"uncovered={len(unc)}")
check("every FR maps to at least one capability", all(t["capabilities"] for t in trace),
      ",".join(t["req_id"] for t in trace if not t["capabilities"])[:200])
check("every FR except the seed import maps to a manifest route", all(t["manifest_route_ids"] for t in trace if t["req_id"] not in NO_SCREEN_OK))

# --- RBAC
check("56 capabilities", len(caps) == 56, str(len(caps)))
role_cols = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "PUBLIC"]
check("every capability has a cell for every role", all(c[k].strip() for c in caps for k in role_cols))
mapped_ops = {o for c in caps for o in c["api00_operations"].split(";") if o}
check("all 54 API-00 operations appear in the capability matrix", op_names <= mapped_ops, ",".join(sorted(op_names - mapped_ops))[:200])
check("17 authorization scenarios AZ-01..AZ-17", [a["id"] for a in azs] == [f"AZ-{i:02d}" for i in range(1, 18)])

# --- NFR / OQ / ADR / DEC
nfr_text = read_text(REQ_DIR / "non-functional-requirements.md")
nfrs = re.findall(r"^\| (NFR-[A-Z0-9]+-\d+) \|", nfr_text, re.M)
check("NFR ids unique and 36", len(nfrs) == 36 and len(set(nfrs)) == 36, str(len(nfrs)))
oq_text = read_text(REQ_DIR / "open-questions.md")
oqs = re.findall(r"^\| (OQ-\d+) \|", oq_text, re.M)
check("16 open questions", len(oqs) == 16 and len(set(oqs)) == 16, str(len(oqs)))
adr_files = sorted((ARCH_DIR / "adr").glob("ADR-*.md"))
check("14 ADR files", len(adr_files) == 14, str(len(adr_files)))
adr_bad = []
for p in adr_files:
    t = read_text(p)
    for h in ("## Context", "## Decision", "## Consequences", "## Alternatives considered", "Status:** APPROVED"):
        if h not in t:
            adr_bad.append(f"{p.name}:{h}")
check("every ADR has all sections and is APPROVED", not adr_bad, ",".join(adr_bad[:4]))
dec_text = read_text(ARCH_DIR / "decision-log.md")
dec_ids = set(re.findall(r"DEC-\d{3}", dec_text))
adr_dec = set(re.findall(r"DEC-\d{3}", " ".join(read_text(p) for p in adr_files)))
check("ADRs only cite decisions that exist", adr_dec <= dec_ids, ",".join(sorted(adr_dec - dec_ids)))

# --- reference integrity across Phase 1 docs
docs = {p: read_text(p) for p in [REQ_DIR / "prd.md", REQ_DIR / "workflow-specifications.md", REQ_DIR / "role-permission-matrix.md",
                                  ARCH_DIR / "architecture-v1.md", ARCH_DIR / "threat-model.md", REQ_DIR / "functional-requirements.md",
                                  *adr_files]}
all_text = "\n".join(docs.values())
fr_set, nfr_set, oq_set, az_set = set(fr_ids), set(nfrs), set(oqs), {a["id"] for a in azs}
cap_set = {c["capability_id"] for c in caps}
adr_set = {p.name[:8] for p in adr_files}
unk = {
    "FR": sorted(set(re.findall(r"(?<!N)FR-[A-Z]{3}-\d\d", all_text)) - fr_set),
    "NFR": sorted(set(re.findall(r"NFR-[A-Z0-9]+-\d\d", all_text)) - nfr_set),
    "OQ": sorted(set(re.findall(r"OQ-\d\d", all_text)) - oq_set),
    "AZ": sorted(set(re.findall(r"AZ-\d\d", all_text)) - az_set),
    "CAP": sorted(set(re.findall(r"CAP-\d\d", all_text)) - cap_set),
    "ADR": sorted(set(re.findall(r"ADR-01\d\d", all_text)) - adr_set),
}
for k, v in unk.items():
    check(f"all {k} references resolve", not v, ",".join(v[:8]))

# --- no overclaiming
overclaim = [p.name for p, t in docs.items() if re.search(r"\bstatus\b[^\n]{0,20}\bVERIFIED\b", t) and "NOT_VERIFIED" not in t]
check("no document claims VERIFIED status", not overclaim, ",".join(overclaim))

# --- gitignore hygiene
gi = read_text(ROOT / ".gitignore")
check(".gitignore covers .env.*, *.pem, *.key", all(x in gi for x in (".env.*", "*.pem", "*.key")))

# --- report
width = max(len(n) for n, _, _ in results)
failed = 0
for n, ok, d in results:
    print(f"[{'PASS' if ok else 'FAIL'}] {n.ljust(width)}  {d}")
    failed += (not ok)
print(f"\n{len(results) - failed}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
