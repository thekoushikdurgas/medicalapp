"""Phase 0 / Step 6b: component families named in the design-system markdown, and design-md role navigation ranges."""
from __future__ import annotations

import json
import re

from common import AUDIT_DIR, DESIGN_MD, read_text

md = read_text(DESIGN_MD)
sec = md.split("## Components", 1)[1].split("## Interaction Patterns", 1)[0]
fams = re.findall(r"^- \*\*([^*]+)\*\* → `@components/([a-z0-9-]+)\.html` — (.+)$", sec, re.M)
comps = {name: re.findall(r"`([a-z0-9-]+)`", names) for name, _, names in fams}
nav = re.findall(r"^\d\. \*\*([^*]+)\*\* \(`([A-Z]+-\d+)`–`([A-Z]+-\d+)`\)", md, re.M)
out = {
    "families": len(fams),
    "named_components": sum(len(v) for v in comps.values()),
    "per_family": {k: len(v) for k, v in comps.items()},
    "component_files_referenced": [f"components/{f}.html" for _, f, _ in fams],
    "component_files_present_in_archive": [],  # no components/ directory exists in the archive
    "nav_ranges": nav,
}
(AUDIT_DIR / "_design-components.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "component_files_referenced"}, indent=1))
