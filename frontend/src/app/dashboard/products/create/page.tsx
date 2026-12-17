"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { CREATE_PRODUCT_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Add product" subtitle="WH-04">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [packSize, setPackSize] = useState("Strip of 10");
  const [hsnCode, setHsnCode] = useState("3004");
  const [mrp, setMrp] = useState("100");
  const [msg, setMsg] = useState("");
  const [createProduct, { loading, error }] = useMutation(CREATE_PRODUCT_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await createProduct({
      variables: {
        name,
        packSize,
        hsnCode: hsnCode || null,
        defaultMrp: mrp || null,
      },
    });
    const payload = res.data?.createProduct;
    if (payload?.__typename === "AuthErrorType" || payload?.code) {
      setMsg(payload.message || "Create failed");
      return;
    }
    if (payload?.id) router.push(`/dashboard/products/${payload.id}`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-4">
      {error ? <ErrorPanel message={error.message} /> : null}
      {msg ? <p className="font-body text-body-md text-light-danger">{msg}</p> : null}
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Name</span>
        <input required value={name} onChange={(e) => setName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Pack size</span>
        <input required value={packSize} onChange={(e) => setPackSize(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">HSN</span>
        <input value={hsnCode} onChange={(e) => setHsnCode(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      <label className="block space-y-space-1">
        <span className="font-label text-label-md">Default MRP</span>
        <input value={mrp} onChange={(e) => setMrp(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      </label>
      <button type="submit" disabled={loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        {loading ? "Saving…" : "Create product"}
      </button>
    </form>
  );
}
