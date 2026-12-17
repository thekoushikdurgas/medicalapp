"use client";

import Link from "next/link";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";

export default function Page() {
  return (
    <OpsAdminGate title="Add batch" subtitle="WH-11 via stock inward">
      {() => (
        <div className="space-y-space-4 max-w-xl">
          <p className="font-body text-body-md">
            Sellable batches are created only when goods are physically received and accepted.
            Use stock inward (GRN) rather than inventing orphan batches.
          </p>
          <div className="flex flex-wrap gap-space-3">
            <Link href="/dashboard/inventory/inward" className="h-10 px-space-4 inline-flex items-center rounded bg-light-primary text-light-on-primary no-underline">
              Open stock inward
            </Link>
            <Link href="/dashboard/batches" className="font-label text-label-md text-light-primary">
              Batch inventory
            </Link>
          </div>
        </div>
      )}
    </OpsAdminGate>
  );
}
