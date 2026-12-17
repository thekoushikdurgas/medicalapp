"use client";

import Link from "next/link";
import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { SHOPKEEPERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-09"
      title="Retailer directory"
      subtitle="Chemist profiles"
      document={SHOPKEEPERS_QUERY}
      variables={{ limit: 50 }}
      dataKey="shopkeepers"
      columns={[
        { key: "shop", label: "Shop" },
        { key: "owner", label: "Owner" },
        { key: "status", label: "Status" },
        { key: "credit", label: "Credit" },
        { key: "out", label: "Outstanding" },
      ]}
      mapRow={(r: any) => ({
        shop: <Link href={`/dashboard/super-admin/retailers/${r.id}`} className="text-light-primary">{r.shopName}</Link>,
        owner: r.ownerName,
        status: <StatusBadge status={r.verificationStatus} />,
        credit: r.creditLimit,
        out: r.outstandingBalance,
      })}
    />
  );
}
