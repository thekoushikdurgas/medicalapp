# Design System and UX Rules

## Design principles

- Clear operational hierarchy over decorative complexity.
- Dense data tables must remain readable and usable on touch devices.
- Use consistent status colors, spacing, typography and component behavior.
- Keep destructive or financially consequential actions explicit and confirmed.
- Provide clear feedback for slow network operations and asynchronous processing.

## CSS approach

The project baseline uses semantic CSS and design tokens in the frontend. Do not add Tailwind or a second styling system without an accepted architecture decision.

## Required shared components

- Button, icon button and link.
- Text input, select, checkbox, radio, date input and validation message.
- Modal, side drawer and confirmation dialog.
- Toast/alert and inline error.
- Data table with responsive overflow behavior.
- Badge/status indicator and progress indicator.
- Empty state, skeleton/loading state and retry state.
- Pagination/filter/search controls.
- Signature capture and protected upload controls.

## Interaction standards

- Every form field has a visible label.
- Preserve entered values when a recoverable validation error occurs.
- Show field-level and form-level errors.
- Confirm irreversible actions.
- Disable duplicate submission while a request is pending; still enforce idempotency server-side.
- Use breadcrumbs on deep workflows.
- Keep mobile navigation collapsible and tables horizontally navigable.

## Responsive targets

Design and test at approximately 375px mobile, 768px tablet, 1280px desktop and wide desktop. These are test viewports, not device restrictions.

## Source audit

The supplied UI/UX audit identified critical gaps in responsiveness, accessibility, form validation, loading/error states and reusable component coverage. Treat `docs/reference/ui_ux_audit.md` as the detailed audit source and convert findings into tracked implementation tasks.
