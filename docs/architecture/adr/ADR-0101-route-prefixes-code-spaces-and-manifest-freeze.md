# ADR-0101: Route prefixes, canonical code spaces and manifest freeze

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-001, DEC-015, DEC-016 (approved 2026-12-23)

## Context

The source uses several prefixes for the same area (`/retail` vs `/chemist` vs `/shopkeeper`, `/delivery` vs `/rider`, `/admin` vs `/ops`), several code spaces per role (RS-nn, RET-*, SH-nn; DB-nn, DEL-nn, DR-00) and 8 route collisions. 8 catalogue frames have no HTML.

## Decision

1. Canonical prefixes: `/super-admin`, `/admin`, `/warehouse`, `/retail`, `/delivery`; public, auth, account, notifications, support, legal and system keep their own top segment. Alias prefixes never become routes.
2. `RS-01..31` and `DB-01..21` are the canonical codes (the design-system document names them); other codes are aliases recorded in the manifest.
3. The route manifest v1 (`canonical-route-manifest-v1.csv`) is the only route contract for Phase 4 and 5. Merged routes keep redirects from alias routes (`route-aliases-v1.csv`).
4. Frames without source HTML are kept with `visual_evidence = PARTIAL/NONE`; their acceptance criteria come from requirements, not from pixels.

## Consequences

- A route not in the manifest cannot be implemented without a change request and a new manifest version.
- 65 concept merges depend on your review (OQ-01); rejecting one splits the row, which changes counts only.
- Expo Router paths mirror the manifest routes for MOBILE rows.

## Alternatives considered

- Keep all 487 entities as routes: rejected, 68 are duplicates by route or concept.
- Use RET-* as canonical shopkeeper codes: rejected, the design-system document names RS-nn.
