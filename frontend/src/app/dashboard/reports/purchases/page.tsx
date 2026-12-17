"use client";

import Link from "next/link";
import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { PURCHASE_ORDERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="OA-22"
      title="Purchase reports"
      subtitle="Purchase orders"
      document={PURCHASE_ORDERS_QUERY}
      dataKey="purchaseOrders"
      columns={[
        { key: "po", label: "PO" },
        { key: "status", label: "Status" },
        { key: "total", label: "Total" },
        { key: "supplier", label: "Supplier" },
      ]}
      mapRow={(po: any) => ({
        po: <Link href={`/dashboard/purchases/${po.id}`} className="text-light-primary">{po.poNumber}</Link>,
        status: <StatusBadge status={po.status} />,
        total: po.totalAmount,
        supplier: po.supplierId,
      })}
    />
  );
}
