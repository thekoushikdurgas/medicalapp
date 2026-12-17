"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { DELIVERY_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Shop contact" subtitle="DB-08">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const d = data?.delivery;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!d) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Shop</dt><dd>{d.shopName || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Phone</dt><dd>{d.shopPhone ? <a href={`tel:${d.shopPhone}`} className="text-light-primary">{d.shopPhone}</a> : "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Address</dt><dd>{d.shopAddress || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Area</dt><dd>{d.area || "—"}</dd></div>
      </dl>
      <Link href={`/dashboard/deliveries/${id}`} className="font-label text-label-md text-light-primary">Back</Link>
    </div>
  );
}
