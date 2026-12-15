# Threat Model

## Assets

- User credentials and sessions.
- Chemist and supplier identity/licence documents.
- Product and batch traceability.
- Inventory quantity and purchase cost.
- Orders, invoices, payments and ledger entries.
- Delivery addresses and POD evidence.
- Administrative settings and audit records.

## Trust boundaries

1. Public internet to web/API edge.
2. Chemist client to API.
3. Staff browser to API.
4. Supplier portal to supplier-scoped API.
5. API services to PostgreSQL/Redis/object storage.
6. Delivery device to POD upload service.
7. External payment, messaging and supplier integrations.

## Threats and controls

| Threat | Required controls |
|---|---|
| Broken object-level authorization | Scope every query/mutation by actor and tenant; test IDOR cases |
| Privilege escalation | Server-side RBAC; protected role assignment; audit role changes |
| Inventory race condition | DB transaction, row locks/constraints, idempotency |
| Duplicate payment/order | Idempotency keys and unique source references |
| Supplier data leakage | Supplier tenant isolation and explicit field allow-list |
| Malicious document upload | MIME/content validation, size limits, private storage, malware scanning |
| Credential theft | Secure password hashing, short-lived access, refresh rotation/revocation |
| Secret exposure | Secret manager/environment injection; secret scanning |
| Financial tampering | Append-only ledger, source references, reversal workflow and audit |
| POD forgery/replay | Authenticated upload, assignment checks, timestamps, integrity metadata |
| API abuse | Rate limits, input limits, query complexity controls and monitoring |
| Dependency compromise | Lockfiles, vulnerability scanning and controlled upgrades |

## Abuse cases to test

- Chemist reads another chemist's invoice by changing an ID.
- Supplier reads a competitor's quote.
- Delivery user changes a delivery ID to view another route.
- Operations Admin creates or promotes a Super Admin.
- Concurrent orders reserve the same final units.
- Retried payment mutation creates duplicate credit.
- User submits a forged client-side delivery status.
- Expired or quarantined stock is selected by allocation.
- Return quantity exceeds original fulfilled quantity.

## Review cadence

Review the threat model for every new integration, file upload, role, payment flow or data-sharing feature and before major production launch.
