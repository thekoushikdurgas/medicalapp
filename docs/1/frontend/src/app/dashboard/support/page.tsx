"use client";

import Link from "next/link";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { EmptyState } from "@/components/ui/EmptyState";

export default function Page() {
  return (
    <ChemistGate title="Support / complaint" subtitle="RS-31">
      {() => (
        <div className="space-y-space-4 max-w-xl">
          <EmptyState
            title="Support inbox not connected"
            description="Ticketing is not live yet. Contact your area operations admin for order or credit issues. No demo complaint form is shown."
          />
          <Link href="/dashboard/chemist" className="font-label text-label-md text-light-primary">Back to home</Link>
          <Link href="/contact" className="block font-label text-label-md text-light-primary">Public contact</Link>
        </div>
      )}
    </ChemistGate>
  );
}
