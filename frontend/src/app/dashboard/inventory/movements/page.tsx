"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { STOCK_MOVEMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-21"
      title="Stock movement"
      subtitle="Inventory ledger movements"
      document={STOCK_MOVEMENTS_QUERY}
      variables={{ limit: 100 }}
      dataKey="stockMovements"
      columns={[
        { key: "type", label: "Type" },
        { key: "delta", label: "Delta", align: "right" },
        { key: "before", label: "Before", align: "right" },
        { key: "after", label: "After", align: "right" },
        { key: "when", label: "When" },
      ]}
      mapRow={(m: any) => ({
        type: m.movementType,
        delta: m.quantityDelta,
        before: m.beforeQty ?? "—",
        after: m.afterQty ?? "—",
        when: m.createdAt ? new Date(m.createdAt).toLocaleString() : "—",
      })}
    />
  );
}
