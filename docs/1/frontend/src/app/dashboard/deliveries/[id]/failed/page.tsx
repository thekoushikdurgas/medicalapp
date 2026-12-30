"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { DELIVERY_QUERY, MARK_DELIVERY_FAILED_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Failed delivery" subtitle="DB-15">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const router = useRouter();
  const delivery = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const [reason, setReason] = useState("Shop closed");
  const [disposition, setDisposition] = useState("REATTEMPT_SCHEDULED");
  const [msg, setMsg] = useState("");
  const [mark, mut] = useMutation(MARK_DELIVERY_FAILED_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await mark({
      variables: { assignmentId: id, failureReason: reason, dispositionAction: disposition },
    });
    const payload = res.data?.markDeliveryFailed;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    router.push("/dashboard/deliveries/history");
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p className="font-body text-body-md">Record failure for {d.orderNumber}.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <input required value={reason} onChange={(e) => setReason(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <select value={disposition} onChange={(e) => setDisposition(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="REATTEMPT_SCHEDULED">Reattempt scheduled</option>
        <option value="RETURNED">Returned to warehouse</option>
      </select>
      <button type="submit" disabled={mut.loading || d.status === "DELIVERED"} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-50">
        Mark failed
      </button>
      <Link href={`/dashboard/deliveries/${id}`} className="block font-label text-label-md text-light-primary">Cancel</Link>
    </form>
  );
}
