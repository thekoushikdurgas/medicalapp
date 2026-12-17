"use client";

import Link from "next/link";
import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { SUPPLIERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-15"
      title="Supplier directory"
      subtitle="Approved and pending suppliers"
      document={SUPPLIERS_QUERY}
      variables={{ limit: 50 }}
      dataKey="suppliers"
      columns={[
        { key: "code", label: "Code" },
        { key: "name", label: "Business" },
        { key: "status", label: "Status" },
        { key: "active", label: "Active" },
      ]}
      mapRow={(s: any) => ({
        code: s.code,
        name: s.businessName,
        status: s.verificationStatus,
        active: s.isActive ? "Yes" : "No",
      })}
      actions={
        <Link href="/dashboard/purchases/create" className="font-label text-label-md text-light-primary">
          New purchase
        </Link>
      }
    />
  );
}
