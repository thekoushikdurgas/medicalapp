"""Phase 1 / Step 5: requirements traceability (FR -> screens/routes/ops/NFR/AZ) and reverse route -> FR coverage."""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import REQ_DIR, read_csv, write_csv  # noqa: E402

fr = read_csv(REQ_DIR / "functional-requirements.csv")
man = read_csv(REQ_DIR / "canonical-route-manifest-v1.csv")
az = read_csv(REQ_DIR / "authorization-test-scenarios.csv")
caps = read_csv(REQ_DIR / "role-permission-matrix.csv")

code_to_row: dict[str, dict] = {}
for r in man:
    code_to_row[r["canonical_code"]] = r
    for a in filter(None, r["alias_codes"].split(";")):
        code_to_row[a] = r


def expand(spec: str) -> set[str]:
    """Expand shorthand like 'FR-IAM-01,02..04' or 'FR-DLV-02..07,10,11' into FR ids."""
    out: set[str] = set()
    toks = [t.strip() for t in spec.replace(";", ",").split(",") if t.strip()]
    prefix = None
    for t in toks:
        if t.startswith("FR-"):
            prefix, rest = t.rsplit("-", 1)[0], t.rsplit("-", 1)[1]
        else:
            rest = t
        if prefix is None:
            continue
        if ".." in rest:
            a, b = rest.split("..")
            for n in range(int(a), int(b) + 1):
                out.add(f"{prefix}-{n:02d}")
        else:
            out.add(f"{prefix}-{int(rest):02d}")
    return out


fr_ids = {r["req_id"] for r in fr}
cap_by_fr: dict[str, set[str]] = defaultdict(set)
bad_caps: list[str] = []
for c in caps:
    for f in expand(c["requirements"]):
        if f not in fr_ids:
            bad_caps.append(f"{c['capability_id']}: {f}")
        cap_by_fr[f].add(c["capability_id"])
az_by_fr: dict[str, set[str]] = defaultdict(set)
for a in az:
    for f in expand(a["requirements"]):
        az_by_fr[f].add(a["id"])

route_to_fr: dict[str, set[str]] = defaultdict(set)
rows = []
for r in fr:
    routes = set()
    for s in filter(None, r["screens"].split(";")):
        m = code_to_row[s]
        routes.add(m["route_id"])
        route_to_fr[m["route_id"]].add(r["req_id"])
    ops = [o for o in r["api_operations"].split(";") if o]
    rows.append({
        "req_id": r["req_id"], "workflow": r["workflow"], "title": r["title"],
        "screens": r["screens"], "manifest_route_ids": ";".join(sorted(routes)),
        "api_operations_existing": ";".join(o for o in ops if not o.startswith("NEW:")),
        "api_operations_new": ";".join(o[4:] for o in ops if o.startswith("NEW:")),
        "capabilities": ";".join(sorted(cap_by_fr.get(r["req_id"], []))),
        "authorization_scenarios": ";".join(sorted(az_by_fr.get(r["req_id"], []))),
        "has_acceptance": "Y" if r["acceptance_criteria"] else "N",
        "has_authorization": "Y" if r["authorization"] else "N",
        "has_validation": "Y" if r["validation"] else "N",
        "automated_test": "NOT_WRITTEN", "test_phase": "Phase 3 (API) / 4-5 (UI) / 6 (E2E)",
        "design_status": "APPROVED", "implementation_status": "DOCUMENTED_ONLY", "verification": "NOT_VERIFIED",
    })
write_csv(REQ_DIR / "requirements-traceability.csv", list(rows[0].keys()), rows)

inscope = [m for m in man if m["v1_scope"].upper().startswith("IN")]
uncovered = [m for m in inscope if m["route_id"] not in route_to_fr]
write_csv(REQ_DIR / "route-to-requirement.csv",
          ["route_id", "route", "target_app", "role", "workflow", "canonical_code", "requirements"],
          [{"route_id": m["route_id"], "route": m["route"], "target_app": m["target_app"], "role": m["role"],
            "workflow": m["workflow"], "canonical_code": m["canonical_code"],
            "requirements": ";".join(sorted(route_to_fr.get(m["route_id"], [])))} for m in inscope])
print(f"FRs={len(fr)} in-scope routes={len(inscope)} uncovered={len(uncovered)} bad_capability_refs={len(bad_caps)}")
for b in bad_caps:
    print("BAD", b)
no_az = [r["req_id"] for r in rows if not r["authorization_scenarios"]]
print("FRs without authz scenario:", len(no_az))
