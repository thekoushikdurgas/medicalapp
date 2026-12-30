"""Phase 0 / Step 9: screen-family register (from the manifest) and asset report facts (from the archive). Read-only."""
from __future__ import annotations

import csv
import json
import re
import struct
from collections import Counter, defaultdict

from common import AUDIT_DIR, REQ_DIR, SRC_DIR, read_csv, read_text, write_csv

# ---------------- screen families ----------------
man = [e for e in read_csv(REQ_DIR / "canonical-route-manifest.csv") if e["entity_class"] in ("SCREEN", "WORKSPACE_HUB")]
FAM = re.compile(r"^([A-Za-z]+(?:-[A-Za-z]+)*?)(?=-\d|$)")


def family(code: str) -> str:
    m = FAM.match(code)
    return m.group(1) if m else "?"


fam: dict[str, list] = defaultdict(list)
for e in man:
    fam[family(e["screen_code"])].append(e)
rows = []
for f, es in sorted(fam.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    roles = Counter(e["role"] for e in es)
    wfs = Counter(e["workflow"].split("_")[0] for e in es)
    var = Counter(e["variants_present"] for e in es)
    eff = lambda e: e["source_route_explicit"] or e["proposed_route"]  # noqa: E731  (explicit source route wins, else PROPOSED)
    prefixes = Counter(re.match(r"/[^/]*", eff(e)).group(0) if eff(e) else "" for e in es)
    codes = sorted(e["screen_code"] for e in es)
    rows.append({
        "family": f, "entities": len(es),
        "roles": "; ".join(f"{r}:{n}" for r, n in roles.most_common()),
        "workflows": "; ".join(f"{w}:{n}" for w, n in wfs.most_common()),
        "variants": "; ".join(f"{v}:{n}" for v, n in var.most_common()),
        "route_prefixes": "; ".join(f"{p or '(none)'}:{n}" for p, n in prefixes.most_common()),
        "first_code": codes[0], "last_code": codes[-1],
        "explicit_title_routes": sum(1 for e in es if e["source_route_explicit"] not in ("", "False", "false", "0")),
        "route_collisions": sum(1 for e in es if e["route_collision_with"]),
    })
write_csv(REQ_DIR / "screen-family-register.csv", list(rows[0].keys()), rows)
print(f"families: {len(rows)}; entities: {sum(r['entities'] for r in rows)}")

# ---------------- assets ----------------
IMG = re.compile(r"<img\b[^>]*>", re.I)
SRC = re.compile(r"""src\s*=\s*["']([^"']+)["']""", re.I)
URL = re.compile(r"url\(\s*['\"]?([^)'\"]+)", re.I)
ICON = re.compile(r"""<link\b[^>]*rel\s*=\s*["'][^"']*icon[^"']*["'][^>]*>""", re.I)
html_stats = Counter()
img_hosts: Counter = Counter()
files_with = defaultdict(int)
for d in sorted(p for p in SRC_DIR.iterdir() if p.is_dir()):
    t = read_text(d / "code.html")
    imgs = IMG.findall(t)
    if imgs:
        files_with["img_tag"] += 1
    html_stats["img_tags"] += len(imgs)
    for tag in imgs:
        m = SRC.search(tag)
        s = m.group(1) if m else ""
        if s.startswith("data:"):
            html_stats["img_data_uri"] += 1
        elif s.startswith("http"):
            host = re.match(r"https?://[^/]+", s).group(0)
            img_hosts[host] += 1
            html_stats["img_external"] += 1
        elif s:
            html_stats["img_relative"] += 1
        else:
            html_stats["img_no_src"] += 1
    urls = URL.findall(t)
    ext = [u for u in urls if u.startswith("http")]
    dat = [u for u in urls if u.startswith("data:")]
    html_stats["css_url_external"] += len(ext)
    html_stats["css_url_data"] += len(dat)
    if ext:
        files_with["css_url_external"] += 1
        for u in ext:
            img_hosts[re.match(r"https?://[^/]+", u).group(0)] += 1
    if ICON.search(t):
        files_with["favicon_link"] += 1
    if re.search(r"<video\b|<audio\b", t, re.I):
        files_with["media_tag"] += 1
    if re.search(r"<svg\b", t, re.I):
        files_with["inline_svg"] += 1
    if re.search(r"data-lucide=", t):
        files_with["lucide"] += 1

png_n = png_bytes = 0
dims: Counter = Counter()
bad = 0
for p in SRC_DIR.rglob("screen.png"):
    png_n += 1
    png_bytes += p.stat().st_size
    with open(p, "rb") as fh:
        head = fh.read(24)
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", head[16:24])
        dims[f"{w}x{h}"] += 1
    else:
        bad += 1
reg = read_csv(AUDIT_DIR / "html-file-register.csv")
out = {
    "html_files": len(reg),
    "html_stats": dict(html_stats),
    "files_with": dict(files_with),
    "asset_hosts": img_hosts.most_common(10),
    "external_hosts_in_links_and_scripts": Counter(h for r in reg for h in r["external_hosts"].split(";") if h).most_common(),
    "screen_png_files": png_n, "screen_png_bytes": png_bytes, "screen_png_not_png": bad,
    "screen_png_distinct_dimensions": len(dims), "screen_png_top_dimensions": dims.most_common(12),
    "fonts_declared_top": Counter(f for r in reg for f in r["fonts"].split(";") if f).most_common(12),
    "svg_total": sum(int(r["svg_count"] or 0) for r in reg), "canvas_total": sum(int(r["canvas_count"] or 0) for r in reg),
}
(AUDIT_DIR / "_asset-facts.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
