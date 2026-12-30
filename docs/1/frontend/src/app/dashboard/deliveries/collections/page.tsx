"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PAYMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Collection summary" subtitle="DB-18">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(PAYMENTS_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "network-only",
  });
  const rows = (data?.payments || []).filter((p: any) =>
    ["CASH", "UPI"].includes(String(p.paymentMethod).toUpperCase())
  );
  const cash = rows.filter((p: any) => p.paymentMethod === "CASH").reduce((s: number, p: any) => s + Number(p.amount), 0);
  const upi = rows.filter((p: any) => p.paymentMethod === "UPI").reduce((s: number, p: any) => s + Number(p.amount), 0);
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={3} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      <div className="grid grid-cols-2 gap-space-3">
        <div className="border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption">Cash</p><p className="font-headline text-headline-md">₹{cash.toLocaleString("en-IN")}</p></div>
        <div className="border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption">UPI</p><p className="font-headline text-headline-md">₹{upi.toLocaleString("en-IN")}</p></div>
      </div>
      {!loading && !rows.length ? <EmptyState title="No collections yet" /> : null}
      {rows.length ? (
        <DataTable
          columns={[
            { key: "num", label: "Payment" },
            { key: "method", label: "Method" },
            { key: "amount", label: "Amount", align: "right" },
            { key: "status", label: "Status" },
          ]}
          rows={rows.map((p: any) => ({
            num: p.paymentNumber,
            method: p.paymentMethod,
            amount: `₹${Number(p.amount).toLocaleString("en-IN")}`,
            status: p.status,
          }))}
        />
      ) : null}
      <Link href="/dashboard/deliveries/handover" className="font-label text-label-md text-light-primary">Handover summary</Link>
    </div>
  );
}
