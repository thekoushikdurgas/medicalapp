# CSS token and UI component report (Phase 0, Step 6)

Reproduce: `python scripts/phase0/p0_06_css.py` and `p0_06b_components.py`.
Data: `_css-facts.json`, `_design-components.json`, `css-token-register.csv`. All statements are `DOCUMENTED_ONLY` / `IMPLEMENTED_NOT_VERIFIED`.

## 1. Sources

| Source | Role |
|---|---|
| `pharmacy_fantasy_design_system.md` (30,307 bytes) | The only token and component specification (YAML front matter + prose) |
| `semantic_css_token_component_foundation_no_tailwind` board | Intended semantic-CSS token sheet |
| 49 `DESIGN_KIT_BOARD` HTML boards + 7 theme boards + 8 responsive boards + 9 shell boards | Visual specs for components, themes, breakpoints and shells |
| `apps/web/app/globals.css` (2,220 bytes) | The only CSS in the current repo |

## 2. Token facts from the design-system document

- **Colour:** 52 colour tokens (brand emerald `#059669` / hover `#047857` / soft `#ECFDF5`; 4 semantic status colours with `on-*` and `*-container` roles; light and dark sets). 39 distinct hex values in the document.
- **Typography:** 12 named styles (`display-lg` … `mono-sm`); fonts Inter, Noto Sans Bengali (fallback), Source Code Pro (mono); `tabular-nums` mandatory for money, quantities, invoice numbers and dates; icons Lucide.
- **Spacing:** 28 tokens (`space-1` … `space-12`, page gutters, card padding, table cell, form gaps, compact-density variants).
- **Radii:** 15 tokens (`xs`…`full`, `control`, `card`, `modal`, `sheet`, `drawer`, `pill`).
- **Layout:** sidebar 256px / rail 64px, topbar 64px, side drawer 420px/560px, content widths 960 / 1280 / 1440, breakpoints 320 / 375 / 390 / 768 / 1024 / 1280 / 1440 / 1920.
- **Other sections:** elevation levels, z-index scale (0–90), motion duration/easing tokens with a `prefers-reduced-motion` rule, voice and content rules, role navigation (SA / OA / WH / DB / RS), interaction patterns, connected flows A–F.
- **Components:** **24 component families / 170 named components** (Button 24, Input Field 15, Typography 14, Table Row 13, Form 8, Select 8, Badge 7, Color 7, Textarea 7, Layout 6, Spacing 6, Table 6, …). They are declared as individual sticker-sheet files `@components/*.html`. **No `components/` directory exists in the archive** (0 of 24 sheets shipped); the design-kit boards in the catalogue are the only visual stand-in.

## 3. What the 961 HTML files actually contain

| Finding | Number |
|---|---|
| Files with an inline `<style>` block | 961 / 961 |
| Files that define `.pf-*` classes inline | 957 |
| Distinct `.pf-*` classes defined (summed across files) | 1,628 (each file carries its own copy: there is **no shared stylesheet** in the archive) |
| Files that use `.pf-*` classes in markup | 698 |
| Files using at least one `.pf-*` class that they do **not** define inline | 234 (151 distinct class names) — these depend on a stylesheet that is not shipped |
| Distinct CSS custom properties in style blocks | 290 (most common: `--border-strong` 961 files, `--bg-card` 960, `--text-primary`/`--text-secondary` 959, `--brand-emerald` 958) |
| Files referencing `styles/tokens.css` | 958 (the file itself is not in the archive) |
| Files with a dark selector / `prefers-color-scheme: dark` | 958 |
| Files with `:focus-visible` rules | 958 |
| Files with `prefers-reduced-motion` | 958 |
| Files mentioning `tabular-nums` | 961 |
| Files with `<html lang>` | 961 |
| Files with a `<main>` landmark | 939 |
| Files with `pf-skip-link` / `pf-live-region` | 400 / 400 |
| Files with `pf-state-loading` / `-empty` / `-error` markers | 911 / 907 / 911 |
| Files loading Lucide from `unpkg.com` | 886 (distinct `data-lucide` icons: 304; top: `x`, `chevron-down`, `check-circle-2`, `search`, `shield-check`) |
| Files with a Tailwind inline config / utility classes / CDN script | 598 / 887 / 1 |

