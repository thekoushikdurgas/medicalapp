# ADR-0111: Private document storage and POD evidence

- **Status:** APPROVED (owner approval 2026-12-23)
- **Records:** New in Phase 1

## Context

KYC documents, signatures and POD photos are sensitive; the source has no storage design.

## Decision

1. Files live in private object storage behind an S3-compatible interface (local development uses a compose-managed S3-compatible service or a filesystem driver; the choice is made in Phase 2).
2. Upload via the API (REST) with content sniffing, size caps and a quarantine state until checks pass; download only through short-lived signed URLs after a policy check; every access is audited.
3. POD evidence is stored with a content hash and linked immutably to the stop; retention per OQ-02.

## Consequences

- No public bucket; no file name carries personal data.
- Mobile uploads must be resumable on poor networks (offline queue).

## Alternatives considered

- Store blobs in PostgreSQL: rejected for size and backup cost.
