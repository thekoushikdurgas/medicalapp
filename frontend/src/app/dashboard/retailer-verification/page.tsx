"use client";

import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { REVIEW_CHEMIST_MUTATION, SHOPKEEPERS_QUERY } from "@/lib/graphql-queries";

export default function RetailerVerificationPage() {
  const { data, loading, error, refetch } = useQuery(SHOPKEEPERS_QUERY, {
    variables: { status: "PENDING", limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const [review, { loading: reviewing }] = useMutation(REVIEW_CHEMIST_MUTATION);
  const rows = data?.shopkeepers ?? [];

  async function decide(profileId: string, approve: boolean) {
    await review({
      variables: {
        profileId,
        approve,
        rejectionReason: approve ? null : "Documents incomplete",
      },
    });
    await refetch();
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Retailer verification" subtitle="Approve or reject pending chemist KYC.">
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? <EmptyState title="Verification queue empty" /> : null}
          <div className="space-y-space-3">
            {rows.map((app: { id: string; shopName: string; ownerName: string; phone?: string; gstin?: string; drugLicenseNo?: string }) => (
              <article key={app.id} className="bg-light-surface-card border border-light-border rounded-lg p-space-5 flex flex-col sm:flex-row sm:items-center justify-between gap-space-3">
                <div>
                  <h2 className="font-headline text-headline-sm">{app.shopName}</h2>
                  <p className="font-body text-body-md text-light-on-surface-secondary">{app.ownerName} · {app.phone || "—"}</p>
                  <p className="font-caption text-caption text-light-on-surface-muted">GSTIN {app.gstin || "—"} · DL {app.drugLicenseNo || "—"}</p>
                </div>
                <div className="flex gap-space-2">
                  <button type="button" disabled={reviewing} onClick={() => decide(app.id, true)} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">
                    Approve
                  </button>
                  <button type="button" disabled={reviewing} onClick={() => decide(app.id, false)} className="h-10 px-space-4 rounded border border-light-border font-label text-label-md disabled:opacity-60">
                    Reject
                  </button>
                </div>
              </article>
            ))}
          </div>
        </AppShell>
      )}
    </AuthGuard>
  );
}
