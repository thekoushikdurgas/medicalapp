"""Phase 0 / Step 3a: harvest route-like path strings that actually appear in the source HTML.

Output: docs/source-audit/_route-strings.json  {folder: [route, ...]}  plus global counters.
Only strings found in the source are recorded; nothing is invented.
"""
from __future__ import annotations

import json
import re
from collections import Counter

from common import AUDIT_DIR, SRC_DIR, read_text

# a quoted or backticked absolute path with >=2 segments, or a known first-segment single path
ROUTE = re.compile(r"""(?<![A-Za-z0-9_:/.\-])(/(?:retail|chemist|shopkeeper|warehouse|admin|super-admin|delivery|rider|public|auth|account|support|api|graphql|ops|sa|oa|wh|db|rs)(?:/[A-Za-z0-9_\[\]:{}\-]+)*)""")
FIRST_SEGS = ("retail", "chemist", "shopkeeper", "warehouse", "admin", "super-admin", "delivery", "rider", "public", "auth", "account", "support", "api", "graphql", "ops")


def main() -> None:
    per_folder: dict[str, list[str]] = {}
    seg_counter: Counter = Counter()
    route_counter: Counter = Counter()
    for d in sorted(p for p in SRC_DIR.iterdir() if p.is_dir()):
        f = d / "code.html"
        if not f.is_file():
            continue
        txt = read_text(f)
        found = set()
        for m in ROUTE.finditer(txt):
            r = m.group(1).rstrip("/")
            seg = r.split("/")[1] if "/" in r[1:] or len(r) > 1 else r[1:]
            if seg not in FIRST_SEGS:
                continue
            if r.startswith(("/api/v", "/api/")) and "graphql" not in r and r.count("/") < 2:
                continue
            found.add(r)
        if found:
            per_folder[d.name] = sorted(found)
            for r in found:
                route_counter[r] += 1
                seg_counter[r.split("/")[1]] += 1
    out = {
        "folders_with_routes": len(per_folder),
        "first_segment_counts_by_folder": dict(seg_counter.most_common()),
        "distinct_routes": len(route_counter),
        "top_routes": route_counter.most_common(60),
        "per_folder": per_folder,
    }
    (AUDIT_DIR / "_route-strings.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "per_folder"}, indent=1)[:5000])


if __name__ == "__main__":
    main()
