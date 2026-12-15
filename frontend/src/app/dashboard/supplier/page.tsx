"use client";

import { useState } from "react";
import { useQuery } from "@apollo/client";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { PURCHASE_ORDERS_QUERY, SUPPLIER_OFFERS_QUERY } from "@/lib/graphql-queries";

interface SupplierOfferRow {
  id: string;
  supplierId: string;
  productId: string;
  quotedPrice: string;
  packSize: string;
  minQuantity: number;
  availableQuantityClaim: number | null;
  status: string;
}

interface PurchaseOrderRow {
  id: string;
  poNumber: string;
  supplierId: string;
  status: string;
  expectedDeliveryDate: string | null;
}

export default function SupplierPortalPage() {
  const [supplierId, setSupplierId] = useState("");
  const trimmedId = supplierId.trim();

  const offersQuery = useQuery<{ supplierOffers: SupplierOfferRow[] }>(
    SUPPLIER_OFFERS_QUERY,
    {
      variables: { supplierId: trimmedId },
      skip: !trimmedId,
      fetchPolicy: "network-only",
    }
  );

  const poQuery = useQuery<{ purchaseOrders: PurchaseOrderRow[] }>(
    PURCHASE_ORDERS_QUERY,
    {
      variables: { supplierId: trimmedId || null },
      fetchPolicy: "network-only",
    }
  );

  const offers = offersQuery.data?.supplierOffers ?? [];
  const purchaseOrders = poQuery.data?.purchaseOrders ?? [];

  return (
    <AuthGuard allowedRoles={["SUPPLIER", "ADMIN", "SUPER_ADMIN"]}>
      {(user) => (
        <AppShell
          user={user}
          title="Supplier Portal"
          subtitle="Commercial offers (separate from warehouse stock) and purchase orders."
        >
          <section className="panel" style={{ marginBottom: "1rem" }}>
            <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", alignItems: "flex-end" }}>
              <label className="field" style={{ flex: "1 1 280px" }}>
                <span>Supplier ID (required to load supplier offers)</span>
                <input
                  type="text"
                  value={supplierId}
                  onChange={(e) => setSupplierId(e.target.value)}
                  placeholder="Enter Supplier UUID"
                />
              </label>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  if (trimmedId) offersQuery.refetch();
                  poQuery.refetch();
                }}
              >
                Refresh
              </button>
            </div>
          </section>

          <section className="panel" style={{ marginBottom: "1rem" }}>
            <h2 style={{ marginTop: 0 }}>Supplier Offers</h2>
            {!trimmedId ? (
              <p className="muted">Enter a Supplier ID above to query tenant-scoped offers.</p>
            ) : offersQuery.loading ? (
              <p className="muted" aria-busy="true">Loading supplier offers...</p>
            ) : offersQuery.error ? (
              <div>
                <p className="alert alert-error">{offersQuery.error.message}</p>
                <button type="button" className="btn btn-primary" onClick={() => offersQuery.refetch()}>
                  Retry
                </button>
              </div>
            ) : offers.length === 0 ? (
              <p className="muted">No offers found for this supplier.</p>
            ) : (
              <div className="table-scroll-container">
                <table className="table-header-sticky">
                  <thead>
                    <tr>
                      <th scope="col">Product ID</th>
                      <th scope="col">Quoted Price</th>
                      <th scope="col">Pack</th>
                      <th scope="col">MOQ</th>
                      <th scope="col">Claimed Qty</th>
                      <th scope="col">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {offers.map((o) => (
                      <tr key={o.id}>
                        <td className="tabular-nums">{o.productId}</td>
                        <td className="tabular-nums">₹{o.quotedPrice}</td>
                        <td>{o.packSize}</td>
                        <td className="tabular-nums">{o.minQuantity}</td>
                        <td className="tabular-nums">{o.availableQuantityClaim ?? "—"}</td>
                        <td><span className="badge badge-info">{o.status}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section className="panel">
            <h2 style={{ marginTop: 0 }}>Purchase Orders</h2>
            {poQuery.loading ? (
              <p className="muted" aria-busy="true">Loading purchase orders...</p>
            ) : poQuery.error ? (
              <div>
                <p className="alert alert-error">{poQuery.error.message}</p>
                <button type="button" className="btn btn-primary" onClick={() => poQuery.refetch()}>
                  Retry
                </button>
              </div>
            ) : purchaseOrders.length === 0 ? (
              <p className="muted">No purchase orders found.</p>
            ) : (
              <div className="table-scroll-container">
                <table className="table-header-sticky">
                  <thead>
                    <tr>
                      <th scope="col">PO #</th>
                      <th scope="col">Supplier ID</th>
                      <th scope="col">Status</th>
                      <th scope="col">Expected Delivery</th>
                    </tr>
                  </thead>
                  <tbody>
                    {purchaseOrders.map((po) => (
                      <tr key={po.id}>
                        <td><strong>{po.poNumber}</strong></td>
                        <td className="tabular-nums">{po.supplierId}</td>
                        <td><span className="badge badge-info">{po.status}</span></td>
                        <td className="tabular-nums">{po.expectedDeliveryDate ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </AppShell>
      )}
    </AuthGuard>
  );
}
