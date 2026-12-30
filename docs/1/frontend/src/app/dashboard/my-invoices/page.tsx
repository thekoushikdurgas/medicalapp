"use client";

import Link from "next/link";
import { ChemistQueryTable } from "@/components/screens/ChemistPage";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { INVOICES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistQueryTable
      screenId="RS-20"
      title="Invoice list"
      subtitle="Your GST invoices"
      document={INVOICES_QUERY}
      dataKey="invoices"
      columns={[
        { key: "num", label: "Invoice" },
        { key: "total", label: "Total", align: "right" },
        { key: "status", label: "Status" },
        { key: "go", label: "" },
      ]}
      mapRow={(i: any) => ({
        num: i.invoiceNumber,
        total: `₹${Number(i.grandTotal).toLocaleString("en-IN")}`,
        status: <StatusBadge status={i.status} />,
        go: <Link href={`/dashboard/my-invoices/${i.id}`} className="text-light-primary">Open</Link>,
      })}
    />
  );
}
