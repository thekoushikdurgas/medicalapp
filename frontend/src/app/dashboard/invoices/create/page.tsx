"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { GENERATE_INVOICE_MUTATION, ORDERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="GST invoice generation" subtitle="WH-33">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const router = useRouter();
  const orders = useQuery(ORDERS_QUERY, { fetchPolicy: "network-only" });
  const candidates = (orders.data?.orders || []).filter((o: any) =>
    ["PACKED", "DISPATCHED", "DELIVERED"].includes(o.status)
  );
  const [orderId, setOrderId] = useState("");
  const [msg, setMsg] = useState("");
  const [generate, mut] = useMutation(GENERATE_INVOICE_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await generate({ variables: { orderId } });
    const payload = res.data?.generateInvoice;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    if (payload?.id) router.push(`/dashboard/invoices/${payload.id}`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <select required value={orderId} onChange={(e) => setOrderId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Order…</option>
        {candidates.map((o: any) => (
          <option key={o.id} value={o.id}>{o.orderNumber} ({o.status})</option>
        ))}
      </select>
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        Generate GST invoice
      </button>
    </form>
  );
}
