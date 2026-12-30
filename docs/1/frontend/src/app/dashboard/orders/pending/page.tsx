"use client";

import Link from "next/link";
import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { WAREHOUSE_QUEUE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-22"
      title="New orders queue"
      subtitle="PLACED / CONFIRMED / PICKING / PACKED"
      document={WAREHOUSE_QUEUE_QUERY}
      dataKey="warehouseQueue"
      columns={[
        { key: "order", label: "Order" },
        { key: "status", label: "Status" },
        { key: "amount", label: "Net", align: "right" },
      ]}
      mapRow={(o: any) => ({
        order: <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link>,
        status: o.status,
        amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
      })}
      emptyTitle="Queue empty"
    />
  );
}
