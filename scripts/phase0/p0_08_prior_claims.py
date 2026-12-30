"""Phase 0 / Step 8: recompute route-count claims from docs/1 (read-only)."""
from __future__ import annotations

import json
import re

from common import ROOT, AUDIT_DIR

D1 = ROOT / "docs" / "1" / "docs"
spec = (D1 / "pages_stich" / "pharmacy_fantasy_complete_pages_specification_pages.md").read_text(encoding="utf-8", errors="replace")
fin = next((D1 / "v1").glob("finalize-*.md")).read_text(encoding="utf-8", errors="replace")
pages = (D1 / "reference" / "pages.md").read_text(encoding="utf-8", errors="replace")

ROUTE = re.compile(r"`(/[A-Za-z0-9_\-\[\]/\.:{}]*)`")


def routes(text: str) -> set[str]:
    return {m.group(1) for m in ROUTE.finditer(text) if len(m.group(1)) > 1 or m.group(1) == "/"}


out = {
    "spec_distinct_backtick_routes": len(routes(spec)),
    "spec_lines": spec.count("\n"),
    "spec_mentions_116": len(re.findall(r"\b116\b", spec)),
    "spec_mentions_24_drawers": len(re.findall(r"\b24\b[^\n]{0,20}(drawer|dialog)", spec, re.I)),
    "finalize_distinct_backtick_routes": len(routes(fin)),
    "finalize_mentions_260": len(re.findall(r"~?\b260\b", fin)),
    "pages_md_distinct_backtick_routes": len(routes(pages)),
}
spec_ids = set(re.findall(r"\b(?:PUB|AUTH|COM|ACC|SUP|LEG|SYS|SA|OA|WH|DB|RS)-\d{1,3}\b", spec))
out["spec_distinct_screen_ids"] = len(spec_ids)
(AUDIT_DIR / "_prior-claims-facts.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
