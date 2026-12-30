"""Phase 1 / Step 4: render ADRs into docs/architecture/adr/ and an ADR index."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARCH_DIR  # noqa: E402
from adr_data import ADRS  # noqa: E402

out = ARCH_DIR / "adr"
out.mkdir(parents=True, exist_ok=True)
index = ["# Architecture decision records (Phase 1)", "",
         "Status of all ADRs: `APPROVED` (owner approval 2026-12-23). Numbering `01xx` avoids clashing with the unverified earlier set in `pharmacy-fantasy/docs/architecture/decisions/` (ADR-0001..0014), which was used only as input.", "",
         "| ADR | Title | Decisions recorded |", "|---|---|---|"]
for a in ADRS:
    name = f"{a['id']}-{a['slug']}.md"
    L = [f"# {a['id']}: {a['title']}", "", "- **Status:** APPROVED (owner approval 2026-12-23)",
         f"- **Records:** {a['decisions']}", "", "## Context", "", a["context"], "", "## Decision", ""]
    L += [f"{i}. {d}" for i, d in enumerate(a["decision"], 1)]
    L += ["", "## Consequences", ""] + [f"- {c}" for c in a["consequences"]]
    L += ["", "## Alternatives considered", ""] + [f"- {c}" for c in a["alternatives"]]
    (out / name).write_text("\n".join(L) + "\n", encoding="utf-8")
    index.append(f"| [{a['id']}]({name}) | {a['title']} | {a['decisions']} |")
(out / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
print(len(ADRS), "ADRs written")
