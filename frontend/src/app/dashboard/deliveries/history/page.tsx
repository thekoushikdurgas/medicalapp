"use client";

import Link from "next/link";
import { DeliveryBoyQueryTable } from "@/components/screens/DeliveryBoyPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { MY_DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyQueryTable
      screenId="DB-20 / OA-16"
      title="Delivery history"
      subtitle="Delivered and failed"
      document={MY_DELIVERIES_QUERY}
      dataKey="myDeliveries"
      filterRows={(rows) => rows.filter((d) => ["DELIVERED", "FAILED"].includes(d.status))}
      columns={[
        { key: "order", label: "Order" },
        { key: "shop", label: "Shop" },
        { key: "status", label: "Status" },
        { key: "when", label: "Completed" },
        { key: "go", label: "" },
      ]}
      mapRow={(d: any) => ({
        order: d.orderNumber || d.orderId.slice(0, 8),
        shop: d.shopName || "—",
        status: <StatusBadge status={d.status} />,
        when: d.deliveredAt || d.failedAt
          ? new Date(d.deliveredAt || d.failedAt).toLocaleString()
          : "—",
        go: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">Open</Link>,
      })}
      emptyTitle="No completed deliveries yet"
      emptyDescription="History fills as POD or failed attempts are recorded."
    />
  );
}
