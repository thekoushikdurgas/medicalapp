"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { INVOICE_RETURNS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-36"
      title="Invoice returns"
      subtitle="Posted invoice returns"
      document={INVOICE_RETURNS_QUERY}
      variables={{ limit: 50 }}
      dataKey="invoiceReturns"
      columns={[
        { key: "num", label: "Return" },
        { key: "refund", label: "Refund", align: "right" },
        { key: "status", label: "Restock" },
        { key: "reason", label: "Reason" },
      ]}
      mapRow={(r: any) => ({
        num: r.returnNumber,
        refund: `₹${Number(r.grandRefund).toLocaleString("en-IN")}`,
        status: r.restockStatus,
        reason: r.reason || "—",
      })}
    />
  );
}
