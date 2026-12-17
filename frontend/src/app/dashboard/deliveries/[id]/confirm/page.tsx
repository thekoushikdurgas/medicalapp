"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { DELIVERY_QUERY, UPDATE_DELIVERY_STATUS_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Delivery confirmation" subtitle="DB-14">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const router = useRouter();
  const delivery = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const [msg, setMsg] = useState("");
  const [update, mut] = useMutation(UPDATE_DELIVERY_STATUS_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await update({ variables: { assignmentId: id, status: "DELIVERED" } });
    const payload = res.data?.updateDeliveryStatus;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    router.push(`/dashboard/deliveries/${id}/cash`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p>{d.orderNumber} · <StatusBadge status={d.status} /></p>
      <p className="font-body text-body-md">Complete delivery only with validated POD. POD status: {d.hasValidatedPod ? "validated" : "missing"}.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <button type="submit" disabled={mut.loading || !d.hasValidatedPod} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-50">
        {mut.loading ? "Completing…" : "Mark delivered"}
      </button>
      {!d.hasValidatedPod ? (
        <Link href={`/dashboard/deliveries/${id}/pod`} className="block font-label text-label-md text-light-primary">Capture POD first</Link>
      ) : null}
    </form>
  );
}
