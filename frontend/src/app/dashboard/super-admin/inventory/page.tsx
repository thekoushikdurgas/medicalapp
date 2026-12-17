"use client";

import { JsonReportPanel } from "@/components/screens/SuperAdminPage";
import { INVENTORY_HEALTH_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <JsonReportPanel
      screenId="SA-05"
      title="Inventory overview"
      subtitle="Batch health from live stock"
      document={INVENTORY_HEALTH_REPORT_QUERY}
      dataKey="inventoryHealthReport"
    />
  );
}
