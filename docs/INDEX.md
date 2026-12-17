# Documentation Index

This directory is the working documentation set for Pharmacy Fantasy. The source/reference documents supplied with the project are retained under `docs/reference/`; this index links the normalized implementation guidance.

## Start here

| Document | Purpose |
|---|---|
| [Product requirements](PRODUCT_REQUIREMENTS.md) | Product scope, actors, capabilities and acceptance principles |
| [Business workflows](BUSINESS_WORKFLOWS.md) | End-to-end operational workflows and state transitions |
| [Architecture](ARCHITECTURE.md) | Runtime topology, boundaries and core invariants |
| [Implementation plan](IMPLEMENTATION_PLAN.md) | Sequenced implementation approach |
| [Implementation status](IMPLEMENTATION_STATUS.md) | Scaffold vs implemented vs verified status |
| [Decisions and open questions](DECISIONS_AND_OPEN_QUESTIONS.md) | Accepted baselines and unresolved business policies |
| [Glossary](GLOSSARY.md) | Domain vocabulary and abbreviations |

## Product and domain

- [Catalogue and pricing](domains/CATALOGUE_AND_PRICING.md)
- [Supplier and procurement](domains/SUPPLIERS_AND_PROCUREMENT.md)
- [Inventory and batch control](domains/INVENTORY_AND_BATCHES.md)
- [Orders and fulfilment](domains/ORDERS_AND_FULFILMENT.md)
- [Delivery and proof of delivery](domains/DELIVERY_AND_POD.md)
- [Invoicing, payments and ledger](domains/FINANCE_AND_LEDGER.md)
- [Returns and credit notes](domains/RETURNS_AND_CREDIT_NOTES.md)
- [Compliance considerations](domains/COMPLIANCE_CONSIDERATIONS.md)
- [Notifications](domains/NOTIFICATIONS.md)

## Engineering

- [Backend engineering](../docs/reference/backend.md)
- [Frontend engineering](../docs/reference/frontend.md)
- [Android app guide](ANDROID_APP.md)
- [API conventions](api/GRAPHQL_CONVENTIONS.md)
- [Database guide](DATABASE_GUIDE.md)
- [ERD](database/ERD.md)
- [Design system and UX](DESIGN_SYSTEM.md)
- [Accessibility](ACCESSIBILITY.md)
- [Localization](LOCALIZATION.md)

## Security, quality and operations

- [Security policy](../SECURITY.md)
- [Threat model](security/THREAT_MODEL.md)
- [Data handling and privacy](security/DATA_HANDLING.md)
- [Test strategy](testing/TEST_STRATEGY.md)
- [Release checklist](RELEASE_CHECKLIST.md)
- [Local development](runbooks/LOCAL_DEVELOPMENT.md) — includes Windows `start.bat`
- [AWS staging (EC2 + Amplify)](runbooks/STAGING_AWS.md)
- [Backup and restore](runbooks/DATABASE_BACKUP_RESTORE.md)
- [Incident response](runbooks/INCIDENT_RESPONSE.md)
- [Monitoring and alerts](runbooks/MONITORING_AND_ALERTS.md)
- [Deployment guide](../docs/reference/DEPLOYMENT.md)

## Architecture decision records

- [ADR 0001 — Modular monolith](adr/0001-modular-monolith.md)
- [ADR 0002 — PostgreSQL as primary database](adr/0002-postgresql-as-primary-database.md)
- [ADR 0003 — FEFO batch allocation](adr/0003-fefo-batch-allocation.md)

## Source references

The following files are preserved from the supplied project documentation. Treat them as source specifications and consult the normalized docs above for implementation guidance:
- `reference/PROJECT.md`
- `reference/ROLES.md`
- `reference/DATABASE.md`
- `reference/API.md`
- `reference/backend.md`
- `reference/frontend.md`
- `reference/pages.md`
- `reference/DEPLOYMENT.md`
- `reference/TODO.md`
- `reference/INDEX.md`
- `reference/ui_ux_audit.md`

If source documents conflict, do not silently merge them. Record the conflict in [Decisions and open questions](DECISIONS_AND_OPEN_QUESTIONS.md) and seek product-owner confirmation.
