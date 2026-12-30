# Asset report (Phase 0)

Reproduce: `python scripts/phase0/p0_09_families_assets.py` → `_asset-facts.json`; per-file columns in `html-file-register.csv`.
Scope: what the 961 `code.html` files and 869 PNG/MD files in `docs/Pharma B2B Distribution Platform/` contain or load. No asset was copied into the app.

## 1. Binary assets in the archive

| Asset | Count | Notes |
|---|---|---|
| `screen.png` | 867 | 106,880,761 bytes (~102 MiB); all have a valid PNG signature |
| Other PNGs | 2 (869 PNG files in total) | `svg_design_ui_ux_kit/images/image_1.png` (1,891,732 bytes) and `image_2.png` (1,502,905 bytes), referenced by that board's `<img src="images/image_N.png">`; content not inspected |
| Folders without `screen.png` | 94 | visual baseline missing; listed in `_inventory-summary.json` |
| Distinct PNG dimensions | 295 | top: 430×884 (293, mobile), 1440×1024 (100, desktop), 1440×2170 (30), 1440×1322 (23), 1440×1045 (22), 2880×2626 (15, 2× export) |
| Design system md | 1 | `pharmacy_fantasy_design_system.md` |
| Font files, logo files, icon files, favicons shipped | **0** | the only non-screenshot images are the two PNGs above; the iconography board's SVG icon sets are referenced but absent |

Consequences: there is **no brand asset** (logo, wordmark, app icon, splash, favicon, illustration) to ship; all of these must be produced or supplied before Phase 4/5. The PNGs are review evidence, not product assets.

## 2. Assets referenced from the HTML

| Asset type | Evidence | Finding |
|---|---|---|
| Fonts (Google Fonts, `fonts.googleapis.com`) | 961 files link it; `fonts.gstatic.com` in 546 | Inter (960 files), Source Code Pro (950), Noto Sans Bengali (892); 3 alternate-direction fonts only in direction B/C boards. Runtime third-party dependency; self-host for offline/CSP |
| Icons (Lucide) | 920 files use `data-lucide`; `unpkg.com` in 886, `cdn.jsdelivr.net` in 56 (`lucide@latest`, **unpinned**), one file uses an `appspot.com` mirror with `data-stitch-cdn-src` | 304 distinct icon names; bundle a pinned Lucide package; remove runtime CDNs |
| `<img>` tags | 71 tags in 48 files: 66 `data:` URIs, 5 relative paths, 0 external | 2 relative paths resolve (`svg_design_ui_ux_kit/images/image_{1,2}.png`). 3 are JS-built icon paths in `pharmacy_fantasy_iconography_visual_assets` (`../images/icons/{animated,outline,duotone}/<name>.svg`); there is **no `images/` folder** in the archive, so those icon sets (animated / outline / duotone SVG) are **referenced but not shipped**. The 66 data URIs are inline images of unknown content |
| CSS `url(...)` | 1,746 `data:` URLs, 0 external | inline SVG/background patterns |
| Inline `<svg>` | 134 elements; 29 files | charts/illustrations drawn inline |
| `<canvas>` | 3 | chart placeholders |
| Maps | `maps.google.com/?q=Behala,Kolkata` links in 2 delivery mobile screens | deep-link only; no map SDK or key; **hard-coded Kolkata locality** is sample data |
| Video/audio | 0 | – |
| Favicon `<link rel="icon">` | 0 files (web-app manifest links not checked) | favicon and app icons must be created; PWA manifest need depends on DEC-002 |

## 3. Third-party hosts found in `<link>` / `<script>`

| Host | Files |
|---|---|
| fonts.googleapis.com | 961 |
| unpkg.com | 886 |
| fonts.gstatic.com | 546 |
| cdn.jsdelivr.net | 56 |
| maps.google.com | 2 |
| app-companion-430619.appspot.com | 1 |

The Tailwind CDN appears in 1 file (see `css-token-and-component-report.md`).

## 4. Gaps and decisions

1. Brand/identity assets are absent (logo, icons, splash, illustrations, empty-state art) — required for Phases 4–5; owner to be decided.
2. Fonts and icons must be bundled and version-pinned; runtime CDNs break offline, CSP and the "no secrets, deterministic build" rules.
3. The 94 missing screenshots and the 3 unshipped icon-set paths limit visual baselines and icon inventory (DEC-018, DEC-019).
4. No Indian-market sample imagery or product images exist; the catalogue must not rely on fabricated medicine imagery (governance: no fabricated data; see Phase 1).
