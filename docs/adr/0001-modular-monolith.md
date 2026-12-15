# ADR 0001: Use a Modular Monolith for V1

- **Status:** Accepted baseline
- **Date:** 2026-12-15

## Context

The product has multiple business domains but is starting with a small team and needs reliable transactional consistency across orders, inventory and finance.

## Decision

Build one deployable backend organized into explicit domain modules. Keep boundaries clear so individual modules can be extracted later if scale, ownership or deployment needs justify it.

## Consequences

Positive:
- Simpler deployment and local development.
- Easier transactions across inventory and orders.
- Lower operational overhead for V1.

Trade-offs:
- Requires discipline to prevent cross-domain coupling.
- Scaling individual workloads independently is limited.
- Background workers may be separate processes while sharing the same codebase and database.

## Revisit when

Independent scaling, release cadence, team ownership or fault-isolation requirements justify extraction. Any extraction requires a new ADR and data ownership plan.
