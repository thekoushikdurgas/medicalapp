"""Phase 1 / Step 1: freeze the canonical route/screen manifest v1 from the approved Phase 0 manifest.

Applies the approved decisions mechanically:
  DEC-001 route prefixes (no alias prefixes present in the effective routes: asserted)
  DEC-002 app assignment (WEB vs MOBILE) from role
  DEC-015 canonical code spaces (RS-01..31, DB-01..21 win; aliases kept)
  DEC-016 frames without HTML get visual_evidence = NONE
Merges: (a) entities that share an effective route (automatic), (b) entities listed in CONCEPT_MERGES (curated, PROPOSED).
Route of a merged group: the explicit source route of the highest-priority member (RET area sets > RET summary set > DEL), else the canonical member's proposed route.
Read-only against Phase 0 outputs; writes only docs/requirements/*.
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
from common import REQ_DIR, read_csv, write_csv  # noqa: E402

# canonical code -> aliases that describe the same screen concept (curated; every row is PROPOSED and reviewable)
CONCEPT_MERGES: dict[str, list[str]] = {
    # shopkeeper (RS = design-system canonical; RET-* = route-annotated sets)
    "RS-01": ["RET-01", "RET-CAT-01"], "RS-02": ["RET-02", "SH-01"], "RS-03": ["RET-CAT-02"], "RS-04": ["RET-CAT-03"],
    "RS-05": ["RET-03"], "RS-07": ["RET-CAT-05", "RET-CAT-06"], "RS-09": ["RET-04", "RET-ORD-01"], "RS-11": ["RET-ORD-02"],
    "RS-12": ["RET-ORD-06"], "RS-13": ["RET-ORD-03"], "RS-14": ["RET-ORD-07"], "RS-15": ["RET-05", "RET-ORD-08"],
    "RS-16": ["RET-06", "RET-ORD-10"], "RS-17": ["RS-18", "RET-ORD-11"], "RS-20": ["RET-FIN-01"],
    "RS-21": ["RS-22", "RET-FIN-02", "RET-08", "RET-ORD-12"], "RS-23": ["RET-FIN-04"], "RS-25": ["RET-FIN-09"],
    "RS-26": ["RET-07", "RET-FIN-07"], "RS-27": ["RET-FIN-08"], "RS-28": ["RET-ACC-07"], "RS-29": ["RET-ACC-08"],
    "RS-30": ["RET-ACC-09"], "RS-31": ["RET-ACC-02"], "RET-ACC-06": ["RET-09"], "RET-ACC-01": ["RET-10"],
    "RS-NEW-01": ["RET-OB-07"], "RS-NEW-02": ["RET-OB-09"], "RS-NEW-03": ["RET-CAT-07"], "RS-NEW-04": ["RET-ORD-14"],
    "RS-NEW-05": ["RET-ACC-11"],
    # public legal pages duplicated in the shared-legal family
    "PUB-19": ["LEG-01"], "PUB-20": ["LEG-02"],
    # delivery (DB = design-system canonical; DEL-* = route-annotated set)
    "DB-01": ["DEL-04"], "DB-02": ["DEL-06"], "DB-03": ["DEL-14"], "DB-04": ["DEL-17"], "DB-06": ["DEL-16"], "DB-07": ["DEL-15"],
    "DB-09": ["DEL-18"], "DB-10": ["DEL-19"], "DB-12": ["DEL-21"], "DB-13": ["DEL-23"], "DB-14": ["DEL-22"], "DB-15": ["DEL-25"],
    "DB-16": ["DEL-24"], "DB-19": ["DEL-27"], "DB-20": ["DEL-09", "DEL-28", "DB-NEW-02"], "DB-21": ["DEL-11"],
    "DB-NEW-01": ["DEL-31"], "DB-NEW-03": ["DEL-29"], "DB-NEW-04": ["DEL-30"],
}
# obvious mis-tags found while reading titles (Phase 0 tags are heuristic); each is reviewable
WORKFLOW_OVERRIDES = {
    "DB-04": "WF6", "DB-08": "WF6", "DB-11": "WF6", "DEL-20": "WF6", "WH-26": "WF4", "OA-55": "WF8", "SA-67": "WF8",
}
ROUTE_PRIORITY = ["RET-ORD", "RET-FIN", "RET-ACC", "RET-CAT", "RET-OB", "DEL", "RET"]
APP_BY_ROLE = {
    "SUPER_ADMIN": "WEB", "ADMIN": "WEB", "WAREHOUSE": "WEB", "PUBLIC_GUEST": "WEB", "GUEST_AUTH": "WEB",
    "SHARED_ACCOUNT": "WEB", "SHARED_COMMS": "WEB", "SUPPORT": "WEB", "SYSTEM": "WEB", "SHARED_LEGAL": "WEB",
    "SHOPKEEPER": "MOBILE", "DELIVERY": "MOBILE",
}
OUT_OF_SCOPE = {"PUB-KC": "Medicine Knowledge & Research Center: V1 forbids clinical recommendations; trade information needs verified source governance (v1-domain-workflows.md)"}
FAM = re.compile(r"^([A-Za-z]+(?:-[A-Za-z]+)*?)(?=-\d|$)")


def family(code: str) -> str:
    return FAM.match(code).group(1)


rows = read_csv(REQ_DIR / "canonical-route-manifest.csv")
ents = [r for r in rows if r["entity_class"] in ("SCREEN", "WORKSPACE_HUB")]
non_route = [r for r in rows if r["entity_class"] not in ("SCREEN", "WORKSPACE_HUB")]
by_code = {e["screen_code"]: e for e in ents}
assert len(by_code) == len(ents) == 487, (len(by_code), len(ents))
eff = lambda e: e["source_route_explicit"] or e["proposed_route"]  # noqa: E731
assert not [e for e in ents if re.match(r"/(chemist|shopkeeper|rider|ops)(/|$)", eff(e))], "alias prefix present"

# ---- union-find over screen codes
parent = {c: c for c in by_code}


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    parent[find(a)] = find(b)


basis: dict[str, set[str]] = defaultdict(set)
route_groups = defaultdict(list)
for e in ents:
    route_groups[eff(e)].append(e["screen_code"])
for route, codes in route_groups.items():
    for c in codes[1:]:
        union(codes[0], c)
        basis[c].add("AUTO_SAME_ROUTE"); basis[codes[0]].add("AUTO_SAME_ROUTE")
for canon, aliases in CONCEPT_MERGES.items():
    assert canon in by_code, canon
    for a in aliases:
        assert a in by_code, a
        union(canon, a)
        basis[a].add("CONCEPT_MERGE"); basis[canon].add("CONCEPT_MERGE")

groups: dict[str, list[dict]] = defaultdict(list)
for e in ents:
    groups[find(e["screen_code"])].append(e)


def canon_rank(e):
    c = e["screen_code"]
    if re.fullmatch(r"(RS|DB)-\d\d", c):
        return (0, c)
    if re.fullmatch(r"(RS|DB)-NEW-\d\d", c):
        return (1, c)
    return (2, 1 if "-NEW-" in c else 0, c)


def route_of_group(members: list[dict], canon: dict) -> tuple[str, str]:
    explicit = [m for m in members if m["source_route_explicit"]]
    if explicit:
        explicit.sort(key=lambda m: (ROUTE_PRIORITY.index(family(m["screen_code"])) if family(m["screen_code"]) in ROUTE_PRIORITY else 99, m["screen_code"]))
        return explicit[0]["source_route_explicit"], "SOURCE_EXPLICIT"
    return canon["proposed_route"], "PROPOSED"


out, aliases_out, merges_out = [], [], []
for gid, members in groups.items():
    members.sort(key=canon_rank)
    canon = members[0]
    route, rstatus = route_of_group(members, canon)
    others = members[1:]
    roles = Counter(m["role"] for m in members)
    role = canon["role"]
    app = APP_BY_ROLE[role]
    scope, reason = "IN_SCOPE_PROPOSED", ""
    if canon["entity_class"] == "WORKSPACE_HUB":
        scope, reason = "CONTEXT_ONLY", "workspace hub board: used for requirements context, not implemented as a route"
    if any(m["screen_code"] in OUT_OF_SCOPE for m in members):
        scope, reason = "OUT_OF_SCOPE_PENDING_REVIEW", OUT_OF_SCOPE[[m["screen_code"] for m in members if m["screen_code"] in OUT_OF_SCOPE][0]]
    variants = sorted({v for m in members for v in m["variants_present"].split("+")})
    has_html = any(m["source_folders"] for m in members)
    missing = any(m["folder_missing_in_extract"].lower() == "true" for m in members)
    evidence = "NONE" if not has_html else ("PARTIAL" if missing else "HTML")
    mb = sorted(set().union(*[basis[m["screen_code"]] for m in members])) if len(members) > 1 else []
    out.append({
        "route_id": "", "route": route, "route_status": rstatus, "target_app": app, "role": role, "workflow": WORKFLOW_OVERRIDES.get(canon["screen_code"], canon["workflow"].split("_")[0]),
        "workflow_basis": "OVERRIDE" if canon["screen_code"] in WORKFLOW_OVERRIDES else "HEURISTIC",
        "canonical_code": canon["screen_code"], "canonical_entity_id": canon["entity_id"], "title": canon["title"],
        "alias_codes": ";".join(m["screen_code"] for m in others), "alias_entity_ids": ";".join(m["entity_id"] for m in others),
        "merge_basis": "+".join(mb) if mb else "NONE", "variants_present": "+".join(variants), "visual_evidence": evidence,
        "v1_scope": scope, "scope_reason": reason, "impl_phase": "P4" if app == "WEB" else "P5",
        "implementation_status": "DOCUMENTED_ONLY", "manifest_status": "FROZEN_PENDING_PHASE1_APPROVAL",
    })
    for m in others:
        if eff(m) != route:
            aliases_out.append({"alias_route": eff(m), "canonical_route": route, "canonical_code": canon["screen_code"], "alias_code": m["screen_code"], "treatment": "REDIRECT_OR_NOT_BUILT"})
        merges_out.append({"canonical_code": canon["screen_code"], "alias_code": m["screen_code"], "alias_title": m["title"], "canonical_title": canon["title"],
                           "basis": "+".join(sorted(basis[m["screen_code"]])), "alias_route": eff(m), "canonical_route": route,
                           "role_equal": str(m["role"] == role), "review": "PROPOSED_NEEDS_OWNER_REVIEW" if "CONCEPT_MERGE" in basis[m["screen_code"]] else "AUTO"})

order = {"SUPER_ADMIN": 0, "ADMIN": 1, "WAREHOUSE": 2, "SHOPKEEPER": 3, "DELIVERY": 4}
out.sort(key=lambda r: (r["target_app"], order.get(r["role"], 9), r["role"], r["route"]))
for i, r in enumerate(out, 1):
    r["route_id"] = f"R-{i:04d}"
cols = list(out[0].keys())
write_csv(REQ_DIR / "canonical-route-manifest-v1.csv", cols, out)
write_csv(REQ_DIR / "route-aliases-v1.csv", list(aliases_out[0].keys()), sorted(aliases_out, key=lambda r: r["canonical_route"]))
write_csv(REQ_DIR / "concept-merge-decisions-v1.csv", list(merges_out[0].keys()), sorted(merges_out, key=lambda r: (r["canonical_code"], r["alias_code"])))
nr_cols = ["entity_id", "screen_code", "entity_class", "title", "catalogue_section", "cat_ids_desktop", "implementation_status"]
write_csv(REQ_DIR / "non-route-artifacts-v1.csv", nr_cols, [{c: r[c] for c in nr_cols} for r in non_route])

# ---- sanity
assert len({r["route"] for r in out if r["v1_scope"] != "CONTEXT_ONLY"}) == len([r for r in out if r["v1_scope"] != "CONTEXT_ONLY"]), "route not unique"
absorbed = sum(len(r["alias_codes"].split(";")) for r in out if r["alias_codes"])
assert len(out) + absorbed == 487
print("manifest v1 rows:", len(out), "absorbed aliases:", absorbed)
print(Counter(r["target_app"] for r in out), Counter(r["v1_scope"] for r in out), Counter(r["visual_evidence"] for r in out))
