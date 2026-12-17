"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import {
  ASSIGN_DELIVERY_MUTATION,
  DELIVERIES_QUERY,
  USERS_QUERY,
  WAREHOUSE_QUEUE_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Delivery assignment" subtitle="WH-29">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const queue = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "network-only" });
  const riders = useQuery(USERS_QUERY, { variables: { role: "DELIVERY", limit: 20 } });
  const deliveries = useQuery(DELIVERIES_QUERY, { variables: { limit: 30 }, fetchPolicy: "network-only" });
  const packed = (queue.data?.warehouseQueue || []).filter((o: any) => o.status === "PACKED");
  const [orderId, setOrderId] = useState("");
  const [riderId, setRiderId] = useState("");
  const [msg, setMsg] = useState("");
  const [assign, mut] = useMutation(ASSIGN_DELIVERY_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await assign({ variables: { orderId, deliveryBoyId: riderId } });
    const payload = res.data?.assignDelivery;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Assigned delivery ${payload?.id?.slice?.(0, 8) || ""}`);
    deliveries.refetch();
    queue.refetch();
  }

  return (
    <div className="space-y-space-6">
      <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
        {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
        {msg ? <p>{msg}</p> : null}
        <select required value={orderId} onChange={(e) => setOrderId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Packed order…</option>
          {packed.map((o: any) => (
            <option key={o.id} value={o.id}>{o.orderNumber}</option>
          ))}
        </select>
        <select required value={riderId} onChange={(e) => setRiderId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Delivery rider…</option>
          {(riders.data?.users || []).map((u: any) => (
            <option key={u.id} value={u.id}>{u.fullName}</option>
          ))}
        </select>
        <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
          Assign
        </button>
      </form>
      {deliveries.loading ? <LoadingSkeleton rows={3} /> : null}
      {!deliveries.loading && !(deliveries.data?.deliveries?.length) ? <EmptyState title="No assignments yet" /> : null}
      {deliveries.data?.deliveries?.length ? (
        <DataTable
          columns={[
            { key: "id", label: "Assignment" },
            { key: "order", label: "Order" },
            { key: "status", label: "Status" },
          ]}
          rows={deliveries.data.deliveries.map((d: any) => ({
            id: d.id.slice(0, 8),
            order: d.orderId.slice(0, 8),
            status: d.status,
          }))}
        />
      ) : null}
    </div>
  );
}
