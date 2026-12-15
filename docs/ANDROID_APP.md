# Chemist Android App Guide

## Platform baseline

- Kotlin
- Jetpack Compose
- Android Studio / Gradle
- API communication through the backend's authenticated GraphQL contract

## App responsibility

The Android app is the chemist-facing ordering and account experience. It must not implement authoritative pricing, credit, inventory or order-state rules locally.

## Suggested feature areas

- Onboarding and verification status.
- Login/session management.
- Product search and catalogue.
- Product detail and pricing display.
- Cart and order submission.
- Order history and tracking.
- Invoice and payment history.
- Account, shop details and support.
- Verified-purchase product ratings.

## Layering

- `ui/`: Compose screens, components, navigation and theme.
- `domain/`: models, repository interfaces and use cases.
- `data/`: API clients, DTOs, persistence and repository implementations.

## Security

- Use secure platform storage for session material.
- Avoid storing sensitive licence documents in public app storage.
- Clear local account data on logout.
- Validate deep links and exported activities.
- Do not treat locally cached availability as guaranteed stock.
- Display order success only after server confirmation.

## Offline behavior

Read-only cached catalogue may be considered later. Order submission must clearly distinguish draft/offline queue from a server-accepted order. Offline courier workflows are not part of this chemist app's initial scope.

## Verification

Run unit tests for use cases and repositories, Compose UI tests for critical flows, and manual tests across supported Android versions and screen sizes.