Semantic-CSS foundation board (`semantic_css_token_component_foundation_no_tailwind`): 19,731 bytes, defines **220 CSS variables** but **only one `.pf-*` selector (`pf-theme`)**; no Tailwind config and no CDN. It is a token sheet, **not** a component stylesheet. Component CSS exists only as per-file inline duplicates.

Non-standard fonts: `direction_b_modern_operations_saas` (JetBrains Mono, Plus Jakarta Sans) and `direction_c_premium_pharmacy_network` (DM Sans, IBM Plex Mono, Outfit) belong to alternative art-direction boards, not to the chosen system.

## 4. Gaps against the current repo (`apps/web/app/globals.css`)

| Area | Design system | Repo today | Gap |
|---|---|---|---|
| Custom properties | 52 colour + 12 type + 28 spacing + 15 radius + z-index + motion tokens | 9 (`--pf-bg`, `--pf-surface`, `--pf-text`, `--pf-muted`, `--pf-primary`, `--pf-primary-dark`, `--pf-border`, `--pf-radius`, `--pf-space`) | ~110 tokens missing |
| Primary colour | `#059669` (hover `#047857`) | `#087a58` | differs |
| Canvas / surface | `#F8FAFC` / `#FFFFFF` | `#f4f7f5` / `#ffffff` | differs |
| Radius | 15 named tokens (`control`, `card`, `modal`, `sheet`, `drawer`, `pill`, …) | single `18px` card radius, 13px brand mark | differs |
| Dark theme | full dark set (`#0B1120` canvas …) | none | missing |
| Semantic status colours | success / warning / danger / info + containers | none | missing |
| Typography scale | 12 named styles, `tabular-nums` | none (ad-hoc sizes) | missing |
| Focus / reduced motion | `:focus-visible`, `prefers-reduced-motion` | none | missing (accessibility gate) |
| Component classes | 24 families / 170 components under a `pf-` convention | 11 page-specific classes (`.shell`, `.hero`, `.tile`, …), **0** `.pf-*` | entire library missing |
| Shells | role shells (256/64 sidebar, 64 topbar, mobile drawer + bottom tabs) | none | missing |
| States | loading / empty / error / offline / permission-denied / confirmation | none | missing |
| Packages | shared tokens for web and mobile | `packages/contracts` only; no `packages/ui` or tokens package | missing |
| Mobile | tokens must be consumable by Expo (no CSS import) | `apps/mobile` has no theme | missing |

## 5. Risks and contradictions

1. The design document instructs screens to "load `tailwind.config.js` directly", while the repository rule is semantic CSS without Tailwind. 598 source files embed a Tailwind config and 887 use utility classes, so **a direct port of source markup would re-introduce Tailwind** (DEC-013).
2. The gaps board states "0 Tailwind CDN scripts across 931 screens" and, in the same file, lists "588 Tailwind CDN screens + 41 CDN boards" as legacy debt. The recomputation shows 1 CDN script, 598 inline configs, 887 utility-class users.
3. Components are specified by name in the markdown, but 0 component sheet files exist; any component API (props/slots/states) must be derived from boards (Phase 3), not copied.
4. 234 files rely on missing external CSS, so rendering them in isolation can differ from their `screen.png` (94 folders have no PNG at all).
5. Lucide from `unpkg.com` is a runtime third-party dependency in 886 files; the product must bundle icons (offline/PWA/CSP).
6. Money-formatting: `₹` literal appears in 599 files; formatting must come from a locale-aware Decimal formatter, not literals.

## 6. Required Phase 3 work (inputs only; nothing implemented in Phase 0)

1. One token package (`packages/design-tokens` or equivalent) generated from the design-system YAML, exported as CSS variables for web and a TS object for Expo.
2. Semantic `.pf-*` component stylesheet per the 24 families, with the state coverage rule.
3. Shell components for the five roles plus public/auth shells.
4. Dark theme as a token switch; reduced motion; focus-visible; skip link; live region.
5. A lint rule forbidding Tailwind utilities and CDN scripts in source.
6. Visual baselines for components generated from the design-kit boards.
