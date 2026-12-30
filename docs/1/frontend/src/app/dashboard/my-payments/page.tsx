"use client";

import { ChemistQueryTable } from "@/components/screens/ChemistPage";
import { PAYMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistQueryTable
      screenId="RS-23"
      title="Payment history"
      subtitle="Your recorded payments"
      document={PAYMENTS_QUERY}
      variables={{ limit: 50 }}
      dataKey="payments"
      columns={[
        { key: "num", label: "Payment" },
        { key: "amount", label: "Amount", align: "right" },
        { key: "method", label: "Method" },
        { key: "status", label: "Status" },
        { key: "when", label: "Paid at" },
      ]}
      mapRow={(p: any) => ({
        num: p.paymentNumber,
        amount: `₹${Number(p.amount).toLocaleString("en-IN")}`,
        method: p.paymentMethod,
        status: p.status,
        when: p.paidAt ? new Date(p.paidAt).toLocaleString() : "—",
      })}
    />
  );
}
