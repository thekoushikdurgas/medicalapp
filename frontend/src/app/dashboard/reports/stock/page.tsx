"use client";

import { OpsJsonReportPanel } from "@/components/screens/OpsAdminPage";
import { INVENTORY_HEALTH_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsJsonReportPanel
      screenId="OA-23"
      title="Stock reports"
      subtitle="Inventory health"
      document={INVENTORY_HEALTH_REPORT_QUERY}
      dataKey="inventoryHealthReport"
    />
  );
}
