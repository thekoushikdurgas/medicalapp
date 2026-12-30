"use client";

import Link from "next/link";
import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-08"
      title="Delivery monitoring"
      subtitle="Assignments"
      document={DELIVERIES_QUERY}
      variables={{ limit: 50 }}
      dataKey="deliveries"
      columns={[
        { key: "id", label: "Assignment" },
        { key: "order", label: "Order" },
        { key: "rider", label: "Rider" },
        { key: "status", label: "Status" },
      ]}
      mapRow={(d: any) => ({
        id: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">{d.id.slice(0, 8)}</Link>,
        order: d.orderId.slice(0, 8),
        rider: d.deliveryBoyId.slice(0, 8),
        status: <StatusBadge status={d.status} />,
      })}
    />
  );
}
