"use client";

import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { DataTable } from "@/components/ui/DataTable";

const MATRIX = [
  { capability: "Manage SUPER_ADMIN users", SUPER_ADMIN: "Yes", ADMIN: "No", WAREHOUSE: "No", DELIVERY: "No", SHOPKEEPER: "No" },
  { capability: "Create staff users", SUPER_ADMIN: "Yes", ADMIN: "Yes*", WAREHOUSE: "No", DELIVERY: "No", SHOPKEEPER: "No" },
  { capability: "Approve chemists / credit", SUPER_ADMIN: "Yes", ADMIN: "Yes", WAREHOUSE: "No", DELIVERY: "No", SHOPKEEPER: "No" },
  { capability: "FEFO allocate / pick / pack", SUPER_ADMIN: "Yes", ADMIN: "Yes", WAREHOUSE: "Yes", DELIVERY: "No", SHOPKEEPER: "No" },
  { capability: "Delivery POD", SUPER_ADMIN: "Yes", ADMIN: "Yes", WAREHOUSE: "No", DELIVERY: "Yes", SHOPKEEPER: "No" },
  { capability: "Place chemist orders", SUPER_ADMIN: "No", ADMIN: "No", WAREHOUSE: "No", DELIVERY: "No", SHOPKEEPER: "Yes†" },
  { capability: "Exact cost / margin", SUPER_ADMIN: "Yes", ADMIN: "Yes", WAREHOUSE: "Limited", DELIVERY: "No", SHOPKEEPER: "No" },
];

export default function Page() {
  return (
    <SuperAdminGate title="Permission management" subtitle="SA-15 · Server RBAC matrix (read-only)">
      {() => (
        <div className="space-y-space-4">
          <p className="font-body text-body-md text-light-on-surface-secondary">
            Permissions are enforced in domain services, not editable per-toggle in V1. *Admin cannot create SUPER_ADMIN. †Only approved chemists.
          </p>
          <DataTable
            columns={[
              { key: "capability", label: "Capability" },
              { key: "SUPER_ADMIN", label: "Super Admin" },
              { key: "ADMIN", label: "Admin" },
              { key: "WAREHOUSE", label: "Warehouse" },
              { key: "DELIVERY", label: "Delivery" },
              { key: "SHOPKEEPER", label: "Shopkeeper" },
            ]}
            rows={MATRIX}
          />
        </div>
      )}
    </SuperAdminGate>
  );
}
