# Prior-claims verification (Phase 0, Step 8)

Scope: re-verify counts and assertions from earlier outputs (`docs/1/**`, `pharmacy-fantasy/**`, and in-source "hub" boards) against the archive and the files on disk. None of those prior outputs was edited.
Verdicts: **REPRODUCED**, **PARTIAL**, **CONTRADICTED**, **UNSUPPORTED** (no evidence in the archive or on disk), **UNVERIFIED** (not recomputed in Phase 0).
Evidence commands: `scripts/phase0/p0_01..p0_08`. Machine-readable facts: `_inventory-summary.json`, `_catalogue-summary.json`, `_db-api-extraction.json`, `_prior-claims-facts.json`.

## A. Source archive and catalogue

| # | Claim | Where claimed | Recomputed | Verdict |
|---|---|---|---|---|
| A1 | 981 catalogue items | catalogue KPI, `pharmacy-fantasy/docs/discovery/01-…` CF-08 | 981 `ROWS` parsed (`CAT-0001..0981`) | REPRODUCED |
| A2 | 914 frames + 55 boards + 12 headers | catalogue KPI | 914 / 55 / 12 reproduce from the row `kind` field | REPRODUCED |
| A3 | 961 archive folders | same | 961 folders, each referenced by exactly one catalogue row | REPRODUCED |
| A4 | 1,831 files | discovery inventory | 1,831 (961 html, 869 png, 1 md); ZIP and extract identical on name, size and CRC32 | REPRODUCED |
| A5 | "873 HTML files" | `docs/1/docs/Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md` | 961 html in the current archive | CONTRADICTED (that audit evidently covers a different file set; the reason was not determined; do not mix counts) |
| A6 | "116 Routes · 596 Screens" | a "Complete Route & API Coverage Audit" hub text quoted in that audit (`Pharmacy_Fantasy_Screen_by_Screen_UI_UX_Kit_Audit.md` line 735) | The archive has 487 screen entities (480 + 7 hubs) and 241 distinct web path strings; no 596 or 116 total derivable | UNSUPPORTED |
| A7 | "931 screens & 78 boards" | gaps board | 914 frames + 55 boards; 833 route-bearing screens after classification | CONTRADICTED |
| A8 | "0 Tailwind CDN scripts" | gaps board | 1 file loads the CDN; 598 embed `tailwind.config`; 887 use utilities | CONTRADICTED |
| A9 | "588 Tailwind CDN screens + 41 CDN boards" (same board) | gaps board | 1 CDN file | CONTRADICTED (the board contradicts itself) |
| A10 | Screen = route (981 routes) | informal | 981 are canvas nodes; ADR-0008 and `idea.md:630` agree they are not routes | REPRODUCED as a prohibition |

## B. Operations and database

| # | Claim | Where | Recomputed | Verdict |
|---|---|---|---|---|
| B1 | "95/95 operations wired" | gaps board | API-00 lists 54 ops (39 documented, 13 proposed, 1 future, 1 missing). 95 is the count of distinct operation names declared by screens; only 21 are in API-00, 74 are not | UNSUPPORTED |
| B2 | API-00 hub totals 57 = 41 + 10 + 1 + 5 and 22 / 33 / 1 | API-00 panel | 54 listed; 25 Query / 28 Mutation / 1 Subscription | CONTRADICTED |
| B3 | "62 tables" | DB-00 hub and bulk registry | DB-00 lists 30; bulk lists 70; 110 distinct names in the union | CONTRADICTED |
| B4 | "52/62 tables implemented" | gaps board | No source file proves implementation. `docs/1/backend/app/db/models.py` has 52 `__tablename__` entries (so 52 exists as a *prior-code* fact, not a "52 of 62" ratio) | UNSUPPORTED |
| B5 | `docs/1` models: 51 tables | earlier internal note | 52 `__tablename__` | CONTRADICTED (corrected to 52) |
| B6 | Idempotency across mutations | source API-00 | only `recordPayment` carries a key; 18 other state-changing mutations lack one | CONTRADICTED |
| B7 | Money as `Float` acceptable | API-00 | 6 ops use `Float` | REJECTED by governance rule (DEC-009) |

