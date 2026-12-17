"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { DELIVERY_QUERY, RECORD_PAYMENT_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="Cash collection" subtitle="DB-16">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const delivery = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const [amount, setAmount] = useState("500");
  const [refNo, setRefNo] = useState("");
  const [msg, setMsg] = useState("");
  const [record, mut] = useMutation(RECORD_PAYMENT_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    if (!d.shopkeeperProfileId) {
      setMsg("Missing chemist profile on this delivery");
      return;
    }
    const res = await record({
      variables: {
        shopkeeperProfileId: d.shopkeeperProfileId,
        amount,
        paymentMethod: "CASH",
        referenceNumber: refNo || null,
        idempotencyKey: `del-CASH-${id}-${Date.now()}`,
      },
    });
    const payload = res.data?.recordPayment;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(payload?.message || "Recorded");
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p className="font-body text-body-md">Collect CASH for {d.shopName || d.orderNumber}.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p>{msg}</p> : null}
      <input required value={amount} onChange={(e) => setAmount(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <input value={refNo} onChange={(e) => setRefNo(e.target.value)} placeholder="Reference" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        Record CASH
      </button>
      <Link href="/dashboard/deliveries/collections" className="block font-label text-label-md text-light-primary">Collection summary</Link>
    </form>
  );
}
