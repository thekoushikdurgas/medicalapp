"use client";

import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { EmptyState } from "@/components/ui/EmptyState";

export default function Page() {
  return (
    <SuperAdminGate title="Integrations" subtitle="SA-24">
      {() => (
        <EmptyState
          title="Integrations not enabled"
          description="Payment gateway, e-invoice, and SMS providers are not connected in V1. No demo connectors are shown."
          blocked
        />
      )}
    </SuperAdminGate>
  );
}
