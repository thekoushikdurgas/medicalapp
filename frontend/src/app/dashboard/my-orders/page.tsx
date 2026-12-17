"use client";

import Link from "next/link";
import { ChemistQueryTable } from "@/components/screens/ChemistPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ORDERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistQueryTable
      screenId="RS-15"
      title="My orders"
      subtitle="Your placed orders"
      document={ORDERS_QUERY}
      dataKey="orders"
      columns={[
        { key: "order", label: "Order" },
        { key: "status", label: "Status" },
        { key: "amount", label: "Net", align: "right" },
        { key: "go", label: "" },
      ]}
      mapRow={(o: any) => ({
        order: o.orderNumber,
        status: <StatusBadge status={o.status} />,
        amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
        go: <Link href={`/dashboard/my-orders/${o.id}`} className="text-light-primary">Open</Link>,
      })}
      emptyTitle="No orders yet"
    />
  );
}
