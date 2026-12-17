"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SideDrawer } from "@/components/ui/SideDrawer";
import { StatusBadge } from "@/components/ui/StatusBadge";
import {
  REVIEW_CHEMIST_MUTATION,
  SHOPKEEPERS_QUERY,
  UPDATE_CREDIT_LIMIT_MUTATION,
} from "@/lib/graphql-queries";

type Retailer = {
  id: string;
  shopName: string;
  ownerName: string;
  phone?: string;
  area?: string;
  gstin?: string;
  drugLicenseNo?: string;
  creditLimit: string;
  outstandingBalance: string;
  verificationStatus: string;
};

export default function RetailersPage() {
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<Retailer | null>(null);
  const [creditLimit, setCreditLimit] = useState("");
  const [reason, setReason] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const { data, loading, error, refetch } = useQuery(SHOPKEEPERS_QUERY, {
    variables: { search: search.trim() || null, limit: 50 },
    fetchPolicy: "cache-and-network",
  });
  const [reviewChemist, reviewState] = useMutation(REVIEW_CHEMIST_MUTATION);
  const [updateCredit, creditState] = useMutation(UPDATE_CREDIT_LIMIT_MUTATION);
  const rows: Retailer[] = data?.shopkeepers ?? [];

  function openDrawer(r: Retailer) {
    setSelected(r);
    setCreditLimit(String(r.creditLimit ?? ""));
    setReason("");
    setMsg(null);
  }

  async function onApprove(approve: boolean) {
    if (!selected) return;
    setMsg(null);
    const res = await reviewChemist({
      variables: {
        profileId: selected.id,
        approve,
        rejectionReason: approve ? null : reason || "Rejected by admin",
      },
    });
    const payload = res.data?.reviewChemist;
    setMsg(payload?.message || (payload?.code ? payload.message : "Updated"));
    refetch();
  }

  async function onCredit(e: FormEvent) {
    e.preventDefault();
    if (!selected) return;
    setMsg(null);
    if (!reason.trim()) {
      setMsg("Reason is required for credit limit changes.");
      return;
    }
    const res = await updateCredit({
      variables: {
        profileId: selected.id,
        creditLimit,
        reason: reason.trim(),
      },
    });
    const payload = res.data?.updateChemistCreditLimit;
    setMsg(payload?.message || (payload?.code ? payload.message : "Credit updated"));
    refetch();
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Retailer directory"
          subtitle="Approved and pending chemists from live directory API."
          rightRail="retailers"
          actions={
            <div className="flex gap-space-2">
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search chemist, beat, or DL #..."
                aria-label="Search retailers"
                className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card"
              />
              <Link
                href="/dashboard/retailers/create"
                className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline font-label text-label-md"
              >
                Add retailer
              </Link>
            </div>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? (
            <EmptyState title="No chemists" actionLabel="Add retailer" actionHref="/dashboard/retailers/create" />
          ) : null}
          {!loading && !error && rows.length ? (
            <section aria-label="Retailer directory" className="space-y-space-3">
              <div className="flex items-center justify-between gap-space-3">
                <h2 className="font-headline text-headline-sm">Chemists</h2>
                <p className="font-caption text-caption text-light-on-surface-muted tabular-nums">
                  {rows.length} shown
                </p>
              </div>
            <DataTable
              columns={[
                { key: "shop", label: "Shop" },
                { key: "area", label: "Area" },
                { key: "credit", label: "Credit", align: "right" },
                { key: "outstanding", label: "Outstanding", align: "right" },
                { key: "status", label: "Status" },
                { key: "actions", label: "" },
              ]}
              rows={rows.map((r) => ({
                shop: (
                  <Link href={`/dashboard/retailers/${r.id}`} className="text-light-primary">
                    {r.shopName}
                    <span className="block font-caption text-caption text-light-on-surface-muted">{r.ownerName}</span>
                  </Link>
                ),
                area: r.area || "—",
                credit: `₹${Number(r.creditLimit).toLocaleString("en-IN")}`,
                outstanding: `₹${Number(r.outstandingBalance).toLocaleString("en-IN")}`,
                status: (
                  <StatusBadge
                    label={r.verificationStatus}
                    tone={
                      r.verificationStatus === "APPROVED"
                        ? "success"
                        : r.verificationStatus === "PENDING"
                          ? "warning"
                          : "danger"
                    }
                  />
                ),
                actions: (
                  <button type="button" className="font-label text-label-md text-light-primary" onClick={() => openDrawer(r)}>
                    KYC / Credit
                  </button>
                ),
              }))}
            />
            </section>
          ) : null}

          <SideDrawer open={!!selected} onClose={() => setSelected(null)} title={selected?.shopName || "Retailer"}>
            {selected ? (
              <div className="space-y-space-4">
                <div className="font-body text-body-md space-y-space-1">
                  <p>
                    <strong>Owner:</strong> {selected.ownerName}
                  </p>
                  <p>
                    <strong>Phone:</strong> {selected.phone || "—"}
                  </p>
                  <p>
                    <strong>GSTIN:</strong> {selected.gstin || "—"}
                  </p>
                  <p>
                    <strong>Drug license:</strong> {selected.drugLicenseNo || "—"}
                  </p>
                  <p>
                    <strong>Status:</strong> {selected.verificationStatus}
                  </p>
                </div>

                {["SUPER_ADMIN", "ADMIN"].includes(String(user.role)) && selected.verificationStatus === "PENDING" ? (
                  <div className="flex gap-space-2">
                    <button
                      type="button"
                      disabled={reviewState.loading}
                      onClick={() => onApprove(true)}
                      className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary"
                    >
                      Approve KYC
                    </button>
                    <button
                      type="button"
                      disabled={reviewState.loading}
                      onClick={() => onApprove(false)}
                      className="h-10 px-space-4 rounded border border-light-border-strong"
                    >
                      Reject
                    </button>
                  </div>
                ) : null}

                {["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(String(user.role)) ? (
                  <form onSubmit={onCredit} className="space-y-space-3 border-t border-light-border pt-space-4">
                    <h3 className="font-headline text-headline-sm m-0">Adjust credit limit</h3>
                    <label className="block space-y-space-1 font-label text-label-md">
                      Credit limit (₹)
                      <input
                        required
                        type="number"
                        step="0.01"
                        value={creditLimit}
                        onChange={(e) => setCreditLimit(e.target.value)}
                        className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                      />
                    </label>
                    <label className="block space-y-space-1 font-label text-label-md">
                      Reason (required)
                      <input
                        required
                        value={reason}
                        onChange={(e) => setReason(e.target.value)}
                        className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                      />
                    </label>
                    <button
                      type="submit"
                      disabled={creditState.loading}
                      className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary"
                    >
                      {creditState.loading ? "Saving…" : "Update credit"}
                    </button>
                  </form>
                ) : null}

                {msg ? <p className="font-label text-label-md">{msg}</p> : null}
                <Link href={`/dashboard/retailers/${selected.id}`} className="text-light-primary font-label text-label-md">
                  Open full profile
                </Link>
              </div>
            ) : null}
          </SideDrawer>
        </AppShell>
      )}
    </AuthGuard>
  );
}
