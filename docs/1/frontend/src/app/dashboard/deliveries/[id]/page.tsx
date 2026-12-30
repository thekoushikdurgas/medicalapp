"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERY_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Delivery details" subtitle="DB-03">
      {() => <Detail />}
    </DeliveryBoyGate>
  );
}

function Detail() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(DELIVERY_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const d = data?.delivery;
  if (loading) return <LoadingSkeleton rows={4} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!d) return <p>Delivery not found. <Link href="/dashboard/deliveries/assigned">Assigned</Link></p>;
  const links = [
    ["Pickup", `/dashboard/deliveries/${id}/pickup`],
    ["Stops", `/dashboard/deliveries/${id}/stops`],
    ["Contact", `/dashboard/deliveries/${id}/contact`],
    ["In transit", `/dashboard/deliveries/${id}/in-transit`],
    ["Arrive", `/dashboard/deliveries/${id}/arrive`],
    ["Verify", `/dashboard/deliveries/${id}/verify`],
    ["POD", `/dashboard/deliveries/${id}/pod`],
    ["Evidence", `/dashboard/deliveries/${id}/evidence`],
    ["Confirm", `/dashboard/deliveries/${id}/confirm`],
    ["Failed", `/dashboard/deliveries/${id}/failed`],
    ["Cash", `/dashboard/deliveries/${id}/cash`],
    ["UPI", `/dashboard/deliveries/${id}/upi`],
  ];
  return (
    <div className="space-y-space-4 max-w-3xl">
      <dl className="bg-light-surface-card border border-light-border rounded-lg p-space-6 grid gap-space-4 sm:grid-cols-2">
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Order</dt><dd>{d.orderNumber || d.orderId.slice(0, 8)}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Status</dt><dd><StatusBadge status={d.status} /></dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Shop</dt><dd>{d.shopName || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Area</dt><dd>{d.area || "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">Amount</dt><dd>{d.netAmount != null ? `₹${Number(d.netAmount).toLocaleString("en-IN")}` : "—"}</dd></div>
        <div><dt className="font-caption text-caption text-light-on-surface-muted">POD</dt><dd>{d.hasValidatedPod ? "Validated" : "Pending"}</dd></div>
        <div className="sm:col-span-2"><dt className="font-caption text-caption text-light-on-surface-muted">Notes</dt><dd>{d.deliveryNotes || "—"}</dd></div>
      </dl>
      <div className="flex flex-wrap gap-space-3">
        {links.map(([label, href]) => (
          <Link key={href} href={href} className="font-label text-label-md text-light-primary">{label}</Link>
        ))}
      </div>
    </div>
  );
}
