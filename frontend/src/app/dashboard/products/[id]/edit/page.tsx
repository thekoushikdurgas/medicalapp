"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { PRODUCT_QUERY, UPDATE_PRODUCT_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Edit product" subtitle="WH-05">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const params = useParams();
  const id = String(params?.id || "");
  const router = useRouter();
  const { data, loading, error, refetch } = useQuery(PRODUCT_QUERY, {
    variables: { id },
    skip: !id,
    fetchPolicy: "network-only",
  });
  const [name, setName] = useState("");
  const [packSize, setPackSize] = useState("");
  const [manufacturer, setManufacturer] = useState("");
  const [category, setCategory] = useState("");
  const [composition, setComposition] = useState("");
  const [hsnCode, setHsnCode] = useState("");
  const [mrp, setMrp] = useState("");
  const [msg, setMsg] = useState("");
  const [updateProduct, mut] = useMutation(UPDATE_PRODUCT_MUTATION);

  useEffect(() => {
    const p = data?.product;
    if (!p) return;
    setName(p.name || "");
    setPackSize(p.packSize || "");
    setManufacturer(p.manufacturer || "");
    setCategory(p.category || "");
    setComposition(p.composition || "");
    setHsnCode(p.hsnCode || "");
    setMrp(p.mrp != null ? String(p.mrp) : "");
  }, [data]);

  if (loading) return <LoadingSkeleton rows={5} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!data?.product) return <p>Product not found. <Link href="/dashboard/products">Back</Link></p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await updateProduct({
      variables: {
        productId: id,
        name,
        packSize,
        manufacturer: manufacturer || null,
        category: category || null,
        composition: composition || null,
        hsnCode: hsnCode || null,
        defaultMrp: mrp || null,
      },
    });
    const payload = res.data?.updateProduct;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    router.push(`/dashboard/products/${id}`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-4">
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      {[
        ["Name", name, setName],
        ["Pack size", packSize, setPackSize],
        ["Manufacturer", manufacturer, setManufacturer],
        ["Category", category, setCategory],
        ["Composition", composition, setComposition],
        ["HSN", hsnCode, setHsnCode],
        ["MRP", mrp, setMrp],
      ].map(([label, value, setter]) => (
        <label key={String(label)} className="block space-y-space-1">
          <span className="font-label text-label-md">{String(label)}</span>
          <input
            value={String(value)}
            onChange={(e) => (setter as (v: string) => void)(e.target.value)}
            className="w-full h-10 px-space-3 rounded border border-light-border-strong"
          />
        </label>
      ))}
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        {mut.loading ? "Saving…" : "Save changes"}
      </button>
    </form>
  );
}
