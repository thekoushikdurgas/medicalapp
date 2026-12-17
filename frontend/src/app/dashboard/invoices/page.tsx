"use client";

import { useState } from "react";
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
  ADVANCE_PAYMENTS_QUERY,
  CREDIT_NOTES_QUERY,
  DELIVERY_CHALLANS_QUERY,
  INVOICES_QUERY,
} from "@/lib/graphql-queries";

type Tab = "invoices" | "challans" | "returns" | "advances";

export default function InvoicesPage() {
  const [tab, setTab] = useState<Tab>("invoices");
  const invoices = useQuery(INVOICES_QUERY, { fetchPolicy: "cache-and-network", skip: tab !== "invoices" });
  const challans = useQuery(DELIVERY_CHALLANS_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "cache-and-network",
    skip: tab !== "challans",
  });
  const returns = useQuery(CREDIT_NOTES_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "cache-and-network",
    skip: tab !== "returns",
  });
  const advances = useQuery(ADVANCE_PAYMENTS_QUERY, {
    variables: { limit: 50 },
    fetchPolicy: "cache-and-network",
    skip: tab !== "advances",
  });

  const tabs: { id: Tab; label: string }[] = [
    { id: "invoices", label: "Tax invoices" },
    { id: "challans", label: "Delivery challans" },
    { id: "returns", label: "Credit notes" },
    { id: "advances", label: "Advance payments" },
  ];

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Finance cockpit"
          subtitle="Invoices, challans, returns, and advances from live GraphQL."
          rightRail={["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(String(user.role)) ? "invoices" : false}
          actions={
            <div className="flex gap-space-2">
              <Link href="/dashboard/challans" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">
                Challans
              </Link>
              <Link href="/dashboard/payments/advance" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline hover:no-underline font-label text-label-md">
                Record advance
              </Link>
              <Link href="/dashboard/ledger" className="h-10 px-space-3 inline-flex items-center rounded border border-light-border-strong no-underline font-label text-label-md">
                Ledger
              </Link>
            </div>
          }
        >
          <h2 className="sr-only">Finance documents</h2>
          <div className="flex flex-wrap gap-space-2 mb-space-4" role="tablist" aria-label="Finance tabs">
            {tabs.map((t) => (
              <button
                key={t.id}
                type="button"
                role="tab"
                aria-selected={tab === t.id}
                onClick={() => setTab(t.id)}
                className={`h-10 px-space-4 rounded font-label text-label-md border ${tab === t.id
                    ? "bg-light-primary text-light-on-primary border-light-primary"
                    : "border-light-border-strong bg-light-surface-card"
                  }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          {tab === "invoices" ? (
            <TabBody
              loading={invoices.loading}
              error={invoices.error?.message}
              onRetry={() => invoices.refetch()}
              empty={!invoices.data?.invoices?.length}
              emptyTitle="No invoices"
            >
              <DataTable
                columns={[
                  { key: "number", label: "Invoice" },
                  { key: "order", label: "Order" },
                  { key: "total", label: "Grand total", align: "right" },
                  { key: "status", label: "Status" },
                ]}
                rows={(invoices.data?.invoices ?? []).map(
                  (inv: { id: string; invoiceNumber: string; orderId?: string | null; grandTotal: string; status: string }) => ({
                    number: (
                      <Link href={`/dashboard/invoices/${inv.id}`} className="text-light-primary">
                        {inv.invoiceNumber}
                      </Link>
                    ),
                    order: inv.orderId ? inv.orderId.slice(0, 8) : "—",
                    total: `₹${Number(inv.grandTotal).toLocaleString("en-IN", { minimumFractionDigits: 2 })}`,
                    status: <StatusBadge label={inv.status} tone="success" />,
                  }),
                )}
              />
            </TabBody>
          ) : null}

          {tab === "challans" ? (
            <TabBody
              loading={challans.loading}
              error={challans.error?.message}
              onRetry={() => challans.refetch()}
              empty={!challans.data?.deliveryChallans?.length}
              emptyTitle="No delivery challans"
            >
              <DataTable
                columns={[
                  { key: "number", label: "Challan" },
                  { key: "order", label: "Order" },
                  { key: "cartons", label: "Cartons", align: "right" },
                  { key: "status", label: "Status" },
                ]}
                rows={(challans.data?.deliveryChallans ?? []).map(
                  (c: { id: string; challanNumber: string; orderId: string; totalCartons?: number; status: string }) => ({
                    number: c.challanNumber,
                    order: c.orderId.slice(0, 8),
                    cartons: c.totalCartons ?? "—",
                    status: <StatusBadge label={c.status} tone="info" />,
                  }),
                )}
              />
            </TabBody>
          ) : null}

          {tab === "returns" ? (
            <TabBody
              loading={returns.loading}
              error={returns.error?.message}
              onRetry={() => returns.refetch()}
              empty={!returns.data?.creditNotes?.length}
              emptyTitle="No credit notes"
            >
              <DataTable
                columns={[
                  { key: "number", label: "Credit note" },
                  { key: "invoice", label: "Invoice" },
                  { key: "total", label: "Amount", align: "right" },
                  { key: "reason", label: "Reason" },
                ]}
                rows={(returns.data?.creditNotes ?? []).map(
                  (c: {
                    id: string;
                    creditNoteNumber: string;
                    invoiceId: string;
                    grandTotal: string;
                    reason: string;
                  }) => ({
                    number: c.creditNoteNumber,
                    invoice: c.invoiceId.slice(0, 8),
                    total: `₹${Number(c.grandTotal).toLocaleString("en-IN")}`,
                    reason: c.reason,
                  }),
                )}
              />
            </TabBody>
          ) : null}

          {tab === "advances" ? (
            <TabBody
              loading={advances.loading}
              error={advances.error?.message}
              onRetry={() => advances.refetch()}
              empty={!advances.data?.advancePayments?.length}
              emptyTitle="No advance payments"
            >
              <DataTable
                columns={[
                  { key: "receipt", label: "Receipt" },
                  { key: "amount", label: "Amount", align: "right" },
                  { key: "unapplied", label: "Unapplied", align: "right" },
                  { key: "method", label: "Method" },
                ]}
                rows={(advances.data?.advancePayments ?? []).map(
                  (a: {
                    id: string;
                    receiptNumber: string;
                    amount: string;
                    unappliedAmount: string;
                    paymentMethod: string;
                  }) => ({
                    receipt: a.receiptNumber,
                    amount: `₹${Number(a.amount).toLocaleString("en-IN")}`,
                    unapplied: `₹${Number(a.unappliedAmount).toLocaleString("en-IN")}`,
                    method: a.paymentMethod,
                  }),
                )}
              />
            </TabBody>
          ) : null}
        </AppShell>
      )}
    </AuthGuard>
  );
}

function TabBody({
  loading,
  error,
  onRetry,
  empty,
  emptyTitle,
  children,
}: {
  loading: boolean;
  error?: string;
  onRetry: () => void;
  empty: boolean;
  emptyTitle: string;
  children: React.ReactNode;
}) {
  if (loading) return <LoadingSkeleton />;
  if (error) return <ErrorPanel message={error} onRetry={onRetry} />;
  if (empty) return <EmptyState title={emptyTitle} />;
  return <>{children}</>;
}
