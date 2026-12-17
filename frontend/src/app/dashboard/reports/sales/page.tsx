"use client";

import { OpsJsonReportPanel } from "@/components/screens/OpsAdminPage";
import { SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsJsonReportPanel
      screenId="OA-21"
      title="Sales reports"
      subtitle="Posted invoice summary"
      document={SALES_SUMMARY_REPORT_QUERY}
      dataKey="salesSummaryReport"
    />
  );
}
