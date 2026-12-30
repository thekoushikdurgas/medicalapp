"""Phase 0 / Step 6: CSS token / component facts from the source HTML + design-system md vs apps/web globals.css.

Writes docs/source-audit/_css-facts.json and docs/source-audit/css-token-register.csv
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from common import AUDIT_DIR, DESIGN_MD, ROOT, SRC_DIR, read_text, write_csv

STYLE_BLOCK = re.compile(r"<style[^>]*>(.*?)</style>", re.S | re.I)
VAR_DEF = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]+)")
PF_SEL = re.compile(r"\.(pf-[a-zA-Z0-9_-]+)")
CLASS_ATTR = re.compile(r'class="([^"]*)"')
LUCIDE = re.compile(r'data-lucide="([a-z0-9-]+)"')
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def main() -> None:
    md = read_text(DESIGN_MD)
    yaml_blocks = re.findall(r"```yaml\n(.*?)```", md, re.S)
    md_sections = re.findall(r"^#{2,3} (.+)$", md, re.M)
    color_tokens = []
    for blk in yaml_blocks:
        if blk.lstrip().startswith("colors:"):
            color_tokens = re.findall(r"^\s{2,4}([a-z0-9-]+):\s*\"?#", blk, re.M)
    typo_tokens = []
    spacing_tokens = []
    rounded_tokens = []
    comp_tokens = []
    for blk in yaml_blocks:
        top = blk.lstrip().split(":", 1)[0]
        keys = re.findall(r"^  ([a-zA-Z0-9-]+):", blk, re.M)
        if top == "typography":
            typo_tokens = keys
        elif top == "spacing":
            spacing_tokens = keys
        elif top == "rounded":
            rounded_tokens = keys
        elif top == "components":
            comp_tokens = keys
    md_hex = sorted(set(h.upper() for h in HEX.findall(md)))

    per_file = []
    var_names: Counter = Counter()
    var_values_primary: Counter = Counter()
    pf_defined_any: Counter = Counter()
    pf_used_any: Counter = Counter()
    lucide_names: Counter = Counter()
    hex_all: Counter = Counter()
    agg = Counter()
    foundation = {}
    for d in sorted(p for p in SRC_DIR.iterdir() if p.is_dir()):
        f = d / "code.html"
        if not f.is_file():
            continue
        t = read_text(f)
        styles = "\n".join(STYLE_BLOCK.findall(t))
        vdef = dict(VAR_DEF.findall(styles))
        vnames = {k for k in vdef if not k.startswith("--tw-")}
        for v in vnames:
            var_names[v] += 1
        for k in ("--pf-primary", "--color-primary", "--primary", "--pf-brand", "--pf-color-primary"):
            if k in vdef:
                var_values_primary[f"{k}={vdef[k].strip().lower()}"] += 1
        defined = set(PF_SEL.findall(styles))
        used = {c for m in CLASS_ATTR.findall(t) for c in m.split() if c.startswith("pf-")}
        for c in defined:
            pf_defined_any[c] += 1
        for c in used:
            pf_used_any[c] += 1
        for n in LUCIDE.findall(t):
            lucide_names[n] += 1
        for h in HEX.findall(styles):
            hex_all[h.upper()] += 1
        has_style = bool(styles.strip())
        agg["files_with_style_block"] += has_style
        agg["files_with_inline_pf_definitions"] += bool(defined)
        agg["files_using_pf_classes"] += bool(used)
        agg["files_using_pf_not_defined_inline"] += bool(used - defined)
        agg["files_with_dark_selector"] += bool(re.search(r'\[data-theme="dark"\]|html\.dark|\.dark\b|prefers-color-scheme:\s*dark', styles))
        agg["files_with_focus_visible"] += (":focus-visible" in styles)
        agg["files_with_reduced_motion"] += ("prefers-reduced-motion" in styles)
        agg["files_with_tabular_nums"] += ("tabular-nums" in t)
        agg["files_with_lucide_unpkg"] += ("unpkg.com/lucide" in t)
        agg["files_with_main_landmark"] += ("<main" in t.lower())
        agg["files_with_lang_attr"] += bool(re.search(r"<html[^>]*\blang=", t, re.I))
        agg["files_with_aria"] += ("aria-" in t)
        agg["files_with_tailwind_config_script"] += ('id="tailwind-config"' in t)
        agg["files_with_hardcoded_hex_in_style"] += bool(HEX.search(styles))
        if d.name == "semantic_css_token_component_foundation_no_tailwind":
            foundation = {
                "bytes": len(t.encode("utf-8")),
                "style_bytes": len(styles.encode("utf-8")),
                "css_vars_defined": len(vnames),
                "pf_selectors_defined": len(defined),
                "pf_selector_families": dict(Counter(re.match(r"pf-([a-z0-9]+)", c).group(1) for c in defined).most_common(60)),
                "tailwind_config_script": 'id="tailwind-config"' in t,
                "cdn_tailwind": "cdn.tailwindcss.com" in t,
                "sample_vars": sorted(vnames)[:80],
            }
        per_file.append((d.name, len(vnames), len(defined), len(used)))

    # globals.css (current repo)
    gcss = read_text(ROOT / "apps" / "web" / "app" / "globals.css")
    g_vars = dict(VAR_DEF.findall(gcss))
    g_classes = sorted(set(re.findall(r"\.([a-zA-Z][a-zA-Z0-9_-]*)", gcss)))
    g_pf_classes = [c for c in g_classes if c.startswith("pf-")]

    top_vars = var_names.most_common(60)
    pf_defined_files = sum(1 for c in pf_defined_any.values())
    facts = {
        "design_md": {
            "bytes": len(md.encode("utf-8")), "sections": md_sections, "yaml_blocks": len(yaml_blocks),
            "color_tokens": len(color_tokens), "typography_tokens": len(typo_tokens), "typography_names": typo_tokens,
            "spacing_tokens": len(spacing_tokens), "spacing_names": spacing_tokens, "rounded_tokens": len(rounded_tokens), "rounded_names": rounded_tokens,
            "component_tokens": len(comp_tokens), "component_names": comp_tokens, "distinct_hex": md_hex,
            "mentions_tailwind_config_js": "tailwind.config.js" in md,
        },
        "foundation_board": foundation,
        "source_html_aggregate_files": dict(agg),
        "distinct_css_vars_in_style_blocks": len(var_names),
        "top_css_vars": top_vars,
        "primary_value_variants": var_values_primary.most_common(20),
        "distinct_pf_classes_defined_inline": len(pf_defined_any),
        "distinct_pf_classes_used_in_class_attr": len(pf_used_any),
        "pf_classes_used_never_defined_inline_top": [c for c, _ in pf_used_any.most_common() if c not in pf_defined_any][:50],
        "pf_classes_used_never_defined_inline_count": sum(1 for c in pf_used_any if c not in pf_defined_any),
        "distinct_lucide_icons": len(lucide_names),
        "top_lucide_icons": lucide_names.most_common(25),
        "distinct_hex_in_style_blocks": len(hex_all),
        "repo_globals_css": {
            "bytes": len(gcss.encode("utf-8")), "css_vars": g_vars, "class_selector_count": len(g_classes), "pf_prefixed_classes": g_pf_classes,
            "has_dark_mode": bool(re.search(r"prefers-color-scheme:\s*dark|data-theme", gcss)),
            "has_focus_visible": ":focus-visible" in gcss, "has_reduced_motion": "prefers-reduced-motion" in gcss, "has_tabular_nums": "tabular-nums" in gcss,
            "semantic_status_tokens_present": bool(re.search(r"--pf-(success|warning|danger|info)", gcss)),
        },
    }
    (AUDIT_DIR / "_css-facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False), encoding="utf-8")

    rows = []
    for name in sorted(set(color_tokens)):
        rows.append({"layer": "design_md_color", "token": name, "source": "pharmacy_fantasy_design_system.md", "repo_has_equivalent": "false"})
    for name in typo_tokens:
        rows.append({"layer": "design_md_typography", "token": name, "source": "pharmacy_fantasy_design_system.md", "repo_has_equivalent": "false"})
    for name in spacing_tokens:
        rows.append({"layer": "design_md_spacing", "token": name, "source": "pharmacy_fantasy_design_system.md", "repo_has_equivalent": "partial" if name in ("unit",) else "false"})
    for name in rounded_tokens:
        rows.append({"layer": "design_md_rounded", "token": name, "source": "pharmacy_fantasy_design_system.md", "repo_has_equivalent": "false"})
    for name in comp_tokens:
        rows.append({"layer": "design_md_component", "token": name, "source": "pharmacy_fantasy_design_system.md", "repo_has_equivalent": "false"})
    for k, v in g_vars.items():
        rows.append({"layer": "repo_globals_css_var", "token": k + "=" + v.strip(), "source": "apps/web/app/globals.css", "repo_has_equivalent": "true"})
    if rows:
        write_csv(AUDIT_DIR / "css-token-register.csv", ["layer", "token", "source", "repo_has_equivalent"], rows)
    print(json.dumps({k: v for k, v in facts.items() if k not in ("top_css_vars", "pf_classes_used_never_defined_inline_top")}, indent=1, ensure_ascii=False)[:9000])


if __name__ == "__main__":
    main()
