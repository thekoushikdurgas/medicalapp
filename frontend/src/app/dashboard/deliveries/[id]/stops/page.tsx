"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERY_QUERY, MY_DELIVERIES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Delivery stops" subtitle="DB-07">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const current = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const all = useQuery(MY_DELIVERIES_QUERY, { fetchPolicy: "network-only" });
  if (current.loading || all.loading) return <LoadingSkeleton rows={4} />;
  if (current.error) return <ErrorPanel message={current.error.message} onRetry={() => current.refetch()} />;
  const d = current.data?.delivery;
  const stops = (all.data?.myDeliveries || [])
    .filter((x: any) => !["DELIVERED", "FAILED"].includes(x.status))
    .sort((a: any, b: any) => (a.runSequence || 0) - (b.runSequence || 0));
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-body text-body-md">Current: {d?.orderNumber} · <StatusBadge status={d?.status || "—"} /></p>
      <ol className="space-y-space-3 list-decimal pl-space-5">
        {stops.map((s: any) => (
          <li key={s.id} className={s.id === id ? "font-semibold" : ""}>
            <Link href={`/dashboard/deliveries/${s.id}`} className="text-light-primary">
              {s.shopName || s.orderNumber} ({s.status})
            </Link>
            <span className="block font-caption text-caption text-light-on-surface-muted">{s.area || "—"}</span>
          </li>
        ))}
      </ol>
      {!stops.length ? <p>No open stops.</p> : null}
    </div>
  );
}
