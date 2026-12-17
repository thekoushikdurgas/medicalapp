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
import { CREATE_PRODUCT_MUTATION, PRODUCTS_QUERY } from "@/lib/graphql-queries";

type ProductRow = {
  id: string;
  name: string;
  composition?: string;
  manufacturer?: string;
  packSize: string;
  hsnCode?: string;
  mrp?: string;
  availability: string;
};

export default function ProductsPage() {
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<ProductRow | null>(null);
  const [addOpen, setAddOpen] = useState(false);
  const [name, setName] = useState("");
  const [packSize, setPackSize] = useState("10S");
  const [hsnCode, setHsnCode] = useState("");
  const [defaultMrp, setDefaultMrp] = useState("");
  const [formMsg, setFormMsg] = useState<string | null>(null);

  const { data, loading, error, refetch } = useQuery(PRODUCTS_QUERY, {
    variables: { search: search.trim() || null, page: 1, perPage: 50 },
    fetchPolicy: "cache-and-network",
  });
  const [createProduct, createState] = useMutation(CREATE_PRODUCT_MUTATION);
  const rows: ProductRow[] = data?.products ?? [];
  const canManage = (role: string) => ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"].includes(role);

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    setFormMsg(null);
    const res = await createProduct({
      variables: {
        name: name.trim(),
        packSize: packSize.trim(),
        hsnCode: hsnCode.trim() || null,
        defaultMrp: defaultMrp ? defaultMrp : null,
      },
    });
    const payload = res.data?.createProduct;
    if (payload?.code) {
      setFormMsg(payload.message);
      return;
    }
    setAddOpen(false);
    setName("");
    setPackSize("10S");
    setHsnCode("");
    setDefaultMrp("");
    refetch();
  }

  return (
    <AuthGuard>
      {(user) => (
        <AppShell
          user={user}
          title="Product catalogue"
          subtitle="Medicine SKUs from the live catalogue API."
          rightRail={canManage(String(user.role)) ? "products" : false}
          actions={
            <div className="flex gap-space-2">
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter by brand, salt, or manufacturer..."
                aria-label="Search products"
                className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
              />
              {canManage(String(user.role)) ? (
                <button
                  type="button"
                  onClick={() => setAddOpen(true)}
                  className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary font-label text-label-md"
                >
                  Add product SKU
                </button>
              ) : null}
            </div>
          }
        >
          {loading ? <LoadingSkeleton /> : null}
          {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
          {!loading && !error && !rows.length ? (
            <EmptyState
              title="No products"
              description="Catalogue is empty. Warehouse staff can create SKUs."
              actionLabel="Add product"
              actionHref="/dashboard/products/create"
            />
          ) : null}
          {!loading && !error && rows.length ? (
            <section aria-label="Product catalogue" className="space-y-space-3">
              <div className="flex items-center justify-between gap-space-3">
                <h2 className="font-headline text-headline-sm">SKUs</h2>
                <p className="font-caption text-caption text-light-on-surface-muted tabular-nums">
                  {rows.length} shown
                </p>
              </div>
            <DataTable
              columns={[
                { key: "name", label: "Product" },
                { key: "manufacturer", label: "Manufacturer" },
                { key: "pack", label: "Pack" },
                { key: "mrp", label: "MRP", align: "right" },
                { key: "availability", label: "Availability" },
                { key: "actions", label: "" },
              ]}
              rows={rows.map((p) => ({
                name: (
                  <Link href={`/dashboard/products/${p.id}`} className="text-light-primary">
                    {p.name}
                    <span className="block font-caption text-caption text-light-on-surface-muted">
                      {p.composition || ""}
                    </span>
                  </Link>
                ),
                manufacturer: p.manufacturer || "—",
                pack: p.packSize,
                mrp: p.mrp != null ? `₹${Number(p.mrp).toLocaleString("en-IN")}` : "—",
                availability: (
                  <StatusBadge
                    label={p.availability}
                    tone={p.availability === "IN_STOCK" ? "success" : "danger"}
                  />
                ),
                actions: (
                  <button
                    type="button"
                    className="font-label text-label-md text-light-primary"
                    onClick={() => setSelected(p)}
                  >
                    Inspect
                  </button>
                ),
              }))}
            />
            </section>
          ) : null}

          <SideDrawer open={!!selected} onClose={() => setSelected(null)} title={selected?.name || "Product"}>
            {selected ? (
              <div className="space-y-space-3 font-body text-body-md">
                <p>
                  <strong>Pack:</strong> {selected.packSize}
                </p>
                <p>
                  <strong>HSN:</strong> {selected.hsnCode || "—"}
                </p>
                <p>
                  <strong>Manufacturer:</strong> {selected.manufacturer || "—"}
                </p>
                <p>
                  <strong>MRP:</strong>{" "}
                  {selected.mrp != null ? `₹${Number(selected.mrp).toLocaleString("en-IN")}` : "—"}
                </p>
                <p>
                  <strong>Availability:</strong> {selected.availability}
                </p>
                <Link href={`/dashboard/products/${selected.id}`} className="text-light-primary">
                  Open full detail
                </Link>
              </div>
            ) : null}
          </SideDrawer>

          <SideDrawer open={addOpen} onClose={() => setAddOpen(false)} title="Add product SKU">
            <form onSubmit={onCreate} className="space-y-space-3">
              <label className="block space-y-space-1 font-label text-label-md">
                Brand name
                <input required value={name} onChange={(e) => setName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
              </label>
              <label className="block space-y-space-1 font-label text-label-md">
                Pack form
                <input required value={packSize} onChange={(e) => setPackSize(e.target.value)} placeholder="10S / 15S / 60ML" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
              </label>
              <label className="block space-y-space-1 font-label text-label-md">
                HSN
                <input value={hsnCode} onChange={(e) => setHsnCode(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
              </label>
              <label className="block space-y-space-1 font-label text-label-md">
                Default MRP
                <input type="number" step="0.01" value={defaultMrp} onChange={(e) => setDefaultMrp(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
              </label>
              {formMsg ? <p className="text-danger">{formMsg}</p> : null}
              {createState.error ? <ErrorPanel message={createState.error.message} /> : null}
              <button type="submit" disabled={createState.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
                {createState.loading ? "Saving…" : "Create SKU"}
              </button>
            </form>
          </SideDrawer>
        </AppShell>
      )}
    </AuthGuard>
  );
}
