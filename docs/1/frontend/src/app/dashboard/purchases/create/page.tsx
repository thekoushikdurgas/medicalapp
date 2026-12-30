"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import {
  CREATE_PURCHASE_ORDER_MUTATION,
  PRODUCTS_QUERY,
  SUPPLIERS_QUERY,
  WAREHOUSES_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Supplier purchase entry" subtitle="WH-14">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const router = useRouter();
  const suppliers = useQuery(SUPPLIERS_QUERY, { variables: { limit: 20 } });
  const warehouses = useQuery(WAREHOUSES_QUERY, { variables: { limit: 10 } });
  const products = useQuery(PRODUCTS_QUERY, { variables: { page: 1, perPage: 30 } });
  const [supplierId, setSupplierId] = useState("");
  const [warehouseId, setWarehouseId] = useState("");
  const [productId, setProductId] = useState("");
  const [qty, setQty] = useState("50");
  const [unitCost, setUnitCost] = useState("70");
  const [msg, setMsg] = useState("");
  const [createPo, mut] = useMutation(CREATE_PURCHASE_ORDER_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await createPo({
      variables: {
        supplierId,
        warehouseId,
        items: [{ productId, orderedQty: Number(qty), unitCost }],
      },
    });
    const payload = res.data?.createPurchaseOrder;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    if (payload?.id) router.push(`/dashboard/purchases/${payload.id}`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <select required value={supplierId} onChange={(e) => setSupplierId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Supplier…</option>
        {(suppliers.data?.suppliers || []).map((s: any) => (
          <option key={s.id} value={s.id}>{s.businessName}</option>
        ))}
      </select>
      <select required value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Warehouse…</option>
        {(warehouses.data?.warehouses || []).map((w: any) => (
          <option key={w.id} value={w.id}>{w.code}</option>
        ))}
      </select>
      <select required value={productId} onChange={(e) => setProductId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Product…</option>
        {(products.data?.products || []).map((p: any) => (
          <option key={p.id} value={p.id}>{p.name}</option>
        ))}
      </select>
      <input required type="number" min={1} value={qty} onChange={(e) => setQty(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" placeholder="Qty" />
      <input required value={unitCost} onChange={(e) => setUnitCost(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" placeholder="Unit cost" />
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        {mut.loading ? "Creating…" : "Create PO"}
      </button>
    </form>
  );
}
