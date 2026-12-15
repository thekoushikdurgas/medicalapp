# Security Audit — Pharmacy Fantasy

> **Scope:** Implemented codebase security posture across `backend/`, `frontend/`, and `apps/chemist-android/` as of Phase 10.
> **Baseline:** `SECURITY.md`, `docs/security/THREAT_MODEL.md`, `docs/security/DATA_HANDLING.md`.

---

## 1. Authentication & Session Security

### Implemented Controls
- **Password Hashing (`backend/app/core/security.py`):**
  - `hash_password()` / `verify_password()` use `hashlib.scrypt` (`n=2**14`, `r=8`, `p=1`, `dklen=64`) with 16-byte random salt, minimum 12-character password enforcement, and `hmac.compare_digest` constant-time comparison.
  - `hash_password_async()` / `verify_password_async()` offload CPU-bound scrypt work via `asyncio.to_thread()` to prevent event-loop blocking.
- **JWT & Refresh Token Lifecycle (`backend/app/core/security.py`, `backend/app/services/auth_service.py`):**
  - Short-lived access tokens (`ACCESS_TOKEN_EXPIRE_MINUTES=30` default in `backend/app/core/config.py`) and refresh tokens (`REFRESH_TOKEN_EXPIRE_DAYS=7`) signed with `HS256`, carrying `sub`, `role`, `sid` (`session_id`), `jti`, `iat`, `exp`, and `type` (`"access"` / `"refresh"` / `"password_reset"`).
  - `hash_token()` stores SHA-256 digests rather than raw tokens.
- **Web Client Token Handling (`frontend/src/lib/apollo-client.ts`, `frontend/src/lib/auth.ts`):**
  - `apollo-client.ts` injects `Authorization: Bearer <token>` from `inMemoryAccessToken` (with `sessionStorage` / legacy `localStorage` fallback) and sets `credentials: "include"`.
  - `clearAuthSession()` wipes in-memory, `sessionStorage`, and `localStorage` keys on logout.
- **Android Client Token Storage (`apps/chemist-android/.../data/local/TokenStore.kt`):**
  - `EncryptedTokenStore` uses AndroidX `MasterKey.KeyScheme.AES256_GCM` and `EncryptedSharedPreferences` (`AES256_SIV` keys, `AES256_GCM` values), with `clear()` wiping persisted tokens.

### Residual Gaps & Hardening Required Before Production
1. **Browser Storage XSS Exposure:** `frontend/src/lib/auth.ts` persists `access_token` in `sessionStorage` (and `apollo-client.ts` still reads `localStorage` fallback). Move web sessions to `HttpOnly; Secure; SameSite=Lax` cookies or a Next.js BFF before production.
2. **GraphQL Rate Limiting & Account Lockout:** Login, registration, and password-reset mutations lack distributed Redis rate limiting and progressive lockout thresholds.
3. **Admin/SuperAdmin MFA (TOTP):** No 2FA/TOTP enrollment or enforcement exists for `SUPER_ADMIN` or `ADMIN` accounts.

---

## 2. Secrets, Configuration & HTTP/Transport Hardening

### Implemented Controls
- **Production Secret Validation (`backend/app/core/config.py`):**
  - `Settings.validate_production_secrets()` rejects `environment in {"prod", "production"}` if `secret_key` is `< 32` chars or contains any `_PLACEHOLDER_SECRET_MARKERS` (`"dev-only"`, `"replace-with"`, `"change-me"`, `"changeme"`, `"placeholder"`, `"insecure"`, `"openssl-rand"`), blocking `.env.example`'s `SECRET_KEY=replace-with-openssl-rand-hex-32`.
  - Also validates `DATABASE_URL` password against `_WEAK_DB_PASSWORDS` (`""`, `"password"`, `"postgres"`, `"pharmacy"`) and placeholder markers.
- **GraphiQL & CORS (`backend/app/graphql/schema.py`, `backend/app/main.py`):**
  - `schema.py` L1997 sets `graphql_ide="graphiql" if settings.environment.lower() != "production" else None`, disabling GraphiQL in production.
  - `main.py` configures `CORSMiddleware` with explicit `settings.cors_origins`, `allow_methods=["GET", "POST", "OPTIONS"]`, and `allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"]`.
- **HTTP Security Headers & Request Tracing (`backend/app/core/middleware/`):**
  - `SecurityHeadersMiddleware` (`security_headers.py`) sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`, and `Cache-Control: no-store`.
  - `RequestIDMiddleware` (`request_id.py`) propagates/generates `X-Request-ID` via `ContextVar`.

### Residual Gaps
1. **TLS Termination & Edge WAF:** `infra/nginx/pharmacy-fantasy.conf` and `docker-compose.yml` do not yet terminate TLS/HSTS or restrict backend/frontend ports behind Nginx.
2. **GraphQL Query Depth / Complexity Limits:** Strawberry schema does not enforce query depth or complexity limits against deeply nested DoS queries.

---

## 3. Authorization, Tenant Isolation & Business Safeguards

### Implemented Controls
- **Server-Side RBAC & Object-Level Guards (`backend/app/core/permissions.py`, `backend/app/graphql/schema.py`):**
  - `Role` enum defines `SUPER_ADMIN`, `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`, and `SUPPLIER`.
  - `can_manage_role()` and `can_modify_user()` enforce the Operations Admin ceiling (`ADMIN` cannot create, assign, or modify `SUPER_ADMIN`).
  - `require_chemist_access()`, `require_supplier_access()`, and `require_delivery_access()` enforce object-level ownership; `schema.py` catches `PermissionDeniedError` across resolvers.
- **Inventory, Order & Financial Safeguards (`backend/app/services/*`):**
  - `inventory_service.py`: `allocate_fefo()` uses `SELECT ... FOR UPDATE`, excludes `is_quarantined` and `is_recalled` batches, and enforces `expiry_date > current_date`.
  - `order_service.py`: enforces `idempotency_key` (`IdempotencyKey` table), `ShopkeeperStatus.APPROVED`, credit-limit checks, and row locking.
  - `ledger_service.py`: enforces `idempotency_key` deduplication on payments, advance payments, and supplier ledger entries, and writes `AuditEvent` records.
  - `invoice_service.py` & `returns_service.py`: preserve immutable posted invoices (`assert_invoice_mutable` / credit-note reversal pattern) and quarantine returned stock by default.

---

## 4. Private Object Storage & File Upload Security

### Implemented Controls (`backend/app/integrations/storage/object_storage.py`)
- `validate_upload()` enforces `ALLOWED_MIME_TYPES` (`image/png`, `image/jpeg`, `image/webp`, `application/pdf`) and positive bounded size (`DEFAULT_MAX_BYTES = 10 MiB`).
- `generate_private_object_key()` sanitizes path segments (`_SAFE_SEGMENT_RE`) and strips traversal/leading dots under `private/{category}/{owner_id}/{uuid}-{name}`.
- `generate_signed_url()` / `verify_signed_url()` use HMAC-SHA256 with `hmac.compare_digest` and expiration timestamps.

### Residual Gaps
1. **Content-Type Spoofing & Malware Scanning:** `validate_upload()` checks declared `mime_type` string only; magic-byte inspection and ClamAV/antivirus scanning are not yet wired.
2. **Backing S3/MinIO Bucket:** `object_storage.py` provides key/URL primitives; live S3/MinIO bucket upload/download endpoints and private bucket policies remain to be provisioned in infra.
