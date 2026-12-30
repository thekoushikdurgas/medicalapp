"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { CONFIRM_ORDER_MUTATION, ORDER_QUERY, WAREHOUSES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="FEFO allocation" subtitle="WH-24 · confirm + allocate">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const order = useQuery(ORDER_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const warehouses = useQuery(WAREHOUSES_QUERY, { variables: { limit: 10 } });
  const [warehouseId, setWarehouseId] = useState("");
  const [msg, setMsg] = useState("");
  const [confirm, mut] = useMutation(CONFIRM_ORDER_MUTATION);
  const o = order.data?.order;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await confirm({
      variables: { orderId: id, warehouseId: warehouseId || null },
    });
    const payload = res.data?.confirmOrder;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Allocated ${payload?.orderNumber} → ${payload?.status}`);
    order.refetch();
  }

  if (order.loading) return <LoadingSkeleton rows={4} />;
  if (order.error) return <ErrorPanel message={order.error.message} onRetry={() => order.refetch()} />;
  if (!o) return <p>Order not found. <Link href="/dashboard/orders/pending">Queue</Link></p>;

  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-body text-body-md">{o.orderNumber} · <StatusBadge status={o.status} /></p>
      <form onSubmit={onSubmit} className="space-y-space-3">
        {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
        {msg ? <p>{msg}</p> : null}
        <select value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Default warehouse</option>
          {(warehouses.data?.warehouses || []).map((w: any) => (
            <option key={w.id} value={w.id}>{w.code}</option>
          ))}
        </select>
        <button type="submit" disabled={mut.loading || o.status !== "PLACED"} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-50">
          {mut.loading ? "Allocating…" : "Confirm & FEFO allocate"}
        </button>
      </form>
      <Link href={`/dashboard/orders/${id}`} className="font-label text-label-md text-light-primary">Order details</Link>
    </div>
  );
}
