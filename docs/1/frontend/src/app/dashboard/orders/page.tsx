"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SideDrawer } from "@/components/ui/SideDrawer";
import { StatusBadge } from "@/components/ui/StatusBadge";
import {
  CONFIRM_ORDER_MUTATION,
  ORDERS_QUERY,
  ORDER_QUERY,
  PACK_ORDER_MUTATION,
  WAREHOUSES_QUERY,
} from "@/lib/graphql-queries";

function statusTone(status: string): string {
  const s = status.toUpperCase();
  if (s === "DELIVERED" || s === "PACKED") return "success";
  if (s === "CANCELLED") return "danger";
  if (s === "PLACED" || s === "CONFIRMED") return "warning";
  return "info";
}

type OrderRow = {
  id: string;
  orderNumber: string;
  shopName?: string;
  area?: string;
  netAmount: string;
  status: string;
};

export default function OrdersPage() {
  const [filter, setFilter] = useState("ALL");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [actionMsg, setActionMsg] = useState<string | null>(null);

  const { data, loading, error, refetch } = useQuery(ORDERS_QUERY, { fetchPolicy: "cache-and-network" });
  const detail = useQuery(ORDER_QUERY, {
    variables: { id: selectedId },
    skip: !selectedId,
    fetchPolicy: "network-only",
  });
  const warehouses = useQuery(WAREHOUSES_QUERY, { fetchPolicy: "cache-and-network" });
  const [confirmOrder, confirmState] = useMutation(CONFIRM_ORDER_MUTATION);
  const [packOrder, packState] = useMutation(PACK_ORDER_MUTATION);

  const orders: OrderRow[] = (data?.orders ?? []).filter(
    (o: OrderRow) => filter === "ALL" || o.status === filter,
  );
  const order = detail.data?.order;
  const defaultWarehouseId = warehouses.data?.warehouses?.[0]?.id as string | undefined;

  async function runConfirm() {
    if (!selectedId) return;
    setActionMsg(null);
    const res = await confirmOrder({
      variables: { orderId: selectedId, warehouseId: defaultWarehouseId || null },
    });
    const payload = res.data?.confirmOrder;
    if (payload?.code) {
      setActionMsg(payload.message);
      return;
    }
    setActionMsg(`Confirmed ${payload?.orderNumber} · ${payload?.status}`);
    refetch();
    detail.refetch();
  }

  async function runPack() {
    if (!selectedId) return;
    setActionMsg(null);
    const res = await packOrder({ variables: { orderId: selectedId, totalCartons: 1 } });
    const payload = res.data?.packOrder;
    if (payload?.code) {
      setActionMsg(payload.message);
      return;
    }
    setActionMsg(`Packed ${payload?.orderNumber}`);
    refetch();
    detail.refetch();
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Order management"
          subtitle="Live wholesale orders from GraphQL — no demo fallback."
          rightRail="orders"
          actions={
            <select
              aria-label="Filter orders by status"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card"
            >
              {["ALL", "PLACED", "CONFIRMED", "PICKING", "PACKED", "DISPATCHED", "DELIVERED", "CANCELLED"].map(
                (s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ),
              )}
            </select>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !orders.length ? (
            <EmptyState title="No orders" description="Approved chemists have not placed orders yet." />
          ) : null}
          {!loading && !error && orders.length ? (
            <section aria-label="Order queue" className="space-y-space-3">
              <div className="flex items-center justify-between gap-space-3">
                <h2 className="font-headline text-headline-sm">Orders</h2>
                <p className="font-caption text-caption text-light-on-surface-muted tabular-nums">
                  {orders.length} shown
                </p>
              </div>
            <DataTable
              columns={[
                { key: "order", label: "Order" },
                { key: "chemist", label: "Chemist" },
                { key: "amount", label: "Amount", align: "right" },
                { key: "status", label: "Status" },
                { key: "actions", label: "" },
              ]}
              rows={orders.map((o) => ({
                order: (
                  <Link href={`/dashboard/orders/${o.id}`} className="text-light-primary">
                    {o.orderNumber}
                  </Link>
                ),
                chemist: (
                  <span>
                    {o.shopName || "—"}
                    <span className="block font-caption text-caption text-light-on-surface-muted">
                      {o.area || ""}
                    </span>
                  </span>
                ),
                amount: `₹${Number(o.netAmount).toLocaleString("en-IN")}`,
                status: <StatusBadge label={o.status} tone={statusTone(o.status)} />,
                actions: (
                  <button
                    type="button"
                    className="font-label text-label-md text-light-primary"
                    onClick={() => {
                      setSelectedId(o.id);
                      setActionMsg(null);
                    }}
                  >
                    Open
                  </button>
                ),
              }))}
            />
            </section>
          ) : null}

          <SideDrawer
            open={!!selectedId}
            onClose={() => setSelectedId(null)}
            title={order?.orderNumber || "Order detail"}
          >
            {detail.loading ? <LoadingSkeleton rows={3} /> : null}
            {detail.error ? <ErrorPanel message={detail.error.message} /> : null}
            {order ? (
              <div className="space-y-space-3">
                <p className="font-body text-body-md">
                  {order.shopName || "Chemist"} · {order.status} · ₹
                  {Number(order.netAmount).toLocaleString("en-IN")}
                </p>
                <p className="font-caption text-caption text-light-on-surface-muted">
                  Items: {order.itemCount ?? "—"} · Confirm runs FEFO allocation on the server.
                </p>
                {actionMsg ? <p className="font-label text-label-md">{actionMsg}</p> : null}
                {["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(String(user.role)) ? (
                  <div className="flex flex-wrap gap-space-2">
                    {order.status === "PLACED" ? (
                      <button
                        type="button"
                        disabled={confirmState.loading}
                        onClick={runConfirm}
                        className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary"
                      >
                        {confirmState.loading ? "Allocating…" : "Confirm + FEFO allocate"}
                      </button>
                    ) : null}
                    {["CONFIRMED", "PICKING"].includes(order.status) ? (
                      <button
                        type="button"
                        disabled={packState.loading}
                        onClick={runPack}
                        className="h-10 px-space-4 rounded border border-light-border-strong"
                      >
                        Mark packed
                      </button>
                    ) : null}
                    <Link href={`/dashboard/orders/${order.id}`} className="h-10 px-space-4 inline-flex items-center text-light-primary">
                      Full fulfilment route
                    </Link>
                  </div>
                ) : null}
              </div>
            ) : null}
          </SideDrawer>
        </AppShell>
      )}
    </AuthGuard>
  );
}
