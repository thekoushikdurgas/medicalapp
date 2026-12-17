"use client";

import Link from "next/link";
import { DeliveryBoyQueryTable } from "@/components/screens/DeliveryBoyPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { MY_DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyQueryTable
      screenId="DB-02"
      title="Assigned deliveries"
      subtitle="Active assignments"
      document={MY_DELIVERIES_QUERY}
      dataKey="myDeliveries"
      filterRows={(rows) => rows.filter((d) => !["DELIVERED", "FAILED"].includes(d.status))}
      columns={[
        { key: "order", label: "Order" },
        { key: "shop", label: "Shop" },
        { key: "area", label: "Area" },
        { key: "status", label: "Status" },
        { key: "go", label: "" },
      ]}
      mapRow={(d: any) => ({
        order: d.orderNumber || d.orderId.slice(0, 8),
        shop: d.shopName || "—",
        area: d.area || "—",
        status: <StatusBadge status={d.status} />,
        go: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">Details</Link>,
      })}
      emptyTitle="No assigned deliveries"
    />
  );
}
