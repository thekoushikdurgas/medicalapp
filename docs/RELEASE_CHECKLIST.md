# Release Checklist

## Product and operations
- [ ] Scope and acceptance criteria approved.
- [ ] No unresolved critical business-policy question is embedded in code.
- [ ] User guide and release notes updated.
- [ ] Support and warehouse teams briefed.

## Security
- [ ] RBAC and object-level access tests pass.
- [ ] No secrets or real customer data in artifacts.
- [ ] Upload validation and private object access verified.
- [ ] Rate limiting and abuse protections reviewed.
- [ ] Audit events verified for sensitive operations.

## Data
- [ ] Alembic migration reviewed and tested.
- [ ] Backup completed and restore procedure available.
- [ ] Stock and ledger invariants checked.
- [ ] No destructive migration without an approved plan.

## Quality
- [ ] Backend tests pass.
- [ ] Frontend lint, typecheck and production build pass.
- [ ] Android build and critical UI tests pass when Android changed.
- [ ] End-to-end critical paths pass.
- [ ] Accessibility and responsive checks completed.

## Deployment
- [ ] Environment variables and secrets configured securely.
- [ ] Health checks and dashboards operational.
- [ ] Migration and rollback/forward-fix plan prepared.
- [ ] Error logs reviewed after deployment.
- [ ] Smoke tests completed.
- [ ] Release commit, timestamp and verification evidence recorded.
