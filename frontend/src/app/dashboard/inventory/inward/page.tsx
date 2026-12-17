"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import {
  GOODS_RECEIPTS_QUERY,
  PRODUCTS_QUERY,
  RECEIVE_GOODS_MUTATION,
  SUPPLIERS_QUERY,
  WAREHOUSES_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Stock inward" subtitle="WH-13 · goods receipts">
      {() => <Body />}
    </OpsAdminGate>
  );
}

function Body() {
  const grns = useQuery(GOODS_RECEIPTS_QUERY, { fetchPolicy: "network-only" });
  const suppliers = useQuery(SUPPLIERS_QUERY, { variables: { limit: 20 }, fetchPolicy: "cache-and-network" });
  const warehouses = useQuery(WAREHOUSES_QUERY, { variables: { limit: 10 }, fetchPolicy: "cache-and-network" });
  const products = useQuery(PRODUCTS_QUERY, { variables: { page: 1, perPage: 20 }, fetchPolicy: "cache-and-network" });
  const [supplierId, setSupplierId] = useState("");
  const [warehouseId, setWarehouseId] = useState("");
  const [productId, setProductId] = useState("");
  const [batchNumber, setBatchNumber] = useState("");
  const [qty, setQty] = useState("10");
  const [expiry, setExpiry] = useState("");
  const [msg, setMsg] = useState("");
  const [receiveGoods, mut] = useMutation(RECEIVE_GOODS_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await receiveGoods({
      variables: {
        supplierId,
        warehouseId,
        lines: [
          {
            productId,
            batchNumber,
            expiryDate: expiry,
            receivedQty: Number(qty),
            acceptedQty: Number(qty),
            rejectedQty: 0,
            freeQty: 0,
            purchaseRate: "70.00",
            mrp: "120.00",
          },
        ],
      },
    });
    const payload = res.data?.receiveGoods;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(`Posted ${payload?.grnNumber || "GRN"}`);
    setBatchNumber("");
    grns.refetch();
  }

  return (
    <div className="space-y-space-8">
      <form onSubmit={onSubmit} className="max-w-xl space-y-space-3 border border-light-border rounded-lg p-space-4">
        <h2 className="font-headline text-headline-sm">Receive goods</h2>
        {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
        {msg ? <p className="font-body text-body-md">{msg}</p> : null}
        <select required value={supplierId} onChange={(e) => setSupplierId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Supplier…</option>
          {(suppliers.data?.suppliers || []).map((s: any) => (
            <option key={s.id} value={s.id}>{s.businessName}</option>
          ))}
        </select>
        <select required value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Warehouse…</option>
          {(warehouses.data?.warehouses || []).map((w: any) => (
            <option key={w.id} value={w.id}>{w.code} — {w.name}</option>
          ))}
        </select>
        <select required value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
          <option value="">Product…</option>
          {(products.data?.products || []).map((p: any) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
        <input required placeholder="Batch number" value={batchNumber} onChange={(e) => setBatchNumber(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <input required type="date" value={expiry} onChange={(e) => setExpiry(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <input required type="number" min={1} value={qty} onChange={(e) => setQty(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
        <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
          {mut.loading ? "Posting…" : "Post GRN"}
        </button>
      </form>

      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Recent GRNs</h2>
        {grns.loading ? <LoadingSkeleton rows={4} /> : null}
        {grns.error ? <ErrorPanel message={grns.error.message} onRetry={() => grns.refetch()} /> : null}
        {!grns.loading && !grns.error && !(grns.data?.goodsReceipts?.length) ? (
          <EmptyState title="No goods receipts" description="Post accepted stock to create sellable batches." />
        ) : null}
        {!grns.loading && grns.data?.goodsReceipts?.length ? (
          <DataTable
            columns={[
              { key: "grn", label: "GRN" },
              { key: "status", label: "Status" },
              { key: "supplier", label: "Supplier" },
            ]}
            rows={grns.data.goodsReceipts.map((g: any) => ({
              grn: g.grnNumber,
              status: g.status,
              supplier: g.supplierId.slice(0, 8),
            }))}
          />
        ) : null}
        <Link href="/dashboard/purchases/create" className="inline-block mt-space-3 font-label text-label-md text-light-primary">
          Supplier purchase entry
        </Link>
      </section>
    </div>
  );
}
