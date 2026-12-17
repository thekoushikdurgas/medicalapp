"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import {
  ADVANCE_PAYMENTS_QUERY,
  RECORD_PAYMENT_MUTATION,
  SHOPKEEPERS_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Advance payment entry" subtitle="WH-38">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const advances = useQuery(ADVANCE_PAYMENTS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const chemists = useQuery(SHOPKEEPERS_QUERY, { variables: { limit: 30 } });
  const [profileId, setProfileId] = useState("");
  const [amount, setAmount] = useState("1000");
  const [method, setMethod] = useState("BANK_TRANSFER");
  const [refNo, setRefNo] = useState("");
  const [msg, setMsg] = useState("");
  const [record, mut] = useMutation(RECORD_PAYMENT_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await record({
      variables: {
        shopkeeperProfileId: profileId,
        amount,
        paymentMethod: method,
        referenceNumber: refNo || null,
        idempotencyKey: `adv-${profileId}-${Date.now()}`,
      },
    });
    const payload = res.data?.recordPayment;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(payload?.message || "Recorded");
    advances.refetch();
  }

  return (
    <div className="space-y-space-6">
      <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
        {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
        {msg ? <p>{msg}</p> : null}
        <select required value={profileId} onChange={(e) => setProfileId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Chemist…</option>
          {(chemists.data?.shopkeepers || []).map((s: any) => (
            <option key={s.id} value={s.id}>{s.shopName}</option>
          ))}
        </select>
        <input required value={amount} onChange={(e) => setAmount(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <select value={method} onChange={(e) => setMethod(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="BANK_TRANSFER">Bank transfer</option>
          <option value="UPI">UPI</option>
          <option value="CASH">Cash</option>
          <option value="CHEQUE">Cheque</option>
        </select>
        <input value={refNo} onChange={(e) => setRefNo(e.target.value)} placeholder="Reference" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
          Record payment
        </button>
        <p className="font-caption text-caption text-light-on-surface-muted">
          Uses payment collection API; seeded advances appear in the list below.
        </p>
      </form>
      {advances.loading ? <LoadingSkeleton rows={3} /> : null}
      {advances.error ? <ErrorPanel message={advances.error.message} onRetry={() => advances.refetch()} /> : null}
      {!advances.loading && !(advances.data?.advancePayments?.length) ? (
        <EmptyState title="No advance receipts" />
      ) : null}
      {advances.data?.advancePayments?.length ? (
        <DataTable
          columns={[
            { key: "num", label: "Receipt" },
            { key: "amount", label: "Amount", align: "right" },
            { key: "unapplied", label: "Unapplied", align: "right" },
            { key: "method", label: "Method" },
          ]}
          rows={advances.data.advancePayments.map((a: any) => ({
            num: a.receiptNumber,
            amount: `₹${Number(a.amount).toLocaleString("en-IN")}`,
            unapplied: `₹${Number(a.unappliedAmount).toLocaleString("en-IN")}`,
            method: a.paymentMethod,
          }))}
        />
      ) : null}
    </div>
  );
}
