"""Phase 0 validator: re-derives key counts from the generated CSV/JSON artefacts and checks internal consistency.

Read-only. Exit code 0 = all checks passed, 1 = at least one failed.
It checks that the generated registers agree with each other and with the source directory listing
(directory names only; HTML bodies are not re-read here). It does NOT prove that the source is correct.
"""
from __future__ import annotations

import json
import sys
from collections import Counter

from common import ARCH_DIR, AUDIT_DIR, REQ_DIR, ROOT, SRC_DIR, read_csv

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))


def jload(p):
    return json.loads(p.read_text(encoding="utf-8"))


# ---- catalogue register -------------------------------------------------
cat = read_csv(AUDIT_DIR / "catalogue-981-register.csv")
check("catalogue has 981 rows", len(cat) == 981, str(len(cat)))
ids = [r["cat_id"] for r in cat]
check("cat_id unique and CAT-0001..CAT-0981", ids == [f"CAT-{i:04d}" for i in range(1, 982)])
kinds = Counter(r["kind"] for r in cat)
check("kinds 914 screen / 55 html_board / 11 header / 1 md",
      (kinds["screen"], kinds["html_board"], kinds["section_header"], kinds["design_system_md"]) == (914, 55, 11, 1), str(dict(kinds)))
dev = Counter(r["device"] for r in cat)
check("devices 378 desktop / 536 mobile", (dev["desktop"], dev["mobile"]) == (378, 536), str(dict(dev)))

matched = [r["matched_folder"] for r in cat if r["matched_folder"] and r["match_method"] != "root_md_file"]
check("961 matched folders, all distinct", len(matched) == 961 and len(set(matched)) == 961, f"{len(matched)}/{len(set(matched))}")
check("design-system md row maps to the root md file",
      [r["matched_folder"] for r in cat if r["match_method"] == "root_md_file"] == ["pharmacy_fantasy_design_system.md"])
frames = [r for r in cat if r["kind"] in ("screen", "html_board")]
unmatched = [r for r in frames if not r["matched_folder"]]
check("8 frames without a folder", len(unmatched) == 8, ", ".join(f"{r['cat_id']}:{r['title'][:24]}" for r in unmatched))
check("no header row has a folder", not [r for r in cat if r["kind"] == "section_header" and r["matched_folder"]])

# ---- source directory vs register ---------------------------------------
folders = sorted(p.name for p in SRC_DIR.iterdir() if p.is_dir())
check("961 source folders on disk", len(folders) == 961, str(len(folders)))
check("catalogue-matched folders == disk folders", set(matched) == set(folders))
html_reg = read_csv(AUDIT_DIR / "html-file-register.csv")
check("html register has 961 rows, unique folders", len(html_reg) == 961 and len({r["folder"] for r in html_reg}) == 961)
check("html register folders == disk folders", {r["folder"] for r in html_reg} == set(folders))
no_png = sum(1 for r in html_reg if r["has_screen_png"].lower() in ("false", "0", ""))
check("94 folders lack screen.png", no_png == 94, str(no_png))
inv = jload(AUDIT_DIR / "_inventory-summary.json")
check("inventory: 1,831 files (961 html / 869 png / 1 md)",
      inv["total_files"] == 1831 and inv["extension_counts"] == {".md": 1, ".html": 961, ".png": 869}, str(inv["extension_counts"]))

# ---- classification and manifest ----------------------------------------
cls = read_csv(AUDIT_DIR / "catalogue-item-classification.csv")
check("classification covers all 981 ids exactly once", [r["cat_id"] for r in cls] == ids)
classes = Counter(r["class"] for r in cls)
expected = {"NON_ROUTE_SECTION_HEADER": 11, "NON_ROUTE_DESIGN_SYSTEM_MD": 1, "DESIGN_KIT_BOARD": 49, "ARCH_QA_BOARD": 16,
            "COMPOSITE_ROUTE_BOARD": 19, "DOMAIN_SUITE_BOARD": 10, "DATA_PROTOTYPE_BOARD": 5, "THEME_VARIANT_BOARD": 7,
            "APP_SHELL_BOARD": 9, "RESPONSIVE_VARIANT_BOARD": 8, "SCREEN": 833, "WORKSPACE_HUB": 7, "BENGALI_VARIANT": 6}
check("class counts match the reported table", dict(classes) == expected, str(dict(classes)))
check("class counts sum to 981", sum(classes.values()) == 981)
rel = Counter(r["relation"] for r in cls)
check("94 duplicate rows (73 same title + 21 code collision)",
      rel["DUPLICATE_SAME_TITLE_SAME_DEVICE"] == 73 and rel["CODE_COLLISION_DIFFERENT_TITLE_SAME_DEVICE"] == 21, str(dict(rel)))

man = read_csv(REQ_DIR / "canonical-route-manifest.csv")
mids = [r["entity_id"] for r in man]
check("manifest entity ids unique", len(mids) == len(set(mids)), f"{len(mids)} rows")
check("manifest has 622 entities", len(man) == 622, str(len(man)))
mclass = Counter(r["entity_class"] for r in man)
check("manifest: 480 SCREEN + 7 WORKSPACE_HUB entities", (mclass["SCREEN"], mclass["WORKSPACE_HUB"]) == (480, 7), str(dict(mclass)))
roles_ok = {"SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "PUBLIC_GUEST", "GUEST_AUTH", "SHARED_ACCOUNT",
            "SHARED_COMMS", "SUPPORT", "SYSTEM", "SHARED_LEGAL"}
