"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { TAX_CONFIGURATIONS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-22"
      title="Tax settings"
      subtitle="tax_configurations"
      document={TAX_CONFIGURATIONS_QUERY}
      variables={{ limit: 50 }}
      dataKey="taxConfigurations"
      columns={[
        { key: "name", label: "Name" },
        { key: "hsn", label: "HSN" },
        { key: "cgst", label: "CGST" },
        { key: "sgst", label: "SGST" },
        { key: "igst", label: "IGST" },
        { key: "from", label: "From" },
      ]}
      mapRow={(t: any) => ({
        name: t.name,
        hsn: t.hsnCode || "—",
        cgst: t.cgstRate,
        sgst: t.sgstRate,
        igst: t.igstRate,
        from: t.effectiveFrom,
      })}
    />
  );
}
