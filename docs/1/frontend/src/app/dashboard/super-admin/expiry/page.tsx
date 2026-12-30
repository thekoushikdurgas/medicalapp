"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { EXPIRY_ALERTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-06"
      title="Expiry overview"
      subtitle="Batches nearing expiry"
      document={EXPIRY_ALERTS_QUERY}
      variables={{ daysAhead: 90 }}
      dataKey="expiryAlerts"
      columns={[
        { key: "batch", label: "Batch" },
        { key: "expiry", label: "Expiry" },
        { key: "qty", label: "Available" },
        { key: "status", label: "Quality" },
      ]}
      mapRow={(b: any) => ({
        batch: b.batchNumber,
        expiry: b.expiryDate,
        qty: b.quantityAvailable,
        status: b.qualityStatus,
      })}
    />
  );
}
