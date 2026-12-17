"use client";

import Link from "next/link";
import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ORDERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-07"
      title="Order monitoring"
      subtitle="All orders"
      document={ORDERS_QUERY}
      dataKey="orders"
      columns={[
        { key: "order", label: "Order" },
        { key: "chemist", label: "Chemist" },
        { key: "status", label: "Status" },
        { key: "net", label: "Net" },
      ]}
      mapRow={(o: any) => ({
        order: <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link>,
        chemist: o.shopName || "—",
        status: <StatusBadge status={o.status} />,
        net: o.netAmount,
      })}
    />
  );
}
