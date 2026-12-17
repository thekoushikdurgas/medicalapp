"use client";

import Link from "next/link";
import { OpsAdminQueryTable } from "@/components/screens/OpsAdminPage";
import { CHALLAN_RETURNS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminQueryTable
      screenId="WH-32"
      title="Challan returns"
      subtitle="Returned delivery challans"
      document={CHALLAN_RETURNS_QUERY}
      variables={{ limit: 50 }}
      dataKey="challanReturns"
      columns={[
        { key: "num", label: "Return" },
        { key: "challan", label: "Challan" },
        { key: "reason", label: "Reason" },
        { key: "status", label: "Disposition" },
      ]}
      mapRow={(r: any) => ({
        num: r.returnNumber,
        challan: <Link href={`/dashboard/challans/${r.challanId}`} className="text-light-primary">{r.challanId.slice(0, 8)}</Link>,
        reason: r.reason,
        status: r.dispositionStatus,
      })}
    />
  );
}
