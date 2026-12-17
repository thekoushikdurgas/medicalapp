"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { CREDIT_NOTES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-37"
      title="Credit notes"
      subtitle="Posted credit notes"
      document={CREDIT_NOTES_QUERY}
      variables={{ limit: 50 }}
      dataKey="creditNotes"
      columns={[
        { key: "num", label: "Credit note" },
        { key: "total", label: "Total", align: "right" },
        { key: "date", label: "Issue date" },
        { key: "reason", label: "Reason" },
      ]}
      mapRow={(c: any) => ({
        num: c.creditNoteNumber,
        total: `₹${Number(c.grandTotal).toLocaleString("en-IN")}`,
        date: c.issueDate,
        reason: c.reason,
      })}
    />
  );
}
