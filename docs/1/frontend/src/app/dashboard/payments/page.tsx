"use client";

import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { CUSTOMER_OUTSTANDING_QUERY, PAYMENTS_QUERY } from "@/lib/graphql-queries";

export default function PaymentsPage() {
  const payments = useQuery(PAYMENTS_QUERY, { variables: { limit: 50 }, fetchPolicy: "cache-and-network" });
  const outstanding = useQuery(CUSTOMER_OUTSTANDING_QUERY, { variables: { limit: 50 }, fetchPolicy: "cache-and-network" });
  const loading = payments.loading || outstanding.loading;
  const error = payments.error || outstanding.error;

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Outstanding payments" subtitle="Customer balances and recorded payments.">
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => { payments.refetch(); outstanding.refetch(); }} /> : null}

          <section className="space-y-space-3 mb-space-6">
            <h2 className="font-headline text-headline-sm">Outstanding chemists</h2>
            {!outstanding.data?.customerOutstanding?.length ? (
              <EmptyState title="No outstanding balances" />
            ) : (
              <DataTable
                columns={[
                  { key: "shop", label: "Shop" },
                  { key: "credit", label: "Credit limit", align: "right" },
                  { key: "due", label: "Outstanding", align: "right" },
                ]}
                rows={(outstanding.data.customerOutstanding as Array<{ id: string; shopName: string; ownerName: string; creditLimit: string; outstandingBalance: string }>).map((r) => ({
                  shop: `${r.shopName} (${r.ownerName})`,
                  credit: `₹${Number(r.creditLimit).toLocaleString("en-IN")}`,
                  due: `₹${Number(r.outstandingBalance).toLocaleString("en-IN")}`,
                }))}
              />
            )}
          </section>

          <section className="space-y-space-3">
            <h2 className="font-headline text-headline-sm">Payment history</h2>
            {!payments.data?.payments?.length ? (
              <EmptyState title="No payments recorded" />
            ) : (
              <DataTable
                columns={[
                  { key: "number", label: "Payment #" },
                  { key: "method", label: "Method" },
                  { key: "amount", label: "Amount", align: "right" },
                  { key: "status", label: "Status" },
                  { key: "paidAt", label: "Paid at" },
                ]}
                rows={(payments.data.payments as Array<{ id: string; paymentNumber: string; paymentMethod: string; amount: string; status: string; paidAt: string }>).map((p) => ({
                  number: p.paymentNumber,
                  method: p.paymentMethod,
                  amount: `₹${Number(p.amount).toLocaleString("en-IN")}`,
                  status: p.status,
                  paidAt: p.paidAt,
                }))}
              />
            )}
          </section>
        </AppShell>
      )}
    </AuthGuard>
  );
}
