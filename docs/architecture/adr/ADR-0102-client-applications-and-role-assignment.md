# ADR-0102: Client applications and role assignment

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-002 (approved 2026-12-23)

## Context

The source calls the shopkeeper app a PWA and the delivery app Android; the repository has a Next.js web app and an Expo app. 257 entities have desktop and mobile frames, 157 are mobile-only, 60 desktop-only.

## Decision

1. Next.js (App Router, TypeScript) serves public, auth, SUPER_ADMIN, ADMIN, WAREHOUSE and shared account/comms/support/legal/system routes, responsive from 320 px (tablet use for warehouse picking).
2. One Expo (React Native, Expo Router) application serves SHOPKEEPER and DELIVERY with role-based navigation shells; Android is the V1 target.
3. No web client for SHOPKEEPER or DELIVERY in V1. Desktop frames of shopkeeper/delivery screens are reference only.
4. The mobile app shares API contracts (generated types) with web, not components or CSS (`initial-architecture.md`).

## Consequences

- Phase 5 covers 97 mobile routes for two roles, not only delivery flows (the Phase 5 gate text mentions delivery; shopkeeper flows are added by this decision and need your confirmation at this gate).
- Public tracking and registration entry points need decisions (OQ-04, OQ-10).
- A later PWA is possible without backend change.

## Alternatives considered

- Two Expo apps: more build and release overhead, rejected for V1.
- Shopkeeper PWA on Next.js: matches the source wording but doubles UI surface and contradicts the approved Expo architecture.
