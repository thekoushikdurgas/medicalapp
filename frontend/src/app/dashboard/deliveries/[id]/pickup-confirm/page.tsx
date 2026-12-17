"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { CONFIRM_DELIVERY_PICKUP_MUTATION, DELIVERY_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Pickup confirmation" subtitle="DB-05">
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
  const [confirm, mut] = useMutation(CONFIRM_DELIVERY_PICKUP_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await confirm({ variables: { assignmentId: id } });
    const payload = res.data?.confirmDeliveryPickup;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    router.push(`/dashboard/deliveries/${id}/in-transit`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p className="font-body text-body-md">Confirm pickup for {d.orderNumber}. Status must be ASSIGNED.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <button type="submit" disabled={mut.loading || d.status !== "ASSIGNED"} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-50">
        {mut.loading ? "Confirming…" : "Confirm pickup"}
      </button>
      <Link href={`/dashboard/deliveries/${id}`} className="block font-label text-label-md text-light-primary">Back to details</Link>
    </form>
  );
}
