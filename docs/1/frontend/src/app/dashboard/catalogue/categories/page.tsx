"use client";

import Link from "next/link";
import { ChemistQueryTable } from "@/components/screens/ChemistPage";
import { CATEGORIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistQueryTable
      screenId="RS-04"
      title="Category listing"
      subtitle="Browse by category"
      document={CATEGORIES_QUERY}
      variables={{ limit: 100 }}
      dataKey="categories"
      columns={[
        { key: "name", label: "Category" },
        { key: "order", label: "Order" },
        { key: "go", label: "" },
      ]}
      mapRow={(c: any) => ({
        name: c.name,
        order: c.displayOrder,
        go: <Link href={`/dashboard/catalogue?category=${encodeURIComponent(c.name)}`} className="text-light-primary">View</Link>,
      })}
    />
  );
}
