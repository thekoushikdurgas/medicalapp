"use client";

import Link from "next/link";
import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { PURCHASE_ORDERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-04"
      title="Purchase analytics"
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
        status: po.status,
        total: po.totalAmount,
        supplier: po.supplierId,
      })}
    />
  );
}
