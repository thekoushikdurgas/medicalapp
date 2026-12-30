"""Phase 0 / Step 1: source inventory, ZIP-vs-extracted integrity, per-HTML register.

Read-only against the source. Writes:
  docs/source-audit/html-file-register.csv
  docs/source-audit/_inventory-summary.json   (machine-readable facts used by later steps)
"""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
import zlib
from collections import Counter
from pathlib import Path

from common import AUDIT_DIR, ROOT, SRC_DIR, SRC_ZIP, read_text, write_csv

TW_UTIL = re.compile(
    r"\b(?:bg-(?:slate|emerald|blue|red|amber|gray|white|zinc)-\d+|text-(?:xs|sm|base|lg|xl|2xl|slate-\d+|emerald-\d+)|"
    r"px-\d+|py-\d+|rounded-(?:md|lg|xl|full)|flex-col|items-center|justify-between|grid-cols-\d+)\b"
)
CSS_VAR_DEF = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:")
FONT_FAMILY = re.compile(r"fonts\.googleapis\.com/css2\?([^\"'>]+)")
EXT_HOST = re.compile(r"(?:src|href)=[\"'](https?://[^/\"']+)", re.I)
BENGALI = re.compile(r"[\u0980-\u09FF]")
HANDLERS = re.compile(r"\son(?:click|submit|input|change)\s*=", re.I)
RUPEE = re.compile(r"₹")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    # ---------- extracted tree ----------
    all_files = [p for p in SRC_DIR.rglob("*") if p.is_file()]
    top_dirs = sorted(p for p in SRC_DIR.iterdir() if p.is_dir())
    top_files = sorted(p for p in SRC_DIR.iterdir() if p.is_file())
    ext_counter = Counter(p.suffix.lower() for p in all_files)

    folder_has_code = {d.name: (d / "code.html").is_file() for d in top_dirs}
    folder_has_png = {d.name: (d / "screen.png").is_file() for d in top_dirs}
    nested_extra = [
        p.relative_to(SRC_DIR).as_posix()
        for p in all_files
        if p.parent != SRC_DIR and p.name not in ("code.html", "screen.png")
    ]

    # ---------- zip vs extracted ----------
    zinfo: dict = {"present": SRC_ZIP.exists()}
    if SRC_ZIP.exists():
        with zipfile.ZipFile(SRC_ZIP) as z:
            infos = [i for i in z.infolist() if not i.is_dir()]
            dir_entries = [i for i in z.infolist() if i.is_dir()]
            prefixes = {i.filename.split("/", 1)[0] for i in infos}
            prefix = sorted(prefixes)[0] if len(prefixes) == 1 else None
            zmap = {}
            for i in infos:
                rel = i.filename.split("/", 1)[1] if prefix else i.filename
                zmap[rel] = (i.file_size, i.CRC)
        disk_map = {}
        for p in all_files:
            rel = p.relative_to(SRC_DIR).as_posix()
            data = p.read_bytes()
            disk_map[rel] = (len(data), zlib.crc32(data) & 0xFFFFFFFF)
        only_zip = sorted(set(zmap) - set(disk_map))
        only_disk = sorted(set(disk_map) - set(zmap))
        mismatch = sorted(k for k in set(zmap) & set(disk_map) if zmap[k] != disk_map[k])
        zinfo.update(
            {
                "zip_bytes": SRC_ZIP.stat().st_size,
                "zip_root_prefixes": sorted(prefixes),
                "zip_file_entries": len(infos),
                "zip_dir_entries": len(dir_entries),
                "extracted_file_count": len(disk_map),
                "files_only_in_zip": only_zip[:50],
                "files_only_in_zip_count": len(only_zip),
                "files_only_on_disk": only_disk[:50],
                "files_only_on_disk_count": len(only_disk),
                "size_or_crc_mismatch": mismatch[:50],
                "size_or_crc_mismatch_count": len(mismatch),
                "identical": not only_zip and not only_disk and not mismatch,
            }
        )

    # ---------- per-HTML register ----------
    rows: list[dict] = []
    hash_groups: dict[str, list[str]] = {}
    ext_host_counter: Counter = Counter()
    font_counter: Counter = Counter()
    for d in top_dirs:
        p = d / "code.html"
        if not p.is_file():
            continue
        raw = p.read_bytes()
        txt = raw.decode("utf-8", errors="replace")
        low = txt.lower()
        title_m = re.search(r"<title>(.*?)</title>", txt[:6000], re.S | re.I)
        title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
        tw_cdn = "cdn.tailwindcss.com" in low
        tw_cfg = "tailwind.config" in low
        tw_hits = len(TW_UTIL.findall(txt))
        vars_def = {v for v in CSS_VAR_DEF.findall(txt) if not v.startswith("--tw-")}
        fonts = sorted({f for m in FONT_FAMILY.findall(txt) for f in re.findall(r"family=([A-Za-z+]+)", m)})
        for f in fonts:
            font_counter[f.replace("+", " ")] += 1
        hosts = sorted({h for h in EXT_HOST.findall(txt)})
        for h in hosts:
            ext_host_counter[h] += 1
        norm = re.sub(r"\s+", " ", txt).strip()
        h = sha256_bytes(norm.encode("utf-8"))
        hash_groups.setdefault(h, []).append(d.name)
        rows.append(
            {
                "folder": d.name,
                "code_html_path": f"docs/Pharma B2B Distribution Platform/{d.name}/code.html",
                "has_screen_png": str(folder_has_png[d.name]).lower(),
                "bytes": len(raw),
                "lines": txt.count("\n") + 1,
                "title": title,
                "sha256_normalized": h,
                "tailwind_cdn": str(tw_cdn).lower(),
                "tailwind_config_inline": str(tw_cfg).lower(),
                "tailwind_utility_hits": tw_hits,
                "root_css_var_count": len(vars_def),
                "fonts": ";".join(fonts),
                "has_dark_hook": str(
                    ('data-theme="dark"' in txt) or ("html.dark" in txt) or (".dark " in txt) or ("prefers-color-scheme: dark" in txt)
                ).lower(),
                "has_bengali": str(bool(BENGALI.search(txt)) or "noto+sans+bengali" in low).lower(),
                "has_media_query": str("@media" in txt).lower(),
                "has_print_media": str("@media print" in low).lower(),
                "table_count": low.count("<table"),
                "form_count": low.count("<form"),
                "dialog_or_modal_hits": low.count("<dialog") + low.count('role="dialog"') + low.count("modal"),
                "drawer_hits": low.count("drawer"),
                "svg_count": low.count("<svg"),
                "canvas_count": low.count("<canvas"),
                "script_tags": low.count("<script"),
                "inline_handlers": len(HANDLERS.findall(txt)),
                "rupee_literal_count": len(RUPEE.findall(txt)),
                "external_hosts": ";".join(hosts),
            }
        )

    dup_groups = {k: v for k, v in hash_groups.items() if len(v) > 1}
    fieldnames = list(rows[0].keys())
    write_csv(AUDIT_DIR / "html-file-register.csv", fieldnames, rows)

    summary = {
        "source_dir": "docs/Pharma B2B Distribution Platform",
        "top_level_directories": len(top_dirs),
        "top_level_files": [p.name for p in top_files],
        "total_files": len(all_files),
        "extension_counts": dict(ext_counter),
        "folders_with_code_html": sum(folder_has_code.values()),
        "folders_with_screen_png": sum(folder_has_png.values()),
        "folders_without_screen_png": [n for n, v in folder_has_png.items() if not v],
        "folders_without_code_html": [n for n, v in folder_has_code.items() if not v],
        "nested_extra_files": nested_extra,
        "html_files_in_register": len(rows),
        "tailwind_cdn_files": sum(r["tailwind_cdn"] == "true" for r in rows),
        "tailwind_config_inline_files": sum(r["tailwind_config_inline"] == "true" for r in rows),
        "tailwind_utility_class_files": sum(r["tailwind_utility_hits"] > 0 for r in rows),
        "no_tailwind_signal_files": sum(
            r["tailwind_cdn"] == "false" and r["tailwind_config_inline"] == "false" and r["tailwind_utility_hits"] == 0
            for r in rows
        ),
        "dark_hook_files": sum(r["has_dark_hook"] == "true" for r in rows),
        "bengali_files": sum(r["has_bengali"] == "true" for r in rows),
        "media_query_files": sum(r["has_media_query"] == "true" for r in rows),
        "print_media_files": sum(r["has_print_media"] == "true" for r in rows),
        "rupee_literal_files": sum(r["rupee_literal_count"] > 0 for r in rows),
        "files_with_inline_handlers": sum(r["inline_handlers"] > 0 for r in rows),
        "total_inline_handlers": sum(r["inline_handlers"] for r in rows),
        "exact_duplicate_groups_normalized_html": [v for v in dup_groups.values()],
        "font_families_loaded": dict(font_counter.most_common()),
        "external_hosts": dict(ext_host_counter.most_common()),
        "zip": zinfo,
    }
    (AUDIT_DIR / "_inventory-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("folders_without_screen_png",)}, indent=2)[:6000])


if __name__ == "__main__":
    main()
