# Security baseline

- Secrets must come from environment/secret manager; `.env` is never committed.
- Use TLS in every non-local environment. Restrict CORS to exact trusted origins.
- Access tokens are short-lived. Refresh rotation/revocation is a required next task before production.
- Hash passwords using the configured password-hashing library; never log credentials or tokens.
- Enforce role and object-level authorization in the API/service layer, not only in UI navigation.
- Admin cannot create, assign, or modify Super Admin accounts.
- Retail users may only access their own orders, invoices, payments and ledger.
- Never expose purchase rate, margin, internal notes or exact warehouse quantity to retail users.
- Validate uploads, store them privately, and serve via short-lived signed URLs when object storage is added.
- Record immutable audit events for role, inventory, pricing, order, invoice, payment and return changes.
- Financial corrections must use reversal/credit-note records; do not silently overwrite posted documents.
- Run dependency scanning, secret scanning, SAST, DAST and authorization tests in CI before release.

This starter is not production-ready until refresh-token lifecycle, rate limiting, MFA policy, audit log persistence, upload scanning, backups and security review are completed.
