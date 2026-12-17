"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { REGISTER_SHOPKEEPER_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Add retailer" subtitle="OA-06 · registerShopkeeper (pending verification)">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [shopName, setShopName] = useState("");
  const [shopAddress, setShopAddress] = useState("");
  const [area, setArea] = useState("");
  const [gstin, setGstin] = useState("");
  const [drugLicenseNo, setDrugLicenseNo] = useState("");
  const [password, setPassword] = useState("ChangeMe-Local-Only-12");
  const [message, setMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [registerShopkeeper, { loading }] = useMutation(REGISTER_SHOPKEEPER_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setErrorMessage(null);
    try {
      const { data } = await registerShopkeeper({
        variables: {
          fullName,
          phone,
          email: email || null,
          shopName,
          shopAddress,
          area: area || null,
          gstin: gstin || null,
          drugLicenseNo: drugLicenseNo || null,
          password,
        },
      });
      const result = data?.registerShopkeeper;
      if (!result) {
        setErrorMessage("Unexpected response");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message);
        return;
      }
      setMessage(result.message || "Retailer registered and awaiting verification.");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Registration failed");
    }
  }

  return (
    <form onSubmit={onSubmit} className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-4 max-w-2xl">
      <label className="block space-y-space-1"><span className="font-label text-label-md">Owner name</span><input required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Phone</span><input required value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Email</span><input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Shop name</span><input required value={shopName} onChange={(e) => setShopName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Shop address</span><input required value={shopAddress} onChange={(e) => setShopAddress(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Area / beat</span><input value={area} onChange={(e) => setArea(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">GSTIN</span><input value={gstin} onChange={(e) => setGstin(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Drug licence</span><input value={drugLicenseNo} onChange={(e) => setDrugLicenseNo(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      <label className="block space-y-space-1"><span className="font-label text-label-md">Temporary password</span><input required type="password" minLength={12} value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" /></label>
      {message ? <p className="text-success font-body text-body-md">{message}</p> : null}
      {errorMessage ? <p className="text-danger font-body text-body-md" role="alert">{errorMessage}</p> : null}
      <div className="flex flex-wrap gap-space-3">
        <button type="submit" disabled={loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60">{loading ? "Saving…" : "Register retailer"}</button>
        <Link href="/dashboard/retailer-verification" className="h-10 px-space-4 inline-flex items-center rounded border border-light-border-strong no-underline font-label text-label-md">Verification queue</Link>
      </div>
    </form>
  );
}
