# Implementation Status

This document prevents a scaffold from being mistaken for a completed product.

## Status vocabulary

- **Implemented**: code exists and is connected to the required runtime path.
- **Verified**: automated or documented manual verification has passed.
- **Scaffolded**: folder, placeholder, mock or partial interface exists.
- **Planned**: documented but not implemented.
- **Blocked**: cannot proceed until a dependency or business decision is resolved.

## Current repository baseline

| Area | Status | Notes |
|---|---|---|
| Monorepo layout | Scaffolded | Backend, web, Android, infra, scripts and docs directories exist |
| Backend foundation | Partial / scaffolded | FastAPI, GraphQL, ORM and auth primitives exist; inspect actual code before extending |
| Authentication | Partial | Initial primitives exist; complete session lifecycle and recovery need verification |
| RBAC | Partial | Five role names and helpers exist; verify every resolver/service and object-level boundary |
| Product catalogue | Partial | Initial model/query foundation; full supplier-linked lifecycle remains |
| Chemist Android | Scaffolded | UI shell; API integration and complete ordering workflow are not verified |
| Staff web | Partial | Starter screens exist; several route files are placeholders |
| Supplier portal | Planned | Required for hybrid supply model; not yet a complete workflow |
| Procurement/receiving | Planned / scaffolded | Domain folders exist; end-to-end purchase receipt must be implemented |
| Batch inventory and FEFO | Partial | Initial service foundation exists; concurrency/integration tests required |
| Orders | Planned / partial | Full cart-to-delivery workflow is not complete |
| Invoicing and ledger | Planned | Requires immutable posting model and reconciliation |
| Delivery and POD | Planned / scaffolded | UI/file structure exists; real upload and validation are not verified |
| Returns and credit notes | Planned | Needs complete stock and financial reversal workflow |
| Monitoring and backup | Planned | Documentation exists; production-grade execution and restore drill required |

## Previously recorded checks

The initial archive build reported:
- Python source compilation passed.
- Backend unit tests: 10 passed in that build environment.
- ORM metadata import registered 9 initial tables.
- ZIP integrity passed.
- Full FastAPI/GraphQL runtime and Next.js production build were not run because dependencies could not be downloaded.
- Android build was not verified in Android Studio.

These are historical checks, not proof that the current checkout still passes. Re-run checks after changes and update this file with date, commit and environment.

## Update protocol

For each material feature, record:
- Feature and owner.
- Status and evidence.
- Test command and result.
- Migration/release dependency.
- Known limitations.
