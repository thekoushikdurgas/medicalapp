"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ASSIGN_DELIVERY_MUTATION, DELIVERIES_QUERY, ORDERS_QUERY, USERS_QUERY } from "@/lib/graphql-queries";

export default function DeliveriesPage() {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Delivery assignment"
          subtitle="OA-14 · Assign packed/dispatched orders to riders"
          rightRail={["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(String(user.role)) ? "deliveries" : false}
          actions={
            <div className="flex gap-space-2">
              <Link href="/dashboard/deliveries/tracking" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">Tracking</Link>
              <Link href="/dashboard/deliveries/history" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">History</Link>
            </div>
          }
        >
          <Body />
        </AppShell>
      )}
    </AuthGuard>
  );
}

function Body() {
  const deliveries = useQuery(DELIVERIES_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const orders = useQuery(ORDERS_QUERY, { fetchPolicy: "network-only" });
  const users = useQuery(USERS_QUERY, { variables: { role: "DELIVERY", limit: 20 }, fetchPolicy: "network-only" });
  const [orderId, setOrderId] = useState("");
  const [deliveryBoyId, setDeliveryBoyId] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [assignDelivery, { loading: saving }] = useMutation(ASSIGN_DELIVERY_MUTATION);

  const rows = deliveries.data?.deliveries ?? [];
  const assignable = (orders.data?.orders || []).filter((o: any) =>
    ["PACKED", "DISPATCHED", "CONFIRMED"].includes(String(o.status).toUpperCase())
  );
  const riders = users.data?.users || [];

  async function onAssign(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setErrorMessage(null);
    try {
      const { data } = await assignDelivery({ variables: { orderId, deliveryBoyId } });
      const result = data?.assignDelivery;
      if (!result) {
        setErrorMessage("Unexpected response");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      setMessage(`Assigned ${result.id.slice(0, 8)} · ${result.status}`);
      deliveries.refetch();
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Assign failed");
    }
  }

  const loading = deliveries.loading;
  const error = deliveries.error;

  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => deliveries.refetch()} /> : null}
      {!loading && !error && !rows.length ? (
        <EmptyState title="No deliveries" description="Packed orders can be assigned to delivery staff." />
      ) : null}
      {!loading && !error && rows.length ? (
        <section aria-label="Delivery assignments" className="space-y-space-3">
          <div className="flex items-center justify-between gap-space-3">
            <h2 className="font-headline text-headline-sm">Assignments</h2>
            <p className="font-caption text-caption text-light-on-surface-muted tabular-nums">{rows.length} shown</p>
          </div>
        <DataTable
          columns={[
            { key: "id", label: "Assignment" },
            { key: "order", label: "Order" },
            { key: "courier", label: "Courier" },
            { key: "status", label: "Status" },
          ]}
          rows={rows.map((d: { id: string; orderId: string; deliveryBoyId: string; status: string }) => ({
            id: <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary">{d.id.slice(0, 8)}</Link>,
            order: d.orderId.slice(0, 8),
            courier: d.deliveryBoyId.slice(0, 8),
            status: <StatusBadge status={d.status} />,
          }))}
        />
        </section>
      ) : null}

      <form onSubmit={onAssign} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
        <h2 className="font-headline text-headline-sm">Assign delivery</h2>
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">Order</span>
          <select required value={orderId} onChange={(e) => setOrderId(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong">
            <option value="">Select…</option>
            {assignable.map((o: any) => (
              <option key={o.id} value={o.id}>{o.orderNumber} · {o.status}</option>
            ))}
          </select>
        </label>
        <label className="block space-y-space-1">
          <span className="font-label text-label-md">Delivery rider</span>
          <select required value={deliveryBoyId} onChange={(e) => setDeliveryBoyId(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong">
            <option value="">Select…</option>
            {riders.map((u: any) => (
              <option key={u.id} value={u.id}>{u.fullName}</option>
            ))}
          </select>
        </label>
        {message ? <p className="text-success">{message}</p> : null}
        {errorMessage ? <p className="text-danger" role="alert">{errorMessage}</p> : null}
        <button type="submit" disabled={saving} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">{saving ? "Assigning…" : "Assign"}</button>
      </form>
    </div>
  );
}
