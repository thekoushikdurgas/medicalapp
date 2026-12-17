"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { ADJUST_STOCK_MUTATION, STOCK_BATCHES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Stock adjustment" subtitle="WH-17">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const batches = useQuery(STOCK_BATCHES_QUERY, {
    variables: { includeUnallocatable: true, limit: 100 },
    fetchPolicy: "network-only",
  });
  const [batchId, setBatchId] = useState("");
  const [delta, setDelta] = useState("-1");
  const [reason, setReason] = useState("Cycle count correction");
  const [msg, setMsg] = useState("");
  const [adjust, mut] = useMutation(ADJUST_STOCK_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await adjust({
      variables: { batchId, quantityDelta: Number(delta), reason },
    });
    const payload = res.data?.adjustStock;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Updated ${payload?.batchNumber}: available ${payload?.quantityAvailable}`);
    batches.refetch();
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
      {batches.loading ? <LoadingSkeleton rows={2} /> : null}
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="font-body text-body-md">{msg}</p> : null}
      <select required value={batchId} onChange={(e) => setBatchId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Batch…</option>
        {(batches.data?.stockBatches || []).map((b: any) => (
          <option key={b.id} value={b.id}>{b.batchNumber} (avail {b.quantityAvailable})</option>
        ))}
      </select>
      <input required type="number" value={delta} onChange={(e) => setDelta(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" placeholder="Qty delta" />
      <input required value={reason} onChange={(e) => setReason(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" placeholder="Reason" />
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        {mut.loading ? "Applying…" : "Adjust stock"}
      </button>
    </form>
  );
}
