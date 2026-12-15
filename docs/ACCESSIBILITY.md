# Accessibility Requirements

Target WCAG 2.1 AA as the working baseline; validate with automated and manual testing.

## Required checks

- Semantic landmarks, headings and form labels.
- Keyboard access to every interactive control.
- Visible `:focus-visible` styling.
- Logical focus order and focus restoration after dialogs/drawers.
- Sufficient text and non-text contrast.
- Status not conveyed by color alone.
- Accessible names for icon-only buttons.
- Error messages associated with fields and announced appropriately.
- Reduced-motion support via `prefers-reduced-motion`.
- Touch targets suitable for mobile use.
- Tables with meaningful headers and captions where appropriate.
- Screen-reader status updates for asynchronous operations.

## Test process

Use automated checks (for example axe-based tooling) plus keyboard-only and screen-reader review. Automated tools do not establish full conformance.
