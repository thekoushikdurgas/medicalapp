"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PACK_ORDER_MUTATION, WAREHOUSE_QUEUE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Packing" subtitle="WH-27">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const queue = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "network-only" });
  const rows = (queue.data?.warehouseQueue || []).filter((o: any) => o.status === "PICKING");
  const [orderId, setOrderId] = useState("");
  const [cartons, setCartons] = useState("1");
  const [msg, setMsg] = useState("");
  const [pack, mut] = useMutation(PACK_ORDER_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await pack({ variables: { orderId, totalCartons: Number(cartons) || 1 } });
    const payload = res.data?.packOrder;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Packed ${payload?.orderNumber}`);
    queue.refetch();
  }

  return (
    <div className="space-y-space-6">
      {queue.loading ? <LoadingSkeleton rows={3} /> : null}
      {queue.error ? <ErrorPanel message={queue.error.message} onRetry={() => queue.refetch()} /> : null}
      {!queue.loading && !rows.length ? <EmptyState title="No orders in PICKING" /> : null}
      {rows.length ? (
        <DataTable
          columns={[{ key: "order", label: "Order" }, { key: "status", label: "Status" }]}
          rows={rows.map((o: any) => ({
            order: <button type="button" className="text-light-primary" onClick={() => setOrderId(o.id)}>{o.orderNumber}</button>,
            status: o.status,
          }))}
        />
      ) : null}
      <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
        {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
        {msg ? <p>{msg}</p> : null}
        <input required value={orderId} onChange={(e) => setOrderId(e.target.value)} placeholder="Order ID" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <input type="number" min={1} value={cartons} onChange={(e) => setCartons(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
          Mark packed
        </button>
      </form>
      <Link href="/dashboard/orders/packed" className="font-label text-label-md text-light-primary">Packed orders</Link>
    </div>
  );
}
