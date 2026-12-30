"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { PAYMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="OA-20"
      title="Payment collection overview"
      subtitle="Recorded collections"
      document={PAYMENTS_QUERY}
      variables={{ limit: 50 }}
      dataKey="payments"
      columns={[
        { key: "num", label: "Payment" },
        { key: "amount", label: "Amount" },
        { key: "method", label: "Method" },
        { key: "status", label: "Status" },
        { key: "when", label: "Paid at" },
      ]}
      mapRow={(p: any) => ({
        num: p.paymentNumber,
        amount: p.amount,
        method: p.paymentMethod,
        status: <StatusBadge status={p.status} />,
        when: p.paidAt ? new Date(p.paidAt).toLocaleString() : "—",
      })}
    />
  );
}
