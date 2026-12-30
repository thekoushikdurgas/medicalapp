# Screen and route reconciliation report (Phase 0, Steps 2–4)

All numbers are recomputed from the extracted source by `scripts/phase0/p0_02_catalogue.py`, `p0_03a_route_strings.py`, `p0_03_manifest.py`, `p0_03b_route_facts.py`.
Machine-readable companions: `docs/source-audit/catalogue-981-register.csv`, `docs/source-audit/catalogue-item-classification.csv`, `docs/requirements/canonical-route-manifest.csv`, `_manifest-summary.json`, `_route-facts.json`.
Classification (role, workflow, variant, duplicate) is **rule-based and heuristic**; the rules live in `p0_03_manifest.py`. Every manifest row carries `implementation_status = DOCUMENTED_ONLY`.

## 1. The 981 is a canvas-node count, not a route count

Source of truth for the index: `project_catalog_complete_item_index_all_981_items/code.html` (`const ROWS = [...]`, 981 rows, `n` contiguous 1..981, 11 `SECTIONS`).

| Reconciliation line | Count | Check |
|---|---|---|
| Catalogue rows | **981** | KPI tiles 981 / 914 / 378 / 536 / 55 / 12 all present in the file |
| − section-header text nodes | 11 | each header's "(N items)" equals rows in section − 1 for all 11 sections |
| − `DESIGN.md` node (`pharmacy_fantasy_design_system.md`) | 1 | the "12" in the KPI = 11 headers + 1 design-system doc |
| = frames (914 `screen` + 55 `html`) | 969 | 914 = 378 desktop + 536 mobile |
| − frames with **no extracted folder** | 8 | see §2 |
| = extracted `code.html` folders | **961** | every folder is referenced exactly once; 0 orphan folders |

Result: 981 → 969 frames → 961 folders. The three public numbers (981 / 969 / 961) are all correct and describe different things.

## 2. Catalogue frames missing from the archive (blocker for Phase 1 requirements, not for Phase 0)

Eight catalogue screens have no HTML folder in the ZIP or the extract (no similarly named folder exists):

| CAT id | Title | Source URI in catalogue |
|---|---|---|
| CAT-0307 | SA-31 Create Organization | `screens/sa-31/CreateOrganization.html` |
| CAT-0308 | SA-32 Organization Details & Edit | `screens/sa-32/OrganizationDetails.html` |
| CAT-0310 | SA-34 Create Branch | `screens/sa-34/CreateBranch.html` |
| CAT-0312 | SA-36 Register Warehouse | `screens/sa-36/CreateWarehouse.html` |
| CAT-0322 | SA-46 Create Product | `screens/sa-46/CreateProduct.html` |
| CAT-0328 | SA-52 Create Supplier Record | `screens/sa-52/CreateSupplier.html` |
| CAT-0372 | SA-77 Company & Legal Profile | `screens/sa-77/CompanySettings.html` |
| CAT-0373 | Mobile SA-77 Company & Legal Profile | `screens/mob-sa-77/CompanySettings.html` |

Mobile counterparts exist for SA-31, SA-32, SA-34, SA-36, SA-46 and SA-52 (`mob_sa_31_…` etc.), so those entities are mobile-only in evidence. SA-77 has no frame at all. In the manifest these are `folder_missing_in_extract = true` (7 entities).

## 3. Classification of the 981 items

| Class | Items | Route? |
|---|---|---|
| `NON_ROUTE_SECTION_HEADER` | 11 | no |
| `NON_ROUTE_DESIGN_SYSTEM_MD` | 1 | no |
| `DESIGN_KIT_BOARD` (section 01 boards incl. checklists/gaps board) | 49 | no (prototype-only) |
| `ARCH_QA_BOARD` (API-00 hub, DB-00 hub, FLOW/QA/REP/FIN/DOM hubs, test screens, IA map, master architecture, overlay registry, E2E board…) | 16 | no |
| `DOMAIN_SUITE_BOARD` (9 domain suites: BIL, CAT, DEL, IAM, INV, ORD, ORG, PROC, RET, plus the DOM-00 explorer) | 10 | no |
| `DATA_PROTOTYPE_BOARD` (bulk preview, seed manager, deterministic sample data) | 5 | no |
| `THEME_VARIANT_BOARD` ("Dark Mode — … Family") | 7 | no (theme variants) |
| `RESPONSIVE_VARIANT_BOARD` (320 / 375 / 390 / 768 / 1024 / 1280 / 1440 / 1920 px) | 8 | no (responsive variants) |
| `APP_SHELL_BOARD` (role shells, 1440 shell, MOB-03/04) | 9 | no (shell specs) |
| `COMPOSITE_ROUTE_BOARD` ("(N Routes/Views/Modules/Screens)", `*-APP`, `RET-PWA`) | 19 | registry only; counts overlap individual screens |
| `WORKSPACE_HUB` (`xx-00` role workspaces) | 7 | candidate routes |
| `BENGALI_VARIANT` (`BN-…` rows) | 6 | language variant of a screen |
| `SCREEN` (coded individual screens) | 833 | candidate routes |
| **Total** | **981** | |

