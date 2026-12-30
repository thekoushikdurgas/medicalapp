# ADR-0108: Semantic CSS design tokens and bundled assets

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-013, DEC-014, asset findings (approved 2026-12-23)

## Context

598 source files embed a Tailwind config; there is no shared stylesheet or component sheet; fonts and icons load from CDNs; the repo has 9 CSS variables.

## Decision

1. No Tailwind and no runtime CDN. A token package generated from the design-system YAML produces CSS variables for web and a TypeScript object for Expo.
2. Component styles are semantic `.pf-*` classes in a shared stylesheet; dark theme by token switch; `:focus-visible`, reduced motion and tabular numerals are part of the base.
3. Fonts (Inter, Noto Sans Bengali, Source Code Pro) and Lucide icons are self-hosted/bundled with pinned versions.
4. Brand assets (logo, favicon, app icon, splash) are produced or supplied before Phase 4 (asset report).

## Consequences

- Source HTML is a visual reference only and is not copied.
- Phase 4 starts with the token and component library before routes.

## Alternatives considered

- Tailwind with tokens: rejected by the earlier ADR/rules and by approved DEC-013.
