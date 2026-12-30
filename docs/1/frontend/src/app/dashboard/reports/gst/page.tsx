"use client";

import { OpsJsonReportPanel } from "@/components/screens/OpsAdminPage";
import { SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsJsonReportPanel
      screenId="OA-24"
      title="GST reports"
      subtitle="Taxable value and tax from posted invoices"
      document={SALES_SUMMARY_REPORT_QUERY}
      dataKey="salesSummaryReport"
    />
  );
}
