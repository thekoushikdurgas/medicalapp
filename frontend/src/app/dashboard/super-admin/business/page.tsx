"use client";

import { JsonReportPanel } from "@/components/screens/SuperAdminPage";
import { SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <JsonReportPanel
      screenId="SA-02"
      title="Business overview"
      subtitle="Sales summary from posted invoices"
      document={SALES_SUMMARY_REPORT_QUERY}
      dataKey="salesSummaryReport"
    />
  );
}
