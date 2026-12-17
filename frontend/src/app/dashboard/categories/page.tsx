"use client";

import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { CATEGORIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-06"
      title="Categories"
      subtitle="Product category master"
      document={CATEGORIES_QUERY}
      variables={{ limit: 100 }}
      dataKey="categories"
      columns={[
        { key: "name", label: "Name" },
        { key: "order", label: "Order" },
        { key: "active", label: "Active" },
      ]}
      mapRow={(c: any) => ({
        name: c.name,
        order: c.displayOrder,
        active: c.isActive ? "Yes" : "No",
      })}
      emptyTitle="No categories"
      emptyDescription="Seed categories or sync from catalogue."
    />
  );
}
