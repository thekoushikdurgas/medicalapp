"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import {
  CUSTOMER_OUTSTANDING_QUERY,
  DELIVERIES_QUERY,
  INVOICES_QUERY,
  MY_NOTIFICATIONS_QUERY,
  OPERATIONS_DASHBOARD_QUERY,
  ORDERS_QUERY,
  PAYMENTS_QUERY,
  PRODUCTS_QUERY,
  PURCHASE_ORDERS_QUERY,
  SHOPKEEPERS_QUERY,
  STOCK_BATCHES_QUERY,
  SUPPLIERS_QUERY,
  USERS_QUERY,
  WAREHOUSE_QUEUE_QUERY,
} from "@/lib/graphql-queries";

const PUBLIC_PREFIXES = [
  "/splash",
  "/portals",
  "/help",
  "/contact",
  "/privacy",
  "/terms",
  "/maintenance",
  "/offline",
  "/update-required",
  "/account-activation",
  "/session-expired",
  "/access-denied",
  "/logout",
  "/verify-account",
  "/reset-password",
  "/about",
];

const BLOCKED_PREFIXES = [
  "/dashboard/deliveries/routes",
  "/dashboard/system/backups",
  "/dashboard/system/integrations",
  "/dashboard/warehouse/scanner",
];

function resolveQuery(routePath: string) {
  if (routePath.includes("/retailers") || routePath.includes("/credit-limits") || routePath.includes("/chemist")) {
    return { document: SHOPKEEPERS_QUERY, key: "shopkeepers" as const };
  }
  if (routePath.includes("/staff") || routePath.includes("/users")) {
    return { document: USERS_QUERY, key: "users" as const };
  }
  if (routePath.includes("/supplier") || routePath.includes("/suppliers") || routePath.includes("/purchases")) {
    return { document: SUPPLIERS_QUERY, key: "suppliers" as const };
  }
  if (routePath.includes("/batches") || routePath.includes("/inventory") || routePath.includes("/expiry")) {
    return { document: STOCK_BATCHES_QUERY, key: "stockBatches" as const };
  }
  if (routePath.includes("/payments") || routePath.includes("/ledger") || routePath.includes("/outstanding")) {
    return { document: PAYMENTS_QUERY, key: "payments" as const };
  }
  if (routePath.includes("/deliveries") || routePath.includes("/my-runs")) {
    return { document: DELIVERIES_QUERY, key: "deliveries" as const };
  }
  if (routePath.includes("/invoices") || routePath.includes("/my-invoices") || routePath.includes("/credit-notes")) {
    return { document: INVOICES_QUERY, key: "invoices" as const };
  }
  if (routePath.includes("/products") || routePath.includes("/catalogue") || routePath.includes("/schemes")) {
    return { document: PRODUCTS_QUERY, key: "products" as const };
  }
  if (routePath.includes("/warehouse") || routePath.includes("/picking") || routePath.includes("/packing")) {
    return { document: WAREHOUSE_QUEUE_QUERY, key: "warehouseQueue" as const };
  }
  if (routePath.includes("/orders") || routePath.includes("/pending-orders") || routePath.includes("/my-orders") || routePath.includes("/cart") || routePath.includes("/checkout")) {
    return { document: ORDERS_QUERY, key: "orders" as const };
  }
  if (routePath.includes("/notifications") || routePath.includes("/activity") || routePath.includes("/audit")) {
    return { document: MY_NOTIFICATIONS_QUERY, key: "myNotifications" as const };
  }
  if (routePath.includes("/super-admin") || routePath === "/dashboard" || routePath.includes("/reports")) {
    return { document: OPERATIONS_DASHBOARD_QUERY, key: "operationsDashboard" as const };
  }
  if (routePath.includes("/purchase")) {
    return { document: PURCHASE_ORDERS_QUERY, key: "purchaseOrders" as const };
  }
  if (routePath.includes("/customer") || routePath.includes("/my-account")) {
    return { document: CUSTOMER_OUTSTANDING_QUERY, key: "customerOutstanding" as const };
  }
  return null;
}

