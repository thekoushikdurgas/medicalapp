"use client";

import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { EmptyState } from "@/components/ui/EmptyState";

export default function Page() {
  return (
    <SuperAdminGate title="Backup management" subtitle="SA-26">
      {() => (
        <EmptyState
          title="Backup console blocked"
          description="Automated backup orchestration is not exposed in the app API yet. Use infrastructure runbooks for PostgreSQL backups."
          blocked
        />
      )}
    </SuperAdminGate>
  );
}