The 846 coded screen-like rows (833 + 7 + 6) collapse as follows:

- 746 primary device frames (one per screen/device).
- 94 duplicate rows: **73** same-title same-device repeats + **21** same-code-different-title collisions. All 94 are in two families: shopkeeper `RET-*` (67) and delivery `DEL-*` (27). In both, the catalogue contains a route-annotated copy (e.g. `RET-FIN-05 Make Payment (/retail/payments/make)`) *and* a plain `Mobile RET-FIN-05 Make Payment` copy.
- 6 Bengali variant rows (`BN-OA-01`, `BN-WH-22`, `BN-DB-01`, `BN-RS-01`, `BN-RS-02`, `BN-RS-09`).

These 746 primary frames group into **487 canonical entities** (480 `SCREEN` + 7 `WORKSPACE_HUB`):

| Variants present | Entities |
|---|---|
| desktop + mobile | 257 |
| desktop only | 60 |
| mobile only | 157 |
| desktop + mobile + Bengali | 2 |
| mobile + Bengali | 4 |

Full accounting: 746 + 94 + 6 = 846 coded rows; 846 + 19 composite + 104 non-route boards + 12 header/MD = 981.

## 4. Role and workflow mapping

Roles follow the five platform roles; Public/Guest/Shared/Support/System are access categories (README). `OA` (Operations Admin) maps to `ADMIN`.

| Role / category | Canonical screen entities |
|---|---|
| SHOPKEEPER | 104 |
| WAREHOUSE | 91 |
| SUPER_ADMIN | 90 |
| ADMIN | 68 |
| DELIVERY | 56 |
| PUBLIC_GUEST | 27 |
| GUEST_AUTH | 15 |
| SHARED_ACCOUNT / SHARED_COMMS / SHARED_LEGAL / SUPPORT / SYSTEM | 13 / 6 / 2 / 5 / 3 |

Workflow tags (keyword heuristic; `workflow_basis` column): WF0 identity/access 49, WF1 onboarding 44, WF2 credit 5, WF3 procurement 29, WF4 inventory 71, WF5 orders/catalogue 72, WF6 delivery 68, WF7 returns 15, WF8 finance 55, WF9 public/marketing 12, WF10 comms/support/system 40, WF11 governance/reporting 20. WF1–WF8 correspond to the eight workflows in `docs/requirements/v1-domain-workflows.md`; WF0, WF9–WF11 are additional cross-cutting groups introduced by Phase 0 (`PROPOSED`). **Low-confidence assignments exist** (keyword match, not domain review); Phase 1 must confirm.

Catalogue section vs role mismatches (11 entities): `RET-10`, `RET-FIN-08`, `RET-FIN-09` (filed under Delivery), `RS-NEW-01..05` (Delivery), `WH-NEW-02/03/04` (Shopkeeper / Delivery). The manifest role is taken from the code prefix, not the section.

## 5. Variants (not independent routes)

- **Desktop/mobile pairs:** 257 entities are drawn twice. They are one route with two layouts unless the platform decision (DEC-002) says otherwise.
- **Theme variants:** 7 "Dark Mode" family boards + dark hook inside 959 files → theme is a runtime token switch, not separate routes.
- **Responsive variants:** 8 width boards (320–1920) → breakpoints, not routes.
- **Bengali variants:** 6 `BN-*` rows + 6 `bn_*` folders; 904 files carry Bengali glyphs/fonts → localisation is a content layer.
- **Desktop/mobile title mismatches:** 37 pairs have different titles for the same code (mostly wording, e.g. `OA-35 Suppliers Directory (Internal)` vs `Suppliers Directory`). **Two are genuinely different screens under one code:** `AUTH-02` (desktop *Portal Selector* vs mobile *Onboarding*) and `AUTH-11` (desktop *Verify Email* vs mobile *Logout Confirmation*).
- **Cross-code same-title candidates (31 groups, not merged):** e.g. `PUB-19` ↔ `LEG-01` (Privacy Policy), `PUB-15` ↔ `PUB-25` (Become a Partner), `OA-05` ↔ `SA-09` (Retailer Directory), `SA-75` ↔ `SA-NEW-08` (Super Admin Notifications), `WH-60` ↔ `WH-NEW-05` (UTR Reconciliation Workbench), `RET-FIN-07` ↔ `OA-27` ↔ `RS-26` (ledger). Several are legitimately role-specific views; others are true duplicates. Listed in `_manifest-summary.json` → `cross_code_same_title_candidates`.
- **Prototype-only:** boards in `DESIGN_KIT_BOARD`, `DATA_PROTOTYPE_BOARD`, `DOMAIN_SUITE_BOARD`, `ARCH_QA_BOARD`.

## 6. Composite route boards vs individual screens

