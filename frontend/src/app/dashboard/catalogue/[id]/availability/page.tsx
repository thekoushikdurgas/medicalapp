"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { PRODUCT_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Availability" subtitle="RS-08">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const { data, loading, error, refetch } = useQuery(PRODUCT_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const p = data?.product;
  if (loading) return <LoadingSkeleton rows={3} />;
  if (error) return <ErrorPanel message={error.message} onRetry={() => refetch()} />;
  if (!p) return <p>Not found</p>;
  return (
    <div className="space-y-space-4 max-w-xl">
      <p className="font-body text-body-md">{p.name}</p>
      <p className="font-body text-body-md">Retail availability is a coarse flag only. Exact batch quantities are staff-only.</p>
      <StatusBadge label={p.availability} tone={p.availability === "IN_STOCK" ? "success" : "danger"} />
      <Link href={`/dashboard/catalogue/${id}`} className="font-label text-label-md text-light-primary">Back</Link>
    </div>
  );
}
