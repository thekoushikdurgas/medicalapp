"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SHOPKEEPERS_QUERY, UPDATE_CREDIT_LIMIT_MUTATION } from "@/lib/graphql-queries";

export default function CreditLimitsPage() {
  const { data, loading, error, refetch } = useQuery(SHOPKEEPERS_QUERY, {
    variables: { status: "APPROVED", limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const [updateLimit, { loading: saving, error: saveError }] = useMutation(UPDATE_CREDIT_LIMIT_MUTATION);
  const [profileId, setProfileId] = useState("");
  const [limit, setLimit] = useState("");
  const [reason, setReason] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const rows = data?.shopkeepers ?? [];

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    const result = await updateLimit({
      variables: {
        profileId,
        creditLimit: limit,
        reason,
      },
    });
    const payload = result.data?.updateChemistCreditLimit;
    if (payload?.__typename === "AuthErrorType") {
      setMessage(payload.message);
      return;
    }
    setMessage(payload?.message || "Credit limit updated");
    setReason("");
    await refetch();
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Credit limit management" subtitle="Authorized adjustments only — audited on the server.">
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="No approved chemists" /> : null}
          {!loading && !error && rows.length ? (
            <DataTable
              columns={[
                { key: "shop", label: "Shop" },
                { key: "credit", label: "Limit", align: "right" },
                { key: "outstanding", label: "Outstanding", align: "right" },
                { key: "action", label: "Select" },
              ]}
              rows={rows.map((r: { id: string; shopName: string; creditLimit: string; outstandingBalance: string }) => ({
                shop: r.shopName,
                credit: `₹${Number(r.creditLimit).toLocaleString("en-IN")}`,
                outstanding: `₹${Number(r.outstandingBalance).toLocaleString("en-IN")}`,
                action: (
                  <button type="button" className="text-light-primary font-label text-label-md" onClick={() => { setProfileId(r.id); setLimit(String(r.creditLimit)); }}>
                    Adjust
                  </button>
                ),
              }))}
            />
          ) : null}

          <form onSubmit={onSubmit} className="mt-space-6 bg-light-surface-card border border-light-border rounded-lg p-space-5 space-y-space-3 max-w-xl">
            <h2 className="font-headline text-headline-sm">Update credit limit</h2>
            <label className="block space-y-space-1">
              <span className="font-label text-label-md">Profile ID</span>
              <input required value={profileId} onChange={(e) => setProfileId(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
            </label>
            <label className="block space-y-space-1">
              <span className="font-label text-label-md">New limit (INR)</span>
              <input required value={limit} onChange={(e) => setLimit(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
            </label>
            <label className="block space-y-space-1">
              <span className="font-label text-label-md">Reason</span>
              <textarea required value={reason} onChange={(e) => setReason(e.target.value)} rows={3} className="w-full px-space-3 py-space-2 rounded border border-light-border-strong" placeholder="e.g., Consistent 90-day on-time settlement; seasonal winter demand increase." />
            </label>
            {saveError ? <ErrorPanel message={saveError.message} /> : null}
            {message ? <p className="font-body text-body-md text-success">{message}</p> : null}
            <button type="submit" disabled={saving} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
              {saving ? "Saving…" : "Save credit limit"}
            </button>
          </form>
        </AppShell>
      )}
    </AuthGuard>
  );
}
