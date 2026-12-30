"""Phase 1 / Step 0: record the user's Phase 0 approval in the decision log (status column only)."""
from __future__ import annotations

from pathlib import Path

LOG = Path(__file__).resolve().parents[2] / "docs" / "architecture" / "decision-log.md"
STAMP = "APPROVED 2026-12-23 (as recommended)"
SPECIAL = {
    "DEC-002": "APPROVED 2026-12-23 (as recommended). Phase 1 resolution: Next.js web = public, auth, SUPER_ADMIN, ADMIN, WAREHOUSE and shared account/comms/support/legal/system; Expo = SHOPKEEPER and DELIVERY; no web fallback for those two roles in V1 (ADR-0102)",
    "DEC-021": "APPROVED 2026-12-23 (as recommended). Phase 1 assumes the current scaffold (health only) as baseline and does not reuse `docs/1`; Phase 2 confirms (ADR-0109)",
    "DEC-022": "APPROVED 2026-12-23: `.gitignore` rules added; key rotation remains the owner's action",
}
out = []
for line in LOG.read_text(encoding="utf-8").splitlines():
    if line.startswith("| DEC-"):
        cells = line.split(" | ")
        # ID | Topic | Contradiction | Recommendation | Status | Blocks  (cells[0] keeps the leading "| ")
        did = cells[0].strip("| ").strip()
        status = cells[4]
        if status.startswith(("OPEN", "PROPOSED")):
            cells[4] = SPECIAL.get(did, f"{STAMP}; was {status.split(' ')[0]}")
        line = " | ".join(cells)
    out.append(line)
text = "\n".join(out) + "\n"
text = text.replace("Status values: `OPEN`", "Status values: `APPROVED` (user decision recorded; Phase 1 approval of the Phase 0 manifest given on 2026-12-23), `OPEN`")
text = text.replace("## Approval requested before Phase 1", "## Approval record\n\nOn 2026-12-23 the owner approved the Phase 0 manifest, accepted every Phase 0 recommendation, approved workflow groups WF0/WF9/WF10/WF11, and approved the `.gitignore` change. Rows marked APPROVED are binding inputs to Phase 1. Original request text follows.")
LOG.write_text(text, encoding="utf-8")
print("updated", sum(1 for l in out if "APPROVED 2026" in l), "rows")
