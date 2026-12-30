"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { SaNav, SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { OPERATIONS_DASHBOARD_QUERY, SALES_SUMMARY_REPORT_QUERY } from "@/lib/graphql-queries";

export default function SuperAdminDashboardPage() {
  return (
    <SuperAdminGate
      title="Super Admin dashboard"
      subtitle="SA-01 · Live operations + sales KPIs"
      rightRail
      actions={
        <SaNav
          items={[
            { href: "/dashboard/super-admin/business", label: "Business" },
            { href: "/dashboard/users", label: "Staff" },
            { href: "/dashboard/system/settings", label: "System" },
          ]}
        />
      }
    >
      {() => <Body />}
    </SuperAdminGate>
  );
}

function Body() {
  const ops = useQuery(OPERATIONS_DASHBOARD_QUERY, { fetchPolicy: "network-only" });
  const sales = useQuery(SALES_SUMMARY_REPORT_QUERY, { fetchPolicy: "network-only" });
  const counts = ops.data?.operationsDashboard;
  const report = sales.data?.salesSummaryReport;
  const loading = ops.loading || sales.loading;
  const error = ops.error || sales.error;
  return (
    <>
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? (
        <ErrorPanel
          message={error.message}
          onRetry={() => {
            ops.refetch();
            sales.refetch();
          }}
        />
      ) : null}
      {!loading && !error && counts ? (
        <div className="space-y-space-6">
          <section aria-label="Operations KPIs" className="space-y-space-3">
            <h2 className="font-headline text-headline-sm">Operations pulse</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4">
              {[
                { label: "Pending orders", value: counts.pendingOrders, href: "/dashboard/super-admin/orders" },
                { label: "Pending chemists", value: counts.pendingChemists, href: "/dashboard/super-admin/retailers" },
                { label: "Open deliveries", value: counts.openDeliveries, href: "/dashboard/super-admin/deliveries" },
                { label: "Credit exceptions", value: counts.creditExceptions, href: "/dashboard/credit-limits" },
              ].map((card) => (
                <Link
                  key={card.label}
                  href={card.href}
                  className="bg-light-surface-card border border-light-border rounded-lg p-space-5 block no-underline hover:no-underline hover:border-light-primary"
                >
                  <span className="font-label text-label-md text-light-on-surface-secondary">{card.label}</span>
                  <p className="font-kpi text-kpi-value tabular-nums pt-space-1">{String(card.value)}</p>
                </Link>
              ))}
            </div>
          </section>
          <section aria-label="Finance KPIs" className="space-y-space-3">
            <h2 className="font-headline text-headline-sm">Sales & tax</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-space-4">
              {[
                { label: "Invoices", value: report?.invoice_count ?? 0, href: "/dashboard/super-admin/sales" },
                { label: "Taxable", value: report?.total_taxable_value ?? "—", href: "/dashboard/reports/gst" },
                { label: "Tax", value: report?.total_tax ?? "—", href: "/dashboard/reports/gst" },
                { label: "Grand total", value: report?.total_grand_total ?? "—", href: "/dashboard/super-admin/finance" },
              ].map((card) => (
                <Link
                  key={card.label}
                  href={card.href}
                  className="bg-light-surface-card border border-light-border rounded-lg p-space-5 block no-underline hover:no-underline hover:border-light-primary"
                >
                  <span className="font-label text-label-md text-light-on-surface-secondary">{card.label}</span>
                  <p className="font-kpi text-kpi-value tabular-nums pt-space-1">{String(card.value)}</p>
                </Link>
              ))}
            </div>
          </section>
        </div>
      ) : null}
      {!loading && !error && !counts ? (
        <EmptyState title="No dashboard data" description="Ensure seed data and GraphQL are available." />
      ) : null}
    </>
  );
}
