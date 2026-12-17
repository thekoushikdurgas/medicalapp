"use client";

import { useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { CUSTOMER_OUTSTANDING_QUERY, PAYMENTS_QUERY } from "@/lib/graphql-queries";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";

export default function Page() {
  return (
    <OpsAdminGate title="Retailer ledger" subtitle="WH-40">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const outstanding = useQuery(CUSTOMER_OUTSTANDING_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const payments = useQuery(PAYMENTS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const loading = outstanding.loading || payments.loading;
  const error = outstanding.error || payments.error;
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => { outstanding.refetch(); payments.refetch(); }} /> : null}
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Outstanding</h2>
        {!outstanding.data?.customerOutstanding?.length ? <EmptyState title="No outstanding balances" /> : (
          <DataTable
            columns={[
              { key: "shop", label: "Shop" },
              { key: "credit", label: "Credit limit", align: "right" },
              { key: "due", label: "Outstanding", align: "right" },
            ]}
            rows={(outstanding.data?.customerOutstanding || []).map((r: any) => ({
              shop: r.shopName,
              credit: `₹${Number(r.creditLimit).toLocaleString("en-IN")}`,
              due: `₹${Number(r.outstandingBalance).toLocaleString("en-IN")}`,
            }))}
          />
        )}
      </section>
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Payments</h2>
        {!payments.data?.payments?.length ? <EmptyState title="No payments" /> : (
          <DataTable
            columns={[
              { key: "num", label: "Payment" },
              { key: "amount", label: "Amount", align: "right" },
              { key: "method", label: "Method" },
              { key: "status", label: "Status" },
            ]}
            rows={(payments.data?.payments || []).map((p: any) => ({
              num: p.paymentNumber,
              amount: `₹${Number(p.amount).toLocaleString("en-IN")}`,
              method: p.paymentMethod,
              status: p.status,
            }))}
          />
        )}
      </section>
    </div>
  );
}
