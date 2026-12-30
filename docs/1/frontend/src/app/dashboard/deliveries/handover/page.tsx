"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { MY_DELIVERIES_QUERY, PAYMENTS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Handover summary" subtitle="DB-19">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const deliveries = useQuery(MY_DELIVERIES_QUERY, { fetchPolicy: "network-only" });
  const payments = useQuery(PAYMENTS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const loading = deliveries.loading || payments.loading;
  const error = deliveries.error || payments.error;
  const done = (deliveries.data?.myDeliveries || []).filter((d: any) =>
    ["DELIVERED", "FAILED"].includes(d.status)
  );
  const cashRows = (payments.data?.payments || []).filter((p: any) => p.paymentMethod === "CASH");
  const cashTotal = cashRows.reduce((s: number, p: any) => s + Number(p.amount), 0);
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => { deliveries.refetch(); payments.refetch(); }} /> : null}
      <p className="font-body text-body-md">End-of-run handover: {done.length} completed stops · cash to deposit ₹{cashTotal.toLocaleString("en-IN")}</p>
      {!done.length ? <EmptyState title="Nothing to hand over yet" /> : (
        <DataTable
          columns={[
            { key: "order", label: "Order" },
            { key: "status", label: "Status" },
            { key: "shop", label: "Shop" },
          ]}
          rows={done.map((d: any) => ({
            order: d.orderNumber || d.orderId.slice(0, 8),
            status: d.status,
            shop: d.shopName || "—",
          }))}
        />
      )}
      <Link href="/dashboard/deliveries/history" className="font-label text-label-md text-light-primary">Delivery history</Link>
    </div>
  );
}