screen_rows = [r for r in man if r["entity_class"] in ("SCREEN", "WORKSPACE_HUB")]
check("every screen entity has a known role/access category", all(r["role"] in roles_ok for r in screen_rows),
      str(sorted({r["role"] for r in screen_rows} - roles_ok)))
check("every screen entity has a workflow", all(r["workflow"] for r in screen_rows))
check("no manifest row is marked VERIFIED", not [r for r in man if "VERIFIED" == r["implementation_status"].strip()],
      str(Counter(r["implementation_status"] for r in man)))
cat_in_manifest = set()
for r in man:
    for col in ("cat_ids_desktop", "cat_ids_mobile", "cat_ids_bengali", "cat_ids_alternates"):
        for c in r[col].replace(";", ",").replace("|", ",").split(","):
            if c.strip():
                cat_in_manifest.add(c.strip())
check("every non-header catalogue id is reachable from the manifest or the class register",
      set(ids) - cat_in_manifest <= {r["cat_id"] for r in cls if r["class"] not in ("SCREEN", "WORKSPACE_HUB", "BENGALI_VARIANT")},
      f"{len(set(ids) - cat_in_manifest)} ids only in the class register")
collisions = [r for r in screen_rows if r["route_collision_with"]]
check("route collisions are reported (not hidden)", len(collisions) >= 1, f"{len(collisions)} entities flagged")
msum = jload(REQ_DIR / "_manifest-summary.json")
check("manifest summary agrees with CSV class counts", msum["items_by_class"] == dict(classes))

# ---- API / DB -------------------------------------------------------------
ops = read_csv(ARCH_DIR / "api-operation-register.csv")
check("API-00 register has 54 operations, unique names", len(ops) == 54 and len({o["name"] for o in ops}) == 54, str(len(ops)))
st = Counter(o["status"] for o in ops)
check("API status 39 documented / 13 proposed / 1 future / 1 missing",
      (st["DOCUMENTED"], st["PROPOSED"], st["FUTURE"], st["MISSING"]) == (39, 13, 1, 1), str(dict(st)))
tp = Counter(o["gql_type"] for o in ops)
check("API types 25 query / 28 mutation / 1 subscription",
      (tp["Query"], tp["Mutation"], tp["Subscription"]) == (25, 28, 1), str(dict(tp)))
tables = read_csv(ARCH_DIR / "db-table-register.csv")
check("db table register is non-empty with unique names", len(tables) > 0 and len({t[list(t)[0]] for t in tables}) == len(tables), str(len(tables)))
mat = read_csv(ARCH_DIR / "screen-data-api-db-matrix.csv")
check("screen/API/DB matrix rows present", len(mat) == 199, str(len(mat)))
cov = jload(ARCH_DIR / "_matrix-coverage.json")
check("matrix coverage file exists", bool(cov))

fam = read_csv(REQ_DIR / "screen-family-register.csv")
check("31 screen families covering 487 entities", len(fam) == 31 and sum(int(r["entities"]) for r in fam) == 487,
      f"{len(fam)} families / {sum(int(r['entities']) for r in fam)} entities")
assets = jload(AUDIT_DIR / "_asset-facts.json")
check("asset facts: 867 screen.png, 71 img tags", assets["screen_png_files"] == 867 and assets["html_stats"]["img_tags"] == 71)

# ---- documents exist --------------------------------------------------------
required = [
    "docs/source-audit/source-inventory-summary.md",
    "docs/source-audit/html-file-register.csv",
    "docs/source-audit/catalogue-981-register.csv",
    "docs/source-audit/catalogue-item-classification.csv",
    "docs/source-audit/css-token-register.csv",
    "docs/source-audit/css-token-and-component-report.md",
    "docs/source-audit/prior-claims-verification.md",
    "docs/source-audit/asset-report.md",
    "docs/requirements/screen-family-register.csv",
    "docs/requirements/screen-family-register.md",
    "docs/requirements/canonical-route-manifest.csv",
    "docs/requirements/route-reconciliation-report.md",
    "docs/requirements/source-to-requirements-traceability.md",
    "docs/architecture/api-operation-register.csv",
    "docs/architecture/db-table-register.csv",
    "docs/architecture/screen-data-api-db-matrix.csv",
    "docs/architecture/db-api-extraction.md",
    "docs/architecture/decision-log.md",
]
missing = [p for p in required if not (ROOT / p).is_file()]
check("all required Phase 0 deliverables exist", not missing, ", ".join(missing))
empty = [p for p in required if (ROOT / p).is_file() and (ROOT / p).stat().st_size < 500]
check("no deliverable is trivially small", not empty, ", ".join(empty))
log = (ROOT / "docs/architecture/decision-log.md").read_text(encoding="utf-8")
check("decision log lists DEC-001..DEC-022", all(f"DEC-{i:03d}" in log for i in range(1, 23)))
pcv = (ROOT / "docs/source-audit/prior-claims-verification.md").read_text(encoding="utf-8")
check("prior-claims report marks nothing as VERIFIED outcome", "| VERIFIED |" not in pcv)

# ---- report -----------------------------------------------------------------
w = max(len(n) for n, _, _ in results)
failed = 0
for n, ok, d in results:
    failed += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {n.ljust(w)}  {d}")
print(f"\n{len(results) - failed}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
