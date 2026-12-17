"use client";

import { JsonReportPanel } from "@/components/screens/SuperAdminPage";
import { SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <JsonReportPanel
      screenId="SA-03"
      title="Sales analytics"
      subtitle="Invoice rows and GST totals"
      document={SALES_SUMMARY_REPORT_QUERY}
      dataKey="salesSummaryReport"
    />
  );
}
