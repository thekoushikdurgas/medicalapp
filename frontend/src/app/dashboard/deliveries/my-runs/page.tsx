"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { MY_DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Delivery dashboard" subtitle="DB-01 todays runs">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(MY_DELIVERIES_QUERY, { fetchPolicy: "network-only" });
  const rows = data?.myDeliveries || [];
  const open = rows.filter((d: any) => !["DELIVERED", "FAILED"].includes(d.status));
  const done = rows.filter((d: any) => ["DELIVERED", "FAILED"].includes(d.status));
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      <section aria-label="Run KPIs" className="grid grid-cols-2 sm:grid-cols-4 gap-space-3">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption text-light-on-surface-muted">Open</p><p className="font-headline text-headline-md tabular-nums">{open.length}</p></div>
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption text-light-on-surface-muted">Done</p><p className="font-headline text-headline-md tabular-nums">{done.length}</p></div>
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption text-light-on-surface-muted">In transit</p><p className="font-headline text-headline-md tabular-nums">{rows.filter((d: any) => d.status === "IN_TRANSIT").length}</p></div>
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4"><p className="font-caption text-caption text-light-on-surface-muted">Assigned</p><p className="font-headline text-headline-md tabular-nums">{rows.filter((d: any) => d.status === "ASSIGNED").length}</p></div>
      </section>
      <section aria-label="Delivery shortcuts" className="flex flex-wrap gap-space-3">
        <Link href="/dashboard/deliveries/assigned" className="font-label text-label-md text-light-primary">Assigned list</Link>
        <Link href="/dashboard/deliveries/collections" className="font-label text-label-md text-light-primary">Collections</Link>
        <Link href="/dashboard/deliveries/history" className="font-label text-label-md text-light-primary">History</Link>
        <Link href="/dashboard/profile" className="font-label text-label-md text-light-primary">Profile</Link>
      </section>
      {!loading && !open.length ? <EmptyState title="No open runs" description="Warehouse assignment creates your next stop." /> : null}
      {open.length ? (
        <section aria-label="Open runs" className="space-y-space-3">
          <h2 className="font-headline text-headline-sm">Open stops</h2>
        <DataTable
          columns={[
            { key: "order", label: "Order" },
            { key: "shop", label: "Shop" },
            { key: "status", label: "Status" },
            { key: "go", label: "" },
          ]}
          rows={open.map((d: any) => ({
            order: d.orderNumber || d.orderId.slice(0, 8),
            shop: d.shopName || "—",
            status: <StatusBadge status={d.status} />,
            go: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">Open</Link>,
          }))}
        />
        </section>
      ) : null}
    </div>
  );
}
