# ADR-0103: Roles, scopes and tenancy

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** DEC-003, DEC-004 (approved 2026-12-23)

## Context

Five roles are fixed. The source lists seven sub-role names and a `district_id` that no table defines. `initial-architecture.md` mentions tenant, district, branch and warehouse scopes.

## Decision

1. Exactly five roles. Sub-roles are permission groups bound to a role. Audiences (public, guest, shared, support, system) have allow-lists and no role.
2. Authorisation is `permission` AND `scope` AND `ownership`, evaluated in one backend policy layer on every operation; UI filtering is cosmetic.
3. Scope entities in V1: organisation (single, assumption A1), branch, warehouse, user-to-scope assignments, and shop for SHOPKEEPER. No district entity and no `district_id` column until a requirement defines it.
4. Every list, count, search, export and notification passes through the same scope filter.

## Consequences

- District-level governance screens (for example OA-00/OA-63 titles) must be reinterpreted as branch/warehouse-level until a district requirement exists.
- If multi-organisation is required later (OQ-11), `organisation_id` must be added to every scoped table in Phase 2 now to avoid a rewrite; Phase 2 will decide.

## Alternatives considered

- Model district now: rejected, no source table or rule.