## C. `docs/1` prior route and screen matrices

| # | Claim | Where | Recomputed | Verdict |
|---|---|---|---|---|
| C1 | 173 unique Stitch IDs | `docs/1/docs/STITCH_SCREEN_MATRIX.md` | 173 | REPRODUCED |
| C2 | 318 prototype directories | `docs/1/docs/pages_stich/` | 318 | REPRODUCED |
| C3 | 170 `page.tsx` files | `docs/1/frontend/src/app/` | 170 | REPRODUCED |
| C4 | 116 web routes | `pages_stich/…complete_pages_specification_pages.md` | 116 distinct backticked route strings in that spec; 137 distinct code-prefixed screen IDs (`PUB/AUTH/COM/ACC/SUP/LEG/SYS/SA/OA/WH/DB/RS`) | REPRODUCED as a count of spec routes (the spec is older than, and differs from, the 981 catalogue) |
| C5 | 24 drawers/dialogs | same | only 1 textual mention of "24 … drawer/dialog"; no enumerated list reproduced | UNVERIFIED |
| C6 | 13 routes in `pages.md` | `docs/1/docs/reference/pages.md` | 13 distinct backticked routes | REPRODUCED |
| C7 | ~260 routes | `finalize-pharmacy-…md` (cited by `pharmacy-fantasy` CF-08) | The string "260" does not occur in that file; it contains 335 distinct route-like strings (includes API paths and non-routes) | UNSUPPORTED |
| C8 | All `pages_stich` screens use Tailwind CDN | `FEATURE_TRACEABILITY_MATRIX.md` | Not recomputed for `pages_stich` in Phase 0 | UNVERIFIED |
| C9 | `docs/1` backend/frontend implement the screens | `docs/1/docs/IMPLEMENTATION_*` | Not run; the current backend scaffold is health-only. `docs/1` is not part of the approved build | UNVERIFIED |

## D. `pharmacy-fantasy/` ADRs and discovery notes

14 ADRs (`ADR-0001` … `ADR-0014`), two discovery reports (`01-source-and-requirements-reconciliation.md`, `03-existing-codebase-truth-audit.md`) and `artifact-inventory.json`.

| Item | Status |
|---|---|
| ADR-0002 semantic CSS, ADR-0003 Expo, ADR-0004 Strawberry + scoped REST, ADR-0005 five roles | consistent with README, `.cursor/rules`, and `initial-architecture.md`; treated as `DOCUMENTED_ONLY`, to be ratified in Phase 1/2 |
| ADR-0006 "West Bengal district, single operations admin" | conflicts with the Bangladesh residue in the source (DEC-005) and with the absence of any district table (DEC-004) — UNVERIFIED |
| ADR-0008 "173 IDs = 116 web routes + 24 drawers + mobile/public IDs across 170 page.tsx" | restates C1–C5 (see their verdicts); its 981-item reconciliation was not recomputed from the ADR text. Phase 0's own reconciliation is `route-reconciliation-report.md` |
| Other ADRs (0001, 0007, 0009–0014) | design intent; no Phase 0 evidence either way; UNVERIFIED |
| Discovery CF-08 counts (981/914/55/12/961, 173/170/318) | A1–A3 and C1–C3 reproduced; the "~260" claim is not (C7) |

## E. Conclusions

- Counts that reproduce: the catalogue/archive totals, 173 / 318 / 170 for `docs/1`, 116 / 13 for the two old route specs.
- Counts that do not: 873 HTML (older export), 931 + 78, 0 Tailwind, 95/95 wired, 62 tables, 52/62, ~260 routes, 57-op hub totals.
- No prior document may be used as proof that a screen, API or table is implemented. They are hints only (DEC-020).
