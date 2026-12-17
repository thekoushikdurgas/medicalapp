"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatCard } from "@/components/ui/StatCard";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { AuthUser } from "@/lib/auth";
import {
  MY_DELIVERIES_QUERY,
  OPERATIONS_DASHBOARD_QUERY,
  ORDERS_QUERY,
  SHOPKEEPERS_QUERY,
} from "@/lib/graphql-queries";

export default function DashboardPage() {
  return (
    <AuthGuard>
      {(user) => {
        const role = String(user.role);
        if (role === "SHOPKEEPER") {
          return (
            <AppShell user={user} title="Chemist home" subtitle="Order, track deliveries, and manage credit.">
              <div className="space-y-space-6">
                <section aria-label="Primary shortcuts">
                  <h2 className="font-headline text-headline-sm mb-space-3">Start here</h2>
                  <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-space-4">
                    <StatCard label="Catalogue" value="Browse" href="/dashboard/catalogue" sub="Trade rates & availability" />
                    <StatCard label="My orders" value="Track" href="/dashboard/my-orders" sub="Placed → delivered" />
                    <StatCard label="Ledger" value="Credit" href="/dashboard/my-account/ledger" sub="Outstanding & advances" />
                  </div>
                </section>
                <section className="flex flex-wrap gap-space-3">
                  <Link
                    href="/dashboard/chemist"
                    className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline hover:no-underline font-label text-label-md"
                  >
                    Full chemist home
                  </Link>
                  <Link href="/dashboard/my-invoices" className="font-label text-label-md text-light-primary">
                    Invoices
                  </Link>
                  <Link href="/dashboard/cart" className="font-label text-label-md text-light-primary">
                    Cart
                  </Link>
                </section>
              </div>
            </AppShell>
          );
        }
        if (role === "DELIVERY") {
          return <DeliveryDashboard user={user} />;
        }
        if (role === "WAREHOUSE") {
          return (
            <AppShell
              user={user}
              title="Warehouse floor"
              subtitle="Picking queues, inward, and batch health."
              rightRail
            >
              <div className="space-y-space-6">
                <section aria-label="Floor KPIs">
                  <h2 className="sr-only">Floor shortcuts</h2>
                  <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4">
                    <StatCard label="Pending" value="Queue" href="/dashboard/orders/pending" sub="Awaiting pick" />
                    <StatCard label="Picking" value="FEFO" href="/dashboard/orders/picking" sub="Allocate batches" />
                    <StatCard label="Inventory" value="Batches" href="/dashboard/inventory" sub="Sellable stock" />
                    <StatCard label="Inward" value="GRN" href="/dashboard/inventory/inward" sub="Receive purchase" />
                  </div>
                </section>
                <section className="bg-light-surface-card border border-light-border rounded-lg p-space-5">
                  <h2 className="font-headline text-headline-sm mb-space-2">Floor workbench</h2>
                  <p className="font-body text-body-md text-light-on-surface-secondary mb-space-4">
                    Use the right rail for one-tap jumps to picking, GRN, expiry, and challans. Open the full warehouse
                    dashboard for live queue and alerts.
                  </p>
                  <Link
                    href="/dashboard/warehouse"
                    className="inline-flex h-10 px-space-4 items-center rounded border border-light-border-strong font-label text-label-md no-underline hover:no-underline text-light-on-surface"
                  >
                    Open warehouse dashboard
                  </Link>
                </section>
              </div>
            </AppShell>
          );
        }
        return <OpsDashboard user={user} />;
      }}
    </AuthGuard>
  );
}