function rowsFromData(key: string, data: Record<string, unknown> | undefined): Record<string, React.ReactNode>[] {
  if (!data) return [];
  const value = data[key];
  if (!value) return [];
  if (key === "operationsDashboard" && typeof value === "object") {
    const d = value as Record<string, number>;
    return [
      { metric: "Pending orders", value: d.pendingOrders },
      { metric: "Pending chemists", value: d.pendingChemists },
      { metric: "Open deliveries", value: d.openDeliveries },
      { metric: "Credit exceptions", value: d.creditExceptions },
    ];
  }
  if (!Array.isArray(value)) return [];
  return value.map((item) => {
    const row = item as Record<string, unknown>;
    return Object.fromEntries(
      Object.entries(row).map(([k, v]) => [k, v == null ? "—" : String(v)])
    );
  });
}

export function ScreenRoutePage({
  screenId,
  title,
  routePath,
  stitchSlug,
  roleHint,
  params,
}: {
  screenId: string;
  title: string;
  routePath: string;
  stitchSlug: string;
  roleHint: string;
  params?: { id?: string };
}) {
  const isPublic = PUBLIC_PREFIXES.some((p) => routePath === p || routePath.startsWith(p + "/"));
  const isBlocked = BLOCKED_PREFIXES.some((p) => routePath.startsWith(p));
  const querySpec = !isPublic && !isBlocked ? resolveQuery(routePath) : null;
  const { data, loading, error, refetch } = useQuery(querySpec?.document ?? OPERATIONS_DASHBOARD_QUERY, {
    skip: !querySpec,
    fetchPolicy: "cache-and-network",
    variables: routePath.includes("/purchases") ? { supplierId: null } : undefined,
  });

  if (isPublic) {
    return (
      <main className="min-h-screen bg-light-surface p-space-6">
        <div className="max-w-3xl mx-auto bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4">
          <p className="font-mono text-mono-sm text-light-on-surface-muted">{screenId}</p>
          <h1 className="font-headline text-headline-lg text-light-on-surface">{title}</h1>
          <p className="font-body text-body-md text-light-on-surface-secondary">
            Public / system screen mapped from stitch <span className="font-mono">{stitchSlug}</span>.
          </p>
          <div className="flex flex-wrap gap-space-3">
            <Link href="/login" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">
              Sign in
            </Link>
            <Link href="/screens" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border no-underline text-light-on-surface">
              Stitch gallery
            </Link>
          </div>
        </div>
      </main>
    );
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title={title} subtitle={`${screenId} · ${roleHint}${params?.id ? ` · ${params.id}` : ""}`}>
          <div className="mb-space-4 flex flex-wrap items-center gap-space-3">
            <StatusBadge label={screenId} tone="info" />
            <Link href={`/screens/${stitchSlug}`} className="font-label text-label-md text-light-primary">
              Open stitch reference
            </Link>
          </div>

          {isBlocked ? (
            <EmptyState
              title="Feature blocked"
              description="This advanced screen is mapped for navigation parity but awaits API/compliance readiness."
              blocked
              actionLabel="Back to dashboard"
              actionHref="/dashboard"
            />
          ) : null}

          {!isBlocked && loading ? <LoadingSkeleton /> : null}
          {!isBlocked && error ? (
            <ErrorPanel message={error.message} onRetry={() => refetch()} />
          ) : null}
          {!isBlocked && !loading && !error && querySpec ? (
            (() => {
              const rows = rowsFromData(querySpec.key, data as Record<string, unknown>);
              if (!rows.length) {
                return (
                  <EmptyState
                    title="No records yet"
                    description="Live GraphQL returned an empty list. Seed data or create records through an authorized workflow."
                  />
                );
              }
              const columns = Object.keys(rows[0]).slice(0, 6).map((key) => ({
                key,
                label: key,
                align: /amount|total|limit|balance|quantity|count|Orders|Chemists|Deliveries|Exceptions/i.test(key)
                  ? ("right" as const)
                  : ("left" as const),
              }));
              return <DataTable columns={columns} rows={rows} />;
            })()
          ) : null}
          {!isBlocked && !querySpec ? (
            <EmptyState
              title="Screen shell ready"
              description="Route exists for stitch parity. Wire a dedicated GraphQL operation when this workflow is prioritized."
              actionLabel="Dashboard"
              actionHref="/dashboard"
            />
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}
