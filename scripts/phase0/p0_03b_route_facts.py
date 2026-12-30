"""Phase 0 / Step 3b: derive route-prefix drift facts from harvested route strings + manifest."""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from common import AUDIT_DIR, REQ_DIR, read_csv

rs = json.loads((AUDIT_DIR / "_route-strings.json").read_text(encoding="utf-8"))["per_folder"]
man = read_csv(REQ_DIR / "canonical-route-manifest.csv")

allr: dict[str, set] = defaultdict(set)
for folder, routes in rs.items():
    for r in routes:
        if r != "/graphql":
            allr[r.split("/")[1]].add(r)
distinct = {r for v in allr.values() for r in v}
ia = set(rs.get("pharmacy_fantasy_global_navigation_information_architecture_map", []))
explicit = {e["source_route_explicit"] for e in man if e["source_route_explicit"]}
pwa = set(rs.get("ret_pwa_chemist_shopkeeper_complete_pwa_21_modules", []))
db_trace = {r for r in rs.get("db_00_database_erd_traceability_hub", [])}

facts = {
    "distinct_route_strings_excluding_graphql": len(distinct),
    "distinct_by_first_segment": {k: len(v) for k, v in sorted(allr.items(), key=lambda kv: -len(kv[1]))},
    "ia_map_routes": len(ia),
    "explicit_title_routes_distinct": len(explicit),
    "explicit_title_routes_in_ia_map": len(explicit & ia),
    "chemist_prefix_routes": len(allr.get("chemist", [])),
    "retail_prefix_routes": len(allr.get("retail", [])),
    "shopkeeper_prefix_routes": sorted(allr.get("shopkeeper", [])),
    "rider_prefix_routes": sorted(allr.get("rider", [])),
    "ops_prefix_routes": sorted(allr.get("ops", [])),
    "retail_vs_chemist_same_suffix": sorted(
        {r.split("/", 2)[2] for r in allr.get("retail", []) if len(r.split("/")) > 2}
        & {r.split("/", 2)[2] for r in allr.get("chemist", []) if len(r.split("/")) > 2}
    ),
    "api_rest_paths": sorted(allr.get("api", [])),
    "folders_with_route_strings_excluding_graphql": sum(1 for v in rs.values() if any(r != "/graphql" for r in v)),
}
(REQ_DIR / "_route-facts.json").write_text(json.dumps(facts, indent=1), encoding="utf-8")
print(json.dumps(facts, indent=1))
