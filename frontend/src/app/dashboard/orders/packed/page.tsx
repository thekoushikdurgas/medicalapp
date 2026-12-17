"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { WAREHOUSE_QUEUE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Packed orders" subtitle="WH-28">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "network-only" });
  const rows = (data?.warehouseQueue || []).filter((o: any) => o.status === "PACKED");
  return (
    <>
      {loading ? <LoadingSkeleton rows={3} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !rows.length ? <EmptyState title="No packed orders" description="Complete picking verification then pack." /> : null}
      {rows.length ? (
        <DataTable
          columns={[
            { key: "order", label: "Order" },
            { key: "amount", label: "Net", align: "right" },
            { key: "next", label: "" },
          ]}
          rows={rows.map((o: any) => ({
            order: <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link>,
            amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
            next: <Link href="/dashboard/challans/create" className="text-light-primary">Challan</Link>,
          }))}
        />
      ) : null}
    </>
  );
}
