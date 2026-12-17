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
    <OpsAdminGate title="Picking list" subtitle="WH-25">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "network-only" });
  const rows = (data?.warehouseQueue || []).filter((o: any) => ["CONFIRMED", "PICKING"].includes(o.status));
  return (
    <>
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && !rows.length ? <EmptyState title="Nothing to pick" /> : null}
      {rows.length ? (
        <DataTable
          columns={[
            { key: "order", label: "Order" },
            { key: "status", label: "Status" },
            { key: "action", label: "" },
          ]}
          rows={rows.map((o: any) => ({
            order: o.orderNumber,
            status: o.status,
            action: <Link href={`/dashboard/orders/picking/${o.id}`} className="text-light-primary">Verify</Link>,
          }))}
        />
      ) : null}
    </>
  );
}
