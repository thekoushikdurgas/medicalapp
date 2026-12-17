"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { SuperAdminGate } from "@/components/screens/SuperAdminPage";
import { CREATE_USER_MUTATION } from "@/lib/graphql-queries";

const ROLES = ["ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"];

export default function Page() {
  return (
    <SuperAdminGate title="Create user" subtitle="SA-13 · Managed staff account">
      {() => <Form />}
    </SuperAdminGate>
  );
}

function Form() {
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("WAREHOUSE");
  const [password, setPassword] = useState("ChangeMe-Local-Only-12");
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [createUser, { loading }] = useMutation(CREATE_USER_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setErrorMessage(null);
    try {
      const { data } = await createUser({
        variables: { fullName, phone, email: email || null, role, password },
      });
      const result = data?.createUser;
      if (!result) {
        setErrorMessage("Unexpected response");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      setMessage(`Created ${result.fullName} (${result.role}).`);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Create failed");
    }
  }

  return (
    <form onSubmit={onSubmit} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-xl">
      <label className="block space-y-space-1"><span className="font-label text-label-md">Full name</span><input required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Phone</span><input required value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Email</span><input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Role</span><select value={role} onChange={(e) => setRole(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong">{ROLES.map((r) => <option key={r} value={r}>{r}</option>)}</select></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Temporary password</span><input required type="password" minLength={12} value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      {message ? <p className="text-success font-body text-body-md">{message}</p> : null}
      {errorMessage ? <p className="text-danger font-body text-body-md" role="alert">{errorMessage}</p> : null}
      <div className="flex gap-space-3">
        <button type="submit" disabled={loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">{loading ? "Creating…" : "Create user"}</button>
        <Link href="/dashboard/users" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border-strong no-underline font-label text-label-md">Cancel</Link>
      </div>
    </form>
  );
}
