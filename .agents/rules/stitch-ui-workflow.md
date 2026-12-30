# Stitch-First UI/UX & Backend-Parity Workflow

For **any** UI/UX design, layout, styling, or page-level task in Pharmacy Fantasy, you MUST follow these 4 steps in order:

## Step 1: Design or Update in Google Stitch First
- **Project:** `projects/10804518956669211489` (*"Pharmacy Fantasy"*, `DESIGN_V2`)
- **Design System:** `assets/canvas_node_node_16168625505022489497` (*"Pharmacy Fantasy — Design System kit"*)
  - **Palette:** Emerald `#059669` (`#047857` hover, `#ECFDF5` soft), Slate light `#F8FAFC` / `#FFFFFF`, Dark `#0B1120` / `#1E293B` (`#10B981` primary)
  - **Typography:** `Inter` + `Noto Sans Bengali` fallback + `Source Code Pro` (`.pf-font-mono`), `tabular-nums` on INR/quantities/invoices/dates
- Create or update the Stitch screen before writing application code.

## Step 2: Inspect & Port Pixel-Accurately into `docs/Pharmacy Fantasy/` & `apps/`
- Sync `code.html` and `screen.png` into `docs/Pharmacy Fantasy/<screen_dir>/`.
- Port pixel-accurately into `apps/web/` or `apps/mobile/` using `.pf-*` semantic CSS tokens/components (or `apps/mobile/src/theme/tokens.ts`).
- Enforce bans: NO Tailwind, NO `pf-tw-compat.css`, NO `unpkg.com/lucide` CDN scripts, NO decorative gradients, NO `backdrop-blur`, NO emoji in nav/status badges.

## Step 3: Analyze & Modify `backend/` (One Page at a Time)
- Inspect `backend/app/db/tables.py`, `backend/alembic/versions/`, `backend/app/services/`, `backend/app/graphql/handlers/`, and `packages/contracts/` for every field, content block, filter, and mutation on the page.
- Add/update DB schema, Alembic migrations, services, GraphQL operations, and contract types **one page at a time** so page content lives in PostgreSQL and is served via `/graphql` or `/v1/files`.

## Step 4: Wire Page-by-Page, Verify 6 States & Record in `docs/UI_UX_PLAYBOOK.md`
- Wire the page to live `/graphql` and `/v1/files` (zero mock/fabricated data).
- Verify all 6 states: `Loading`, `Empty`, `Error`, `Success`, `Offline / Queued`, `AUTH-10`.
- Run `typecheck`, `lint`, `build`, tests, and verify live in `/browser`.
- Log the change in `docs/UI_UX_PLAYBOOK.md` (Section 7 Rollout Tracker & Section 8 Playbook Changelog).
