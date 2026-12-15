# Access Control Matrix — Pharmacy Fantasy

> **Source of Truth:** `backend/app/core/permissions.py`, `backend/app/graphql/schema.py`, `backend/app/services/*`.
> **Rule:** RBAC and object-level ownership are enforced server-side in `permissions.py` and service/resolver layers; frontend navigation (`frontend/src/lib/auth.ts`) is UX-only.

---

## 1. Role Hierarchy & User Management (`permissions.py`)

| Actor Role | Create/Assign `SUPER_ADMIN` | Create/Assign `ADMIN`, `WAREHOUSE`, `DELIVERY`, `SHOPKEEPER`, `SUPPLIER` | Modify/Deactivate `SUPER_ADMIN` | Modify/Deactivate Non-`SUPER_ADMIN` |
|---|---|---|---|---|
| `SUPER_ADMIN` | Allowed | Allowed | Allowed | Allowed |
| `ADMIN` (Operations Admin) | **Denied** (`PermissionDeniedError`) | Allowed | **Denied** (`can_modify_user` returns `False`) | Allowed |
| `WAREHOUSE` | Denied | Denied | Denied | Denied |
| `DELIVERY` | Denied | Denied | Denied | Denied |
| `SHOPKEEPER` | Denied | Self-registration only (`PENDING` status) | Denied | Denied |
| `SUPPLIER` (External) | Denied | Denied | Denied | Denied |

---

## 2. Domain & Object-Level Access Matrix

| Capability / Resource | `SUPER_ADMIN` | `ADMIN` | `WAREHOUSE` | `DELIVERY` | `SHOPKEEPER` | `SUPPLIER` | Server Enforcement |
|---|---|---|---|---|---|---|---|
| **Catalogue (`products`)** | Read/Write | Read/Write | Read/Write | Denied | Read (coarse `availability` only; no cost/exact qty) | Denied | `schema.py` (`ProductType`) |
| **Batches & Purchase Cost (`stockBatches`)** | Read/Write | Read/Write | Read/Write | Denied | **Denied** | **Denied** | `permissions.py`, `inventory_service.py` |
| **Stock Adjustments / Quarantine / Recall** | Allowed | Allowed | Allowed | Denied | Denied | Denied | `inventory_service.py` |
| **Orders (`placeOrder`)** | Staff view | Staff view | Confirm/Pick/Pack | Denied | **Own orders only** (must be `APPROVED`) | Denied | `order_service.py`, `require_chemist_access` |
| **Deliveries & POD** | All | All | Assign/View | **Assigned deliveries only** (`assigned_delivery_user_id == actor.id`) | Own order tracking | Denied | `delivery_service.py`, `require_delivery_access` |
| **Invoices, Payments, Advances & Ledger** | All | All | Generate/Record | Denied | **Own records only** | Denied | `invoice_service.py`, `ledger_service.py`, `require_chemist_access` |
| **Returns & Credit Notes** | All | All | Process (quarantined by default) | Denied | Own view | Denied | `returns_service.py` |
| **Supplier Offers, POs & Tenant Data** | All | All | Procurement/GRN | Denied | **Denied** | **Own supplier tenant only** (`supplier_id in user_supplier_ids`) | `supplier_service.py`, `procurement_service.py`, `require_supplier_access` |
| **Notifications (`myNotifications`, `markNotificationRead`)** | Own | Own | Own | Own | Own | Own | `notification_service.py` (`user_id == actor.id`) |
| **Private Object Storage (Signed URLs)** | Authorized | Authorized | Authorized | Assigned POD upload | Own KYC/invoices | Own KYC/offers | `object_storage.py` |
