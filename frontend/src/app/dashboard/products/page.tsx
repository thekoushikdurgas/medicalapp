"use client";

import { useState } from "react";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { PRODUCTS_QUERY } from "@/lib/graphql-queries";

interface ProductRow {
  id: string;
  name: string;
  composition: string | null;
  manufacturer: string | null;
  packSize: string;
  hsnCode: string | null;
  category: string | null;
  mrp: string | null;
  availability: string;
}

export default function ProductsPage() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(1);

  const { data, loading, error, refetch } = useQuery<{ products: ProductRow[] }>(
    PRODUCTS_QUERY,
    {
      variables: {
        search: search.trim() || null,
        category: category.trim() || null,
        page,
        perPage: 20,
      },
      fetchPolicy: "network-only",
    }
  );

  const products = data?.products ?? [];

  return (
    <AuthGuard allowedRoles={["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Product Catalogue"
          subtitle="Approved SKU master with customer-safe availability indicators."
        >
          <section className="panel" style={{ marginBottom: "1rem" }}>
            <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "flex-end" }}>
              <label className="field" style={{ flex: "1 1 240px" }}>
                <span>Search SKU / Composition / Manufacturer</span>
                <input
                  type="search"
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value);
                    setPage(1);
                  }}
                  placeholder="e.g. Azithromycin, Paracetamol..."
                />
              </label>
              <label className="field" style={{ flex: "0 1 200px" }}>
                <span>Category</span>
                <input
                  type="text"
                  value={category}
                  onChange={(e) => {
                    setCategory(e.target.value);
                    setPage(1);
                  }}
                  placeholder="Optional category"
                />
              </label>
              <button type="button" className="btn btn-secondary" onClick={() => refetch()}>
                Refresh
              </button>
            </div>
          </section>

          {loading ? (
            <section className="panel" aria-busy="true">
              <p className="muted">Loading product catalogue...</p>
            </section>
          ) : error ? (
            <section className="panel">
              <p className="alert alert-error">{error.message}</p>
              <button type="button" className="btn btn-primary" onClick={() => refetch()}>
                Retry
              </button>
            </section>
          ) : products.length === 0 ? (
            <section className="panel">
              <p className="muted">No matching products found.</p>
            </section>
          ) : (
            <section className="panel">
              <div className="table-scroll-container">
                <table className="table-header-sticky">
                  <thead>
                    <tr>
                      <th scope="col">Product</th>
                      <th scope="col">Composition</th>
                      <th scope="col">Manufacturer</th>
                      <th scope="col">Pack</th>
                      <th scope="col">HSN</th>
                      <th scope="col">MRP</th>
                      <th scope="col">Availability</th>
                    </tr>
                  </thead>
                  <tbody>
                    {products.map((p) => (
                      <tr key={p.id}>
                        <td><strong>{p.name}</strong></td>
                        <td>{p.composition ?? "—"}</td>
                        <td>{p.manufacturer ?? "—"}</td>
                        <td>{p.packSize}</td>
                        <td className="tabular-nums">{p.hsnCode ?? "—"}</td>
                        <td className="tabular-nums">{p.mrp ? `₹${p.mrp}` : "—"}</td>
                        <td>
                          <span
                            className={`badge ${
                              p.availability === "IN_STOCK" ? "badge-success" : "badge-warning"
                            }`}
                          >
                            {p.availability}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div style={{ display: "flex", gap: "0.75rem", marginTop: "1rem", alignItems: "center" }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={page <= 1}
                  onClick={() => setPage((prev) => Math.max(1, prev - 1))}
                >
                  Previous
                </button>
                <span className="muted tabular-nums">Page {page}</span>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={products.length < 20}
                  onClick={() => setPage((prev) => prev + 1)}
                >
                  Next
                </button>
              </div>
            </section>
          )}
        </AppShell>
      )}
    </AuthGuard>
  );
}
