"use client";

import { FormEvent, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { DataTable } from "@/components/ui/DataTable";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { UPDATE_USER_ROLE_MUTATION, USERS_QUERY } from "@/lib/graphql-queries";

const ROLES = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"];

export default function Page() {
  return (
    <SuperAdminGate title="Role management" subtitle="SA-14 · updateUserRole">
      {() => <Body />}
    </SuperAdminGate>
  );
}

function Body() {
  const { data, loading, error, refetch } = useQuery(USERS_QUERY, { variables: { limit: 50 }, fetchPolicy: "network-only" });
  const [userId, setUserId] = useState("");
  const [role, setRole] = useState("WAREHOUSE");
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [updateRole, { loading: saving }] = useMutation(UPDATE_USER_ROLE_MUTATION);
  const users = data?.users || [];

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setErrorMessage(null);
    try {
      const { data: res } = await updateRole({ variables: { userId, role } });
      const result = res?.updateUserRole;
      if (result?.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      setMessage(`Updated ${result.fullName} to ${result.role}`);
      refetch();
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Update failed");
    }
  }

  return (
    <div className="space-y-space-6">
      {loading ? <LoadingSkeleton rows={4} /> : null}
      {error ? <ErrorPanel message={error.message} onRetry={() => refetch()} /> : null}
      {!loading && !error ? (
        <DataTable
          columns={[
            { key: "name", label: "Name" },
            { key: "role", label: "Role" },
            { key: "id", label: "ID" },
          ]}
          rows={users.map((u: any) => ({ name: u.fullName, role: u.role, id: u.id }))}
        />
      ) : null}
      <form onSubmit={onSubmit} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
        <label className="block space-y-space-1"><span className="font-label text-label-md">User</span>
          <select required value={userId} onChange={(e) => setUserId(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong">
            <option value="">Select…</option>
            {users.map((u: any) => <option key={u.id} value={u.id}>{u.fullName} ({u.role})</option>)}
          </select>
        </label>
        <label className="block space-y-space-1"><span className="font-label text-label-md">New role</span>
          <select value={role} onChange={(e) => setRole(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong">
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </label>
        {message ? <p className="text-success">{message}</p> : null}
        {errorMessage ? <p className="text-danger" role="alert">{errorMessage}</p> : null}
        <button type="submit" disabled={saving} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">{saving ? "Saving…" : "Update role"}</button>
      </form>
    </div>
  );
}
