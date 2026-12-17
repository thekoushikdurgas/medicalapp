"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { CUSTOMER_OUTSTANDING_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-16"
      title="Financial overview"
      subtitle="Customer outstanding"
      document={CUSTOMER_OUTSTANDING_QUERY}
      variables={{ limit: 50 }}
      dataKey="customerOutstanding"
      columns={[
        { key: "shop", label: "Shop" },
        { key: "owner", label: "Owner" },
        { key: "credit", label: "Credit" },
        { key: "out", label: "Outstanding" },
      ]}
      mapRow={(r: any) => ({
        shop: r.shopName,
        owner: r.ownerName,
        credit: r.creditLimit,
        out: r.outstandingBalance,
      })}
    />
  );
}
