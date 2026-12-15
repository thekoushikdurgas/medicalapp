# Pharmacy Fantasy — Chemist Android app

Native Android client scaffold built with Kotlin and Jetpack Compose.

## Build

Open this directory in Android Studio (JDK 17, Android SDK 35, Gradle 8.9+ compatible with Android Gradle Plugin 8.7.3), allow Gradle sync, then run the `app` configuration on an emulator/device.

`GRAPHQL_ENDPOINT` is currently a placeholder in `app/build.gradle.kts`. Replace it with the HTTPS API endpoint for each build environment. Do not ship a development HTTP endpoint or embed credentials in the app.

## Current state

The home screen is a UI foundation only. Sign-in, GraphQL networking, secure token storage, catalogue, cart, order tracking, invoices and push notifications are not wired yet. Implement these in the order described by the root `docs/IMPLEMENTATION_PLAN.md`.
