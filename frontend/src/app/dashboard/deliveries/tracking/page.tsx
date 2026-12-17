"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Delivery tracking" subtitle="OA-15 · Open assignments">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(DELIVERIES_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "network-only",
  });
  const rows = (data?.deliveries || []).filter(
    (d: { status: string }) => !["DELIVERED", "FAILED"].includes(String(d.status).toUpperCase())
  );
  return (
    <>
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error && rows.length === 0 ? (
        <EmptyState title="No open deliveries" description="Assign packed orders from the delivery board." />
      ) : null}
      {!loading && !error && rows.length > 0 ? (
        <DataTable
          columns={[
            { key: "id", label: "Assignment" },
            { key: "order", label: "Order" },
            { key: "rider", label: "Rider" },
            { key: "status", label: "Status" },
          ]}
          rows={rows.map((d: { id: string; orderId: string; deliveryBoyId: string; status: string }) => ({
            id: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">{d.id.slice(0, 8)}</Link>,
            order: d.orderId.slice(0, 8),
            rider: d.deliveryBoyId.slice(0, 8),
            status: <StatusBadge status={d.status} />,
          }))}
        />
      ) : null}
    </>
  );
}
