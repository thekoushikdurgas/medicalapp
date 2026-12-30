# Pharmacy Fantasy — Repository Agent Rules

## Mandatory Stitch-First UI/UX & Backend-Parity Workflow

In **ALL** future sessions, any UI/UX design, layout, component, page, or visual change MUST strictly follow this 4-step workflow without skipping gates:

1. **Step 1 — Design or Update in Google Stitch First:**
   - Design or update the target screen/component in Google Stitch project **`projects/10804518956669211489`** (*"Pharmacy Fantasy"*, `DESIGN_V2`).
   - Apply Design System **`assets/canvas_node_node_16168625505022489497`** (*"Pharmacy Fantasy — Design System kit"*):
     - **Palette:** Emerald `#059669` (`#047857` hover, `#ECFDF5` soft), Slate light `#F8FAFC` / `#FFFFFF` (`#0F172A` ink, `#E2E8F0` border), Dark `#0B1120` / `#1E293B` (`#F8FAFC` ink, `#334155` border, `#10B981` primary).
     - **Typography:** `Inter` + `Noto Sans Bengali` fallback + `Source Code Pro` (`.pf-font-mono` for batch/HSN/GSTIN/SKU), with `tabular-nums` on INR (`₹`), quantities, invoice numbers, and dates.
   - Verify both Desktop (`1440px`) and Mobile (`430px`) frames, `light`/`dark` themes, and all operational states.

2. **Step 2 — Inspect & Port Pixel-Accurately into `docs/Pharmacy Fantasy/` & `apps/`:**
   - Sync the Stitch `code.html` and `screen.png` into `docs/Pharmacy Fantasy/<screen_dir>/`.
   - Port the layout, spacing, typography, badges, states, and responsive behavior pixel-accurately into `apps/web/` (Next.js App Router) or `apps/mobile/` (Expo Router) using canonical `.pf-*` semantic tokens/components (`apps/web/styles/tokens.css`, `components.css`, `responsive-a11y.css`, `sidebar.css`) or `apps/mobile/src/theme/tokens.ts`.
   - **Hard Bans:** NO Tailwind (`cdn.tailwindcss.com`, `tailwind.config.js`), NO `pf-tw-compat.css`, NO `unpkg.com/lucide` CDN scripts, NO decorative `bg-gradient-*`, NO `backdrop-blur`, NO emoji in navigation or status badges.
   - **Mandatory Parity:** Full `data-theme="light|dark"` parity and `320px`–`1920px` zero horizontal overflow.

3. **Step 3 — Analyze & Modify `backend/` (One Page at a Time, DB + API):**
   - Before wiring a page, inspect `backend/app/db/tables.py`, `backend/alembic/versions/`, `backend/app/services/`, `backend/app/graphql/handlers/`, `backend/app/api/files.py`, and `packages/contracts/` for every UI field, content block, filter, and mutation on that page.
   - Add/update DB tables/columns, Alembic migrations, service logic (`Decimal` for money, timezone-aware timestamps, transactional & idempotent mutations, authoritative RBAC), GraphQL handlers, and contract types **one page at a time** so page content is stored in DB and served via API (never leave silent client-side placeholders or fake API fallbacks).

4. **Step 4 — Wire Page-by-Page, Verify All 6 States & Record in Playbook:**
   - Wire each page one-by-one to live `/graphql` and `/v1/files` endpoints.
   - Verify all **6 mandatory states**: `Loading`, `Empty`, `Error`, `Success`, `Offline / Queued`, and `AUTH-10` (RBAC Forbidden).
   - Run verification checks (`typecheck`, `lint`, `build`, tests) and verify live in `/browser`.
   - Record every change in `docs/UI_UX_PLAYBOOK.md` (Section 7 Rollout Tracker & Section 8 Playbook Changelog).

## Key References
- **UI/UX Playbook:** [docs/UI_UX_PLAYBOOK.md](docs/UI_UX_PLAYBOOK.md)
- **Design System Kit:** [docs/Pharmacy Fantasy/pharmacy_fantasy_design_system_kit.md](docs/Pharmacy%20Fantasy/pharmacy_fantasy_design_system_kit.md)
- **Canonical Route Manifest:** [docs/requirements/canonical-route-manifest-v1.csv](docs/requirements/canonical-route-manifest-v1.csv)
- **Cursor Stitch Rule:** [.cursor/rules/04-ui-ux-stitch-playbook.mdc](.cursor/rules/04-ui-ux-stitch-playbook.mdc)
