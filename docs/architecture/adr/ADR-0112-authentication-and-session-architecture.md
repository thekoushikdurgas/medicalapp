# ADR-0112: Authentication and session architecture

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** New in Phase 1

## Context

API-00 documents login, OTP and refresh. There is no auth code yet. The docs/1 audit notes a cookie-versus-bearer transport mismatch in the earlier prototype.

## Decision

1. Bearer access tokens (15 min) and rotating refresh tokens stored hashed server-side with a session row; reuse of a rotated refresh token revokes the session family.
2. Web uses `HttpOnly`, `Secure`, `SameSite` cookies for refresh and in-memory access tokens, with CSRF protection on cookie-authenticated endpoints; mobile stores refresh tokens in secure storage.
3. Passwords: Argon2id; OTP single-use, hashed, rate-limited; lockout per FR-IAM-01.
4. Token claims carry user id, role and session id only; scopes are resolved server-side per request from the database/cache so revocation is immediate.

## Consequences

- A session table and a permission cache invalidation path are needed in Phase 2/3.
- OTP delivery provider is unresolved (OQ-03).

## Alternatives considered

- Long-lived JWTs with embedded scopes: rejected, revocation and scope changes lag.
