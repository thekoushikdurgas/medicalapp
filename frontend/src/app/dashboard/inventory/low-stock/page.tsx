"use client";

import Link from "next/link";
import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { LOW_STOCK_ALERTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-20"
      title="Low stock"
      subtitle="Batches at or below threshold"
      document={LOW_STOCK_ALERTS_QUERY}
      variables={{ threshold: 20 }}
      dataKey="lowStockAlerts"
      columns={[
        { key: "batch", label: "Batch" },
        { key: "avail", label: "Available", align: "right" },
        { key: "product", label: "Product" },
      ]}
      mapRow={(b: any) => ({
        batch: <Link href={`/dashboard/batches/${b.id}`} className="text-light-primary">{b.batchNumber}</Link>,
        avail: b.quantityAvailable,
        product: <Link href={`/dashboard/products/${b.productId}`} className="text-light-primary">{b.productId.slice(0, 8)}</Link>,
      })}
      emptyTitle="No low-stock alerts"
    />
  );
}
