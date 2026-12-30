"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { MANUFACTURERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-07"
      title="Manufacturers"
      subtitle="Manufacturer directory"
      document={MANUFACTURERS_QUERY}
      variables={{ limit: 100 }}
      dataKey="manufacturers"
      columns={[
        { key: "name", label: "Name" },
        { key: "code", label: "Code" },
        { key: "country", label: "Country" },
        { key: "active", label: "Active" },
      ]}
      mapRow={(m: any) => ({
        name: m.name,
        code: m.shortCode || "—",
        country: m.country || "—",
        active: m.isActive ? "Yes" : "No",
      })}
    />
  );
}