function OpsDashboard({ user }: { user: AuthUser }) {
  const dash = useQuery(OPERATIONS_DASHBOARD_QUERY, { fetchPolicy: "cache-and-network" });
  const orders = useQuery(ORDERS_QUERY, { fetchPolicy: "cache-and-network" });
  const shopkeepers = useQuery(SHOPKEEPERS_QUERY, {
    variables: { status: "PENDING", limit: 5 },
    fetchPolicy: "cache-and-network",
  });

  const counts = dash.data?.operationsDashboard;
  const recentOrders = orders.data?.orders?.slice(0, 5) ?? [];
  const pendingChemists = shopkeepers.data?.shopkeepers ?? [];
  const loading = dash.loading || orders.loading;
  const error = dash.error || orders.error;

  return (
    <AppShell
      user={user}
      title={user.role === "SUPER_ADMIN" ? "Super Admin Dashboard" : "Operations Dashboard"}
      subtitle="Live order triage, chemist verification, deliveries, and credit exceptions."
      rightRail
      actions={
        <Link
          href="/dashboard/orders"
          className="inline-flex items-center gap-space-2 h-10 px-space-4 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-md no-underline hover:no-underline"
        >
          View orders
        </Link>
      }
    >
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? (
        <ErrorPanel
          message={error.message}
          onRetry={() => {
            dash.refetch();
            orders.refetch();
          }}
        />
      ) : null}

      {!loading && !error && counts ? (
        <section aria-label="Operations KPIs" className="space-y-space-3">
          <h2 className="font-headline text-headline-sm">Today&apos;s pulse</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4">
            <StatCard label="Pending orders" value={counts.pendingOrders} href="/dashboard/pending-orders" />
            <StatCard
              label="Pending chemists"
              value={counts.pendingChemists}
              href="/dashboard/retailer-verification"
            />
            <StatCard label="Open deliveries" value={counts.openDeliveries} href="/dashboard/deliveries" />
            <StatCard label="Credit exceptions" value={counts.creditExceptions} href="/dashboard/credit-limits" />
          </div>
        </section>
      ) : null}

      {!loading && !error && !counts ? (
        <EmptyState title="No dashboard metrics" description="Seed the database or place orders to populate KPIs." />
      ) : null}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-space-4 mt-space-2">
        <section className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-3">
          <div className="flex items-center justify-between gap-space-3">
            <h2 className="font-headline text-headline-sm">Recent orders</h2>
            <Link href="/dashboard/orders" className="font-label text-label-md text-light-primary">
              All orders
            </Link>
          </div>
          {!recentOrders.length ? (
            <EmptyState title="No orders yet" description="Orders placed by approved chemists will appear here." />
          ) : (
            <ul className="space-y-space-2">
              {recentOrders.map(
                (o: { id: string; orderNumber: string; shopName?: string; status: string; netAmount: string }) => (
                  <li key={o.id} className="flex justify-between gap-space-3 border-b border-light-border pb-space-2">
                    <div>
                      <Link href={`/dashboard/orders/${o.id}`} className="font-label text-label-md text-light-primary">
                        {o.orderNumber}
                      </Link>
                      <p className="font-caption text-caption text-light-on-surface-muted">{o.shopName || "Chemist"}</p>
                    </div>
                    <div className="text-right">
                      <p className="tabular-nums">₹{Number(o.netAmount).toLocaleString("en-IN")}</p>
                      <StatusBadge status={o.status} />
                    </div>
                  </li>
                ),
              )}
            </ul>
          )}
        </section>

        <section className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-3">
          <div className="flex items-center justify-between gap-space-3">
            <h2 className="font-headline text-headline-sm">KYC queue</h2>
            <Link href="/dashboard/retailer-verification" className="font-label text-label-md text-light-primary">
              Verification
            </Link>
          </div>
          {!pendingChemists.length ? (
            <EmptyState
              title="No pending chemists"
              description="New shopkeeper registrations awaiting verification will list here."
            />
          ) : (
            <ul className="space-y-space-2">
              {pendingChemists.map((c: { id: string; shopName: string; ownerName: string; area?: string }) => (
                <li key={c.id} className="flex justify-between gap-space-3 border-b border-light-border pb-space-2">
                  <div>
                    <Link href={`/dashboard/retailers/${c.id}`} className="font-label text-label-md text-light-primary">
                      {c.shopName}
                    </Link>
                    <p className="font-caption text-caption text-light-on-surface-muted">
                      {c.ownerName}
                      {c.area ? ` · ${c.area}` : ""}
                    </p>
                  </div>
                  <Link href="/dashboard/retailer-verification" className="font-label text-label-md text-light-primary">
                    Review
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </AppShell>
  );
}

function DeliveryDashboard({ user }: { user: AuthUser }) {
  const deliveries = useQuery(MY_DELIVERIES_QUERY, { fetchPolicy: "cache-and-network" });
  const rows = deliveries.data?.myDeliveries ?? [];
  return (
    <AppShell user={user} title="My delivery runs" subtitle="Assigned trips, bay pickup, and POD history.">
      {deliveries.loading ? <LoadingSkeleton /> : null}
      {deliveries.error ? (
        <ErrorPanel message={deliveries.error.message} onRetry={() => deliveries.refetch()} />
      ) : null}
      <section aria-label="Delivery shortcuts" className="space-y-space-3">
        <h2 className="font-headline text-headline-sm">Today&apos;s runs</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-space-4">
          <StatCard label="Assigned runs" value={rows.length} href="/dashboard/deliveries/my-runs" />
          <StatCard label="Pickup" value="Bay" href="/dashboard/deliveries/assigned" sub="Collect cartons" />
          <StatCard label="History" value="POD" href="/dashboard/deliveries/history" sub="Completed trips" />
        </div>
      </section>
      {!deliveries.loading && !rows.length ? (
        <EmptyState title="No assignments" description="Ops will assign packed orders to your account." />
      ) : null}
      {!deliveries.loading && rows.length > 0 ? (
        <section className="mt-space-4 bg-light-surface-card border border-light-border rounded-lg p-space-5">
          <h2 className="font-headline text-headline-sm mb-space-3">Open assignments</h2>
          <ul className="space-y-space-2">
            {rows.slice(0, 5).map((d: { id: string; status: string; orderNumber?: string }) => (
              <li key={d.id} className="flex justify-between border-b border-light-border pb-space-2">
                <Link href={`/dashboard/deliveries/${d.id}`} className="text-light-primary font-label text-label-md">
                  {d.orderNumber || d.id.slice(0, 8)}
                </Link>
                <StatusBadge status={d.status} />
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </AppShell>
  );
}
