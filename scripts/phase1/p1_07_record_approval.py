"""One-off: flip Phase 1 generator sources from PROPOSED to APPROVED (owner approval 2026-12-23)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sub(rel: str, pairs: list[tuple[str, str]]) -> None:
    p = ROOT / rel
    t = p.read_text(encoding="utf-8")
    for a, b in pairs:
        if a not in t:
            print("already applied or missing:", rel, a[:50])
            continue
        t = t.replace(a, b)
    p.write_text(t, encoding="utf-8")


sub("scripts/phase1/p1_06_traceability.py", [('"design_status": "PROPOSED"', '"design_status": "APPROVED"')])
sub("scripts/phase1/p1_04_rbac.py", [("Status: `PROPOSED`.", "Status: `APPROVED` (owner approval 2026-12-23).")])
sub("scripts/phase1/p1_05_architecture.py", [
    ("Status of all ADRs: `PROPOSED` until you approve the Phase 1 gate.", "Status of all ADRs: `APPROVED` (owner approval 2026-12-23)."),
    ("PROPOSED (awaiting Phase 1 gate approval)", "APPROVED (owner approval 2026-12-23)")])
sub("scripts/phase1/p1_03_requirements.py", [
    ('"status": "PROPOSED"', '"status": "APPROVED"'),
    ("Status of every requirement: `PROPOSED` until you approve the Phase 1 gate.",
     "Status of every requirement: `APPROVED` (owner approval 2026-12-23; thresholds marked PROPOSED were approved as configurable defaults).")])
sub("scripts/phase1/p1_99_validate.py", [
    ('check("every FR is PROPOSED (none approved or verified)", {r["status"] for r in fr} == {"PROPOSED"})',
     'check("every FR is APPROVED design (none verified)", {r["status"] for r in fr} == {"APPROVED"})'),
    ("Status:** PROPOSED", "Status:** APPROVED"),
    ('is PROPOSED"', 'is APPROVED"')])
