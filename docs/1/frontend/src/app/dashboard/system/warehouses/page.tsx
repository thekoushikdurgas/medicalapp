"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { WAREHOUSES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-21"
      title="Warehouse / branch management"
      subtitle="warehouses"
      document={WAREHOUSES_QUERY}
      variables={{ limit: 50 }}
      dataKey="warehouses"
      columns={[
        { key: "code", label: "Code" },
        { key: "name", label: "Name" },
        { key: "city", label: "City" },
        { key: "gstin", label: "GSTIN" },
        { key: "flags", label: "Flags" },
      ]}
      mapRow={(w: any) => ({
        code: w.code,
        name: w.name,
        city: w.city || "—",
        gstin: w.gstin || "—",
        flags: <StatusBadge status={w.isDefault ? "DEFAULT" : w.isActive ? "ACTIVE" : "INACTIVE"} />,
      })}
    />
  );
}
