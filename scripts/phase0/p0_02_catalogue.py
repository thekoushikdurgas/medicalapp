"""Phase 0 / Step 2: parse the 981-item catalogue and reconcile it to extracted folders.

Writes docs/source-audit/catalogue-981-register.csv and docs/source-audit/_catalogue-summary.json.
"""
from __future__ import annotations

import json
import re
from collections import Counter

from common import AUDIT_DIR, SRC_DIR, load_catalog_rows, read_csv, read_text, write_csv, CATALOG_HTML

CODE_RE = re.compile(r"^(?:Mobile\s+)?([A-Za-z]{1,4}[-_]\d{1,3}[A-Za-z]?)\b")


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main() -> None:
    rows, sections = load_catalog_rows()
    reg = {r["folder"]: r for r in read_csv(AUDIT_DIR / "html-file-register.csv")}
    folder_norm = {norm(f): f for f in reg}
    folder_norm[norm("projectchecklistsandgapsboard.html")] = "projectchecklistsandgapsboard.html"
    used: Counter = Counter()

    out: list[dict] = []
    for r in rows:
        cat_id = f"CAT-{r['n']:04d}"
        kind = {"screen": "screen", "html": "html_board", "text": "section_header", "design_system": "design_system_md"}[r["type"]]
        folder = ""
        method = ""
        if kind in ("screen", "html_board"):
            k = norm(r["title"])
            if k in folder_norm:
                folder, method = folder_norm[k], "title_eq_folder"
            elif kind == "html_board":
                # row 13 stores the sourceURI as title; folder is the lowercased file name
                k2 = norm(r["sourceURI"].split("/")[-1])
                if k2 in folder_norm:
                    folder, method = folder_norm[k2], "sourceuri_basename_eq_folder"
            if not folder:
                method = "NO_FOLDER"
            if folder:
                used[folder] += 1
        elif kind == "design_system_md":
            folder = "pharmacy_fantasy_design_system.md"
            method = "root_md_file" if (SRC_DIR / folder).is_file() else "MISSING_MD"
        else:
            method = "header_only"
        m = CODE_RE.match(r["title"])
        code = m.group(1).upper().replace("_", "-") if m else ""
        is_mobile_title = r["title"].startswith("Mobile ")
        out.append(
            {
                "cat_id": cat_id,
                "n": r["n"],
                "section": r["section"],
                "title": r["title"],
                "node_type": r["type"],
                "kind": kind,
                "device": r["device"],
                "w": r["w"],
                "h": r["h"],
                "x": r["x"],
                "y": r["y"],
                "source_uri": r["sourceURI"],
                "node_id": r["nodeId"],
                "screen_code": code,
                "mobile_title_prefix": str(is_mobile_title).lower(),
                "matched_folder": folder,
                "match_method": method,
                "folder_has_screen_png": reg.get(folder, {}).get("has_screen_png", "") if folder in reg else "",
                "folder_html_bytes": reg.get(folder, {}).get("bytes", "") if folder in reg else "",
            }
        )

    fieldnames = list(out[0].keys())
    write_csv(AUDIT_DIR / "catalogue-981-register.csv", fieldnames, out)

    # ---- reconciliation facts ----
    cat_txt = read_text(CATALOG_HTML)
    kpi = {}
    for key in ("981", "914", "378", "536", "55", "12"):
        kpi[key] = bool(re.search(rf">\s*{key}\s*<", cat_txt))
    folders_unreferenced = sorted(set(reg) - set(used))
    multi = sorted(f for f, c in used.items() if c > 1)
    no_folder = [o for o in out if o["match_method"] == "NO_FOLDER"]
    sec_header_claims = {}
    for o in out:
        if o["kind"] == "section_header":
            m = re.search(r"\((\d+) items\)", o["title"])
            sec_header_claims[o["section"]] = int(m.group(1)) if m else None
    sec_counts = Counter(o["section"] for o in out)
    sec_check = {
        s: {"rows_incl_header": sec_counts[s], "header_claims_items": sec_header_claims.get(s), "consistent": sec_header_claims.get(s) == sec_counts[s] - 1}
        for s in sec_counts
    }
    summary = {
        "rows": len(out),
        "rows_by_kind": dict(Counter(o["kind"] for o in out)),
        "rows_by_device": dict(Counter(o["device"] for o in out)),
        "rows_by_section": dict(sec_counts),
        "sections_array_counts": {s["name"]: s["count"] for s in sections},
        "section_header_vs_rows": sec_check,
        "cat_ids_unique": len({o["cat_id"] for o in out}) == len(out),
        "n_contiguous_1_to_981": [o["n"] for o in out] == list(range(1, len(out) + 1)),
        "kpi_numbers_present_in_html": kpi,
        "rows_with_folder": sum(1 for o in out if o["matched_folder"] and o["kind"] in ("screen", "html_board")),
        "rows_without_folder": [{"cat_id": o["cat_id"], "title": o["title"], "uri": o["source_uri"]} for o in no_folder],
        "folders_not_referenced_by_catalogue": folders_unreferenced,
        "folders_referenced_more_than_once": multi,
        "folder_count": len(reg),
        "match_methods": dict(Counter(o["match_method"] for o in out)),
        "duplicate_titles": {t: c for t, c in Counter(o["title"] for o in out).items() if c > 1},
        "duplicate_source_uris": {t: c for t, c in Counter(o["source_uri"] for o in out).items() if c > 1},
        "screen_rows_without_code": sum(1 for o in out if o["kind"] == "screen" and not o["screen_code"]),
    }
    (AUDIT_DIR / "_catalogue-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
