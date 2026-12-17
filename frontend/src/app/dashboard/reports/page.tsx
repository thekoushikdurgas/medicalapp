"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatCard } from "@/components/ui/StatCard";
import { INVENTORY_HEALTH_REPORT_QUERY, SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function ReportsHubPage() {
  const sales = useQuery(SALES_SUMMARY_REPORT_QUERY, { fetchPolicy: "cache-and-network" });
  const inventory = useQuery(INVENTORY_HEALTH_REPORT_QUERY, { fetchPolicy: "cache-and-network" });

  const salesJson = sales.data?.salesSummaryReport as Record<string, unknown> | undefined;
  const invJson = inventory.data?.inventoryHealthReport as Record<string, unknown> | undefined;

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Reports hub"
          subtitle="Live statutory and operational reports — no hardcoded tables."
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4 mb-space-6">
            <StatCard label="Sales summary" value="Open" href="/dashboard/reports/sales" sub="Turnover & top SKUs" />
            <StatCard label="GST / GSTR-1" value="Open" href="/dashboard/reports/gst" sub="B2B invoice prep" />
            <StatCard label="Stock health" value="Open" href="/dashboard/reports/stock" sub="FEFO & slow movers" />
            <StatCard label="Purchases" value="Open" href="/dashboard/reports/purchases" sub="PO & GRN analytics" />
          </div>

          {(sales.loading || inventory.loading) && <LoadingSkeleton rows={3} />}
          {sales.error ? <ErrorPanel message={sales.error.message} onRetry={() => sales.refetch()} /> : null}
          {inventory.error ? (
            <ErrorPanel message={inventory.error.message} onRetry={() => inventory.refetch()} />
          ) : null}

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-space-4">
            <section className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-3">
              <h2 className="font-headline text-headline-sm">Sales snapshot</h2>
              {!sales.loading && !salesJson ? (
                <EmptyState title="No sales report data" description="Place and invoice orders to populate this report." />
              ) : null}
              {salesJson ? (
                <pre className="font-caption text-caption overflow-auto max-h-64 m-0 whitespace-pre-wrap">
                  {JSON.stringify(salesJson, null, 2)}
                </pre>
              ) : null}
              <Link href="/dashboard/reports/sales" className="font-label text-label-md text-light-primary">
                Full sales report
              </Link>
            </section>
            <section className="bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-3">
              <h2 className="font-headline text-headline-sm">Inventory health</h2>
              {!inventory.loading && !invJson ? (
                <EmptyState title="No inventory report data" description="Post goods receipts to populate batch health." />
              ) : null}
              {invJson ? (
                <pre className="font-caption text-caption overflow-auto max-h-64 m-0 whitespace-pre-wrap">
                  {JSON.stringify(invJson, null, 2)}
                </pre>
              ) : null}
              <Link href="/dashboard/reports/stock" className="font-label text-label-md text-light-primary">
                Full stock report
              </Link>
            </section>
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}
