"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PURCHASE_ORDERS_QUERY, SUPPLIERS_QUERY } from "@/lib/graphql-queries";

export default function SupplierPortalHomePage() {
  const suppliers = useQuery(SUPPLIERS_QUERY, { variables: { limit: 20 }, fetchPolicy: "cache-and-network" });
  const pos = useQuery(PURCHASE_ORDERS_QUERY, { fetchPolicy: "cache-and-network" });
  const loading = suppliers.loading || pos.loading;
  const error = suppliers.error || pos.error;

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Supplier portal"
          subtitle="External partner workspace — offers never increase sellable stock."
          actions={
            <Link href="/supplier/offers" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">
              Offers
            </Link>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => { suppliers.refetch(); pos.refetch(); }} /> : null}

          <section className="space-y-space-3 mb-space-6">
            <h2 className="font-headline text-headline-sm">Your supplier organisations</h2>
            {!suppliers.data?.suppliers?.length ? (
              <EmptyState title="No supplier organisation linked" description="Ask operations to onboard and link your supplier user." />
            ) : (
              <DataTable
                columns={[
                  { key: "code", label: "Code" },
                  { key: "name", label: "Business" },
                  { key: "status", label: "Status" },
                ]}
                rows={(suppliers.data.suppliers as Array<{ id: string; code: string; businessName: string; verificationStatus: string }>).map((s) => ({
                  code: s.code,
                  name: s.businessName,
                  status: s.verificationStatus,
                }))}
              />
            )}
          </section>

          <section className="space-y-space-3">
            <h2 className="font-headline text-headline-sm">Purchase order inbox</h2>
            {!pos.data?.purchaseOrders?.length ? (
              <EmptyState title="No purchase orders" />
            ) : (
              <DataTable
                columns={[
                  { key: "po", label: "PO #" },
                  { key: "status", label: "Status" },
                  { key: "total", label: "Total", align: "right" },
                ]}
                rows={(pos.data.purchaseOrders as Array<{ id: string; poNumber: string; status: string; totalAmount: string }>).map((po) => ({
                  po: <Link href={`/supplier/purchase-orders/${po.id}`} className="text-light-primary">{po.poNumber}</Link>,
                  status: po.status,
                  total: `₹${Number(po.totalAmount).toLocaleString("en-IN")}`,
                }))}
              />
            )}
          </section>
        </AppShell>
      )}
    </AuthGuard>
  );
}