The catalogue contains 19 composite boards whose titles claim route/module/view counts: Auth & Chemist Onboarding 19 (desktop) + 19 (mobile); OA 17 + 17 + 15; SA 19 + 23 + 18; WH 32; Public Website 22 × 3 (desktop/tablet/mobile); Shopkeeper PWA 33; Delivery Android 27; `SA-APP` 13, `OA-APP` 13, `WH-APP` 14, `RET-PWA` 21, `DEL-APP` 15. The claimed numbers sum to 381 but **overlap** the individual frames and each other; they must not be added to the screen count. Route strings found inside the composite/registry HTML (see §7) are the only machine-readable route evidence besides the titles.

## 7. Routes actually present in the source

- 909 of 961 HTML files contain the string `/graphql` (the API endpoint). Only **32 files** contain any route-like path string other than `/graphql`, and these are registry/composite/hub/QA boards. **The remaining individual screen files carry no route string.**
- Distinct route-like strings excluding `/graphql`: **327** → **86 REST `/api/…` paths** + **241 web paths**.
- Web paths by first segment: `/retail` 67, `/super-admin` 39, `/warehouse` 38, `/delivery` 34, `/admin` 32, `/chemist` 23, `/account` 3, `/support` 2, `/ops` 1, `/shopkeeper` 1, `/rider` 1.
- Only **80 of 487** canonical entities have a route written in the catalogue title (67 `/retail/…` + 13 `/delivery/…`; 75 distinct paths). The other 407 (400 `SCREEN` + 7 `WORKSPACE_HUB`) have **no route in the source**; the manifest gives each a clearly marked `PROPOSED_FROM_SLUG` route (role prefix + kebab-case title). These are placeholders for Phase 1, not requirements, and use the DEC-001 prefixes.
- Global IA map (`pharmacy_fantasy_global_navigation_information_architecture_map`) lists 48 routes; only **5** of the 75 title routes appear in it → the IA map and the screen titles describe different route trees.

### Prefix drift (blocking for the route manifest; see DEC-001)

| Domain | Variants seen in source |
|---|---|
| Shopkeeper | `/retail/*` (IA map, 67 strings, all `RET-*` titles) **vs** `/chemist/*` (RET-PWA board, DB hub, API hub, 23 strings) **vs** `/shopkeeper` (1). 16 path suffixes exist under both `/retail` and `/chemist`. |
| Delivery | `/delivery/*` (34) **vs** `/rider` (1) |
| Operations Admin | `/admin/*` (32) **vs** `/ops` (1) |
| API transport | GraphQL `POST/WS /graphql` (909 files) **vs** 86 REST `/api/v1/…` paths in 4 boards (`api_and_database_test_screens`, `api_error_and_state_library`, `e2e_workflow_cross_role_qa_test_suite_board`, `flow_00_business_api_flows_hub`) |

### Route collisions in the manifest (same effective route claimed by >1 entity)

`/retail/cart` (RET-04, RET-ORD-01, RS-09), `/retail/orders` (RET-05, RET-ORD-08), `/retail/orders/[id]` (RET-06, RET-ORD-10), `/retail/ledger` (RET-07, RET-FIN-07, RS-26), `/retail/notifications` (RET-10, RET-ACC-01), `/become-a-partner` (PUB-15, PUB-25), `/super-admin/super-admin-notifications` (SA-75, SA-NEW-08), `/warehouse/utr-reconciliation-workbench` (WH-60, WH-NEW-05). Shopkeeper has **three overlapping code spaces** (`RS-01..31`, `RET-01..10`, `RET-<AREA>-nn`, plus `SH-00/01`) and delivery has **three** (`DB-01..21`, `DEL-01..31` ×2 variants, `DR-00`).

## 8. Reconciliation against prior route counts

| Claim | Where it came from | Recomputed here | Verdict |
|---|---|---|---|
| 981 catalogue items | catalogue KPI | 981 rows | reproduced (canvas nodes, not routes) |
| 961 folders / 1,831 files | prior audit | 961 / 1,831 | reproduced |
| 914 screens + 55 boards + 12 headers | catalogue KPI | 914 / 55 / 12 | reproduced |
| 931 screens + 78 boards | gaps board | 914 + 55 = 969 frames | **not reproducible** (1,009 ≠ 969); 931 coincides with the count of files having inline handlers, which is not evidence of origin |
| 873 HTML | earlier audit | 961 | **superseded** |
| 173 Stitch IDs / 116 web routes | `docs/1` matrix, ADR-0008 | 173 rows reproduced from `docs/1/docs/STITCH_SCREEN_MATRIX.md`; 116 not recomputed (matrix classification) | 173 reproduced; 116 `UNVERIFIED` |
| "~260 routes" / 13-route list | `docs/1/docs/v1/…`, `reference/pages.md` | not recomputed | `UNVERIFIED` |

No canonical route count is asserted. The defensible unit counts are: **487 canonical screen entities** (746 device frames), **241 distinct web path strings** in the source (not all are screens), **80** explicitly routed entities, **0** accepted final routes (route tree requires DEC-001 and DEC-002).
