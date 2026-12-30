"""Phase 0 / Step 5c: how many canonical screen entities have a documented API/table mapping anywhere in the source."""
from __future__ import annotations

import json

from common import ARCH_DIR, REQ_DIR, read_csv

man = [e for e in read_csv(REQ_DIR / "canonical-route-manifest.csv") if e["entity_class"] in ("SCREEN", "WORKSPACE_HUB")]
mat = read_csv(ARCH_DIR / "screen-data-api-db-matrix.csv")
codes_api00 = {r["screen_code"] for r in mat if r["source"].startswith("api_00")}
codes_suite = {r["screen_code"] for r in mat if not r["source"].startswith("api_00")}
ent_codes = {e["screen_code"] for e in man}
res = {
    "screen_entities": len(ent_codes),
    "entities_mapped_by_api00": len(ent_codes & codes_api00),
    "entities_mapped_by_suites": len(ent_codes & codes_suite),
    "entities_mapped_any": len(ent_codes & (codes_api00 | codes_suite)),
    "api00_screen_codes_not_in_manifest": sorted(codes_api00 - ent_codes),
    "suite_codes_not_in_manifest_count": len(codes_suite - ent_codes),
}
(ARCH_DIR / "_matrix-coverage.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
