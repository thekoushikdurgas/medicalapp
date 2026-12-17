"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { DELIVERY_QUERY, SUBMIT_PROOF_OF_DELIVERY_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Shop stamp / photo" subtitle="DB-13">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const router = useRouter();
  const delivery = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const [name, setName] = useState("Shop stamp");
  const [msg, setMsg] = useState("");
  const [submit, mut] = useMutation(SUBMIT_PROOF_OF_DELIVERY_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await submit({
      variables: {
        assignmentId: id,
        evidenceType: "COUNTER_STAMP_PHOTO",
        recipientName: name,
      },
    });
    const payload = res.data?.submitProofOfDelivery;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    router.push(`/dashboard/deliveries/${id}/confirm`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p className="font-body text-body-md">Record counter stamp / shop photo evidence for {d.orderNumber}.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <input required value={name} onChange={(e) => setName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        Save stamp evidence
      </button>
      <Link href={`/dashboard/deliveries/${id}/confirm`} className="block font-label text-label-md text-light-primary">Continue to confirmation</Link>
    </form>
  );
}
