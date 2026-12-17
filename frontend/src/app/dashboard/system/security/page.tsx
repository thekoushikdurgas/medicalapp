"use client";

import { useQuery } from "@apollo/client";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SYSTEM_CONFIGS_QUERY, USERS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminGate title="Security management" subtitle="SA-27 · sessions & policy snapshot">
      {() => <Body />}
    </SuperAdminGate>
  );
}

function Body() {
  const users = useQuery(USERS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const configs = useQuery(SYSTEM_CONFIGS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const loading = users.loading || configs.loading;
  const error = users.error || configs.error;
  const sessionCfg = (configs.data?.systemConfigs || []).find((c: any) => c.configKey === "session.max_hours");
  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => { users.refetch(); configs.refetch(); }} /> : null}
      {!loading && !error ? (
        <>
          <p className="font-body text-body-md text-light-on-surface-secondary">
            Password minimum length 12 (scrypt). Failed logins lock after threshold. Session budget: {sessionCfg ? JSON.stringify(sessionCfg.configValue) : "default token TTL"}.
          </p>
          <DataTable
            columns={[
              { key: "name", label: "User" },
              { key: "role", label: "Role" },
              { key: "active", label: "Active" },
              { key: "email", label: "Email" },
            ]}
            rows={(users.data?.users || []).map((u: any) => ({
              name: u.fullName,
              role: u.role,
              active: u.isActive ? "yes" : "no",
              email: u.email || "—",
            }))}
          />
        </>
      ) : null}
    </div>
  );
}
