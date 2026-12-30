# Source inventory summary (Phase 0, Step 1)

Status of every statement here: `IMPLEMENTED_NOT_VERIFIED` evidence from a scripted recomputation (nothing is `VERIFIED` in Phase 0).
Reproduce with `python scripts/phase0/p0_01_inventory.py` (writes `html-file-register.csv` and `_inventory-summary.json`).

## 1. Archive vs extracted folder

| Fact | Value | Evidence |
|---|---|---|
| ZIP | `docs/Pharma B2B Distribution Platform.zip`, 144,715,669 bytes | `_inventory-summary.json` → `zip.zip_bytes` |
| ZIP root prefix | one root directory `stitch_remix_of_remix_…_remix` (Stitch export) | `zip_root_prefixes` |
| ZIP entries | 1,831 file entries + 963 directory entries | `zip_file_entries`, `zip_dir_entries` |
| Extracted folder | `docs/Pharma B2B Distribution Platform/` | disk walk |
| Extracted files | 1,831 (961 `code.html`, 869 `.png`, 1 `.md`) | `total_files`, `extension_counts` |
| Top-level directories | 961 | `top_level_directories` |
| Files only in ZIP / only on disk / size-or-CRC32 mismatch | 0 / 0 / 0 | name + size + CRC32 comparison of all 1,831 files |
| Verdict | **ZIP and extracted folder are byte-identical** | `zip.identical = true` |

Directory-entry arithmetic: 961 folders + 1 archive root + 1 `svg_design_ui_ux_kit/images/` = 963.

Non-`code.html` content:

- `pharmacy_fantasy_design_system.md` (root of the extract; 30,307 bytes) — the only prose/design-token source.
- 867 folders have `screen.png`; **94 folders have no `screen.png`** (79 screens, 8 design-kit boards, 2 architecture/QA boards, 2 app shells, 1 theme board, 1 composite board, 1 workspace hub). They cannot be visually cross-checked.
- Two extra images exist only in `svg_design_ui_ux_kit/images/image_1.png` and `image_2.png` (867 + 2 = 869 PNG files).
- No JavaScript, CSS, font, JSON, schema, SQL or OpenAPI file is shipped. **Every referenced asset such as `styles/tokens.css`, `pf-tw-compat.css` and `pf-graphql-client.js` is absent from the archive** (see `prior-claims-verification.md`).

## 2. HTML corpus (961 files)

Per-file facts are in `html-file-register.csv` (one row per folder; 26 columns including SHA-256 of whitespace-normalised HTML).

| Metric | Value |
|---|---|
| Total HTML bytes | 243,636,872 (min 19,731; median 236,834; max 1,353,961 `svg_design_ui_ux_kit`) |
| Exact duplicate HTML (normalised SHA-256) | **0 groups** — duplicates in the catalogue are title/code duplicates, not file duplicates |
| Files with a `<title>` | 961 / 961 |
| Dark-mode hook (`data-theme="dark"`, `html.dark`, `.dark`, `prefers-color-scheme`) | 959 (missing: `e2e_workflow_cross_role_qa_test_suite_board`, `project_catalog_complete_item_index_all_981_items`) |
| Bengali glyphs or Noto Sans Bengali loaded | 904 |
| `@media` queries | 958 (print media: 1) |
| Contains `₹` literal | 599 |
| Contains `<table` / `<form` | 283 / 270 |
| Files with inline `on*=` handlers | 931 files, 17,184 handlers total |
| Fonts loaded from Google Fonts | Inter 960, Source Code Pro 950, Noto Sans Bengali 892; one file each loads JetBrains Mono, Plus Jakarta Sans, DM Sans, IBM Plex Mono, Outfit (non-standard) |
| External hosts | `fonts.googleapis.com` 961, `unpkg.com` 886 (Lucide), `fonts.gstatic.com` 546, `cdn.jsdelivr.net` 56, `maps.google.com` 2, `app-companion-430619.appspot.com` 1 |

### Tailwind signals (recomputed; contradicts the gaps board)

| Signal | Files |
|---|---|
| `https://cdn.tailwindcss.com` script | **1** (`qa_00_qa_coverage_governance_hub`) |
| Text `tailwind.config` (inline `globalThis.tailwind.config = {…}` config script) | **598** |
| Tailwind-style utility classes (heuristic regex, e.g. `px-4`, `bg-slate-50`, `grid-cols-3`) | 887 |
| No Tailwind signal at all | 74 |

Interpretation: the Stitch export ships an inline Tailwind **config object** in 598 files but only one file loads the CDN script. The semantic-CSS target ("no Tailwind", ADR/rules) therefore cannot be satisfied by deleting a CDN tag; 887 files use Tailwind-style utilities in markup. Details in `css-token-and-component-report.md`.

## 3. Naming and structure of the 961 folders

Folder name = normalised catalogue title for 960 folders; the 961st (`projectchecklistsandgapsboard.html`) is the folder whose name literally ends in `.html` (row 13 stores its source URI as its title). Prefix families: `mobile_*` 345, `wh_*` 94, `sa_*` 89, `oa_*` 73, `ret_*` 69, `mob_*` 64, `pharmacy_*` 35, `del_*` 33, `pub_*` 27, `auth_*` 15, plus boards and variants. See `catalogue-981-register.csv`.

## 4. Not produced here

Per-file API/DB/CSS findings are in `docs/architecture/db-api-extraction.md` and `css-token-and-component-report.md`. Count reconciliation to the 981-item index is in `docs/requirements/route-reconciliation-report.md`.
