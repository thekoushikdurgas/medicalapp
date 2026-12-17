"use client";

import Link from "next/link";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import {
  MY_SHOPKEEPER_PROFILE_QUERY,
  ORDERS_QUERY,
  PRODUCTS_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Chemist home" subtitle="RS-01">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const profile = useQuery(MY_SHOPKEEPER_PROFILE_QUERY, { fetchPolicy: "network-only" });
  const orders = useQuery(ORDERS_QUERY, { fetchPolicy: "network-only" });
  const products = useQuery(PRODUCTS_QUERY, { variables: { page: 1, perPage: 5 }, fetchPolicy: "cache-and-network" });
  const p = profile.data?.myShopkeeperProfile;
  const recent = (orders.data?.orders || []).slice(0, 5);
  if (profile.loading) return <LoadingSkeleton rows={4} />;
  if (profile.error) return <ErrorPanel message={profile.error.message} onRetry={() => profile.refetch()} />;
  return (
    <div className="space-y-space-6">
      <section className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-2" aria-label="Account headroom">
        <h2 className="font-headline text-headline-sm">{p?.shopName || "Your shop"}</h2>
        <p className="font-body text-body-md text-light-on-surface-muted">{p?.area || "—"} · <StatusBadge status={p?.verificationStatus || "—"} /></p>
        <div className="grid grid-cols-2 gap-space-3 pt-space-2">
          <div><p className="font-caption text-caption">Credit limit</p><p className="font-headline text-headline-sm">₹{Number(p?.creditLimit || 0).toLocaleString("en-IN")}</p></div>
          <div><p className="font-caption text-caption">Outstanding</p><p className="font-headline text-headline-sm">₹{Number(p?.outstandingBalance || 0).toLocaleString("en-IN")}</p></div>
        </div>
      </section>
      <section aria-label="Chemist shortcuts" className="space-y-space-3">
        <h2 className="font-headline text-headline-sm">Quick links</h2>
        <div className="flex flex-wrap gap-space-3">
          <Link href="/dashboard/catalogue" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline hover:no-underline">Catalogue</Link>
          <Link href="/dashboard/cart" className="font-label text-label-md text-light-primary">Cart</Link>
          <Link href="/dashboard/my-orders" className="font-label text-label-md text-light-primary">My orders</Link>
          <Link href="/dashboard/my-invoices" className="font-label text-label-md text-light-primary">Invoices</Link>
          <Link href="/dashboard/my-account/outstanding" className="font-label text-label-md text-light-primary">Account</Link>
          <Link href="/dashboard/support" className="font-label text-label-md text-light-primary">Support</Link>
        </div>
      </section>
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Recent orders</h2>
        {!recent.length ? <p className="font-body text-body-md text-light-on-surface-muted">No orders yet.</p> : (
          <ul className="space-y-space-2">
            {recent.map((o: any) => (
              <li key={o.id}><Link href={`/dashboard/my-orders/${o.id}`} className="text-light-primary">{o.orderNumber}</Link> · {o.status} · ₹{Number(o.netAmount).toLocaleString("en-IN")}</li>
            ))}
          </ul>
        )}
      </section>
      <section>
        <h2 className="font-headline text-headline-sm mb-space-3">Featured SKUs</h2>
        <ul className="space-y-space-2">
          {(products.data?.products || []).map((pr: any) => (
            <li key={pr.id}><Link href={`/dashboard/catalogue/${pr.id}`} className="text-light-primary">{pr.name}</Link> · {pr.availability}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
