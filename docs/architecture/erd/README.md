# ERD overview: module dependencies

An arrow `A --> B` means a table in A has a foreign key to a table in B. Migrations run in the order shown in `docs/architecture/migration-plan.md`.

```mermaid
flowchart LR
  identity --> organisation
  platform --> identity
  platform --> organisation
  onboarding --> identity
  onboarding --> organisation
  onboarding --> platform
  credit --> identity
  credit --> onboarding
  catalogue --> identity
  catalogue --> onboarding
  catalogue --> organisation
  inventory --> catalogue
  inventory --> identity
  inventory --> organisation
  procurement --> catalogue
  procurement --> identity
  procurement --> inventory
  procurement --> organisation
  procurement --> platform
  orders --> catalogue
  orders --> identity
  orders --> inventory
  orders --> onboarding
  orders --> organisation
  finance --> catalogue
  finance --> identity
  finance --> inventory
  finance --> onboarding
  finance --> orders
  finance --> organisation
  finance --> platform
  delivery --> finance
  delivery --> identity
  delivery --> inventory
  delivery --> onboarding
  delivery --> orders
  delivery --> organisation
  delivery --> platform
  returns --> catalogue
  returns --> delivery
  returns --> finance
  returns --> identity
  returns --> inventory
  returns --> onboarding
  returns --> organisation
  comms --> identity
  comms --> onboarding
  comms --> orders
  comms --> organisation
  comms --> platform
  governance --> identity
  governance --> onboarding
  governance --> organisation
  governance --> platform
```

## Modules

- [organisation](organisation.md) (9 tables)
- [identity](identity.md) (11 tables)
- [platform](platform.md) (6 tables)
- [onboarding](onboarding.md) (10 tables)
- [credit](credit.md) (4 tables)
- [catalogue](catalogue.md) (8 tables)
- [inventory](inventory.md) (10 tables)
- [procurement](procurement.md) (5 tables)
- [orders](orders.md) (13 tables)
- [finance](finance.md) (10 tables)
- [delivery](delivery.md) (11 tables)
- [returns](returns.md) (6 tables)
- [comms](comms.md) (11 tables)
- [governance](governance.md) (4 tables)
