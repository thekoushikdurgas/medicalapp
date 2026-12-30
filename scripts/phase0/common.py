"""Shared helpers for Phase 0 scripts. Read-only against source artefacts."""
from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "docs" / "Pharma B2B Distribution Platform"
SRC_ZIP = ROOT / "docs" / "Pharma B2B Distribution Platform.zip"
CATALOG_HTML = SRC_DIR / "project_catalog_complete_item_index_all_981_items" / "code.html"
DESIGN_MD = SRC_DIR / "pharmacy_fantasy_design_system.md"

AUDIT_DIR = ROOT / "docs" / "source-audit"
REQ_DIR = ROOT / "docs" / "requirements"
ARCH_DIR = ROOT / "docs" / "architecture"


def read_text(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="raise")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_catalog_rows() -> tuple[list[dict], list[dict]]:
    """Return (ROWS, SECTIONS) parsed from the catalogue code.html."""
    txt = read_text(CATALOG_HTML)
    m = re.search(r"const\s+ROWS\s*=\s*(\[.*?\])\s*;\s*\n", txt, re.S)
    s = re.search(r"const\s+SECTIONS\s*=\s*(\[.*?\])\s*;\s*\n", txt, re.S)
    if not m or not s:
        raise RuntimeError("ROWS/SECTIONS not found in catalogue code.html")
    rows = json.loads(m.group(1))
    for r in rows:
        r["title"] = html.unescape(r["title"]).strip()
        r["section"] = html.unescape(r["section"]).strip()
    return rows, json.loads(s.group(1))
