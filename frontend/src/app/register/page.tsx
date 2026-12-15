"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { REGISTER_SHOPKEEPER_MUTATION } from "@/lib/graphql-queries";

export default function RegisterPage() {
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [shopName, setShopName] = useState("");
  const [shopAddress, setShopAddress] = useState("");
  const [gstin, setGstin] = useState("");
  const [drugLicenseNo, setDrugLicenseNo] = useState("");
  const [area, setArea] = useState("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const [registerShopkeeper, { loading }] = useMutation(REGISTER_SHOPKEEPER_MUTATION);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setErrorMessage(null);
    setSuccessMessage(null);

    if (password.length < 12) {
      setErrorMessage("Password must be at least 12 characters.");
      return;
    }

    try {
      const { data } = await registerShopkeeper({
        variables: {
          fullName: fullName.trim(),
          phone: phone.trim(),
          password,
          shopName: shopName.trim(),
          shopAddress: shopAddress.trim(),
          email: email.trim() || null,
          gstin: gstin.trim() || null,
          drugLicenseNo: drugLicenseNo.trim() || null,
          area: area.trim() || null,
        },
      });
      const result = data?.registerShopkeeper;
      if (!result) {
        setErrorMessage("Unexpected response from registration server.");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message || "Registration failed.");
        return;
      }
      setSuccessMessage(result.message);
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to submit registration.");
    }
  }

  return (
    <main className="auth-shell">
      <section className="auth-card">
        <Link className="brand" href="/">
          Pharmacy <span>Fantasy</span>
        </Link>
        <p className="eyebrow">RETAIL PHARMACY ONBOARDING</p>
        <h1>Request an account</h1>
        <p className="muted">
          Accounts remain pending until operations verifies your pharmacy licence and GSTIN.
        </p>

        {errorMessage ? (
          <div className="alert alert-error" role="alert">
            {errorMessage}
          </div>
        ) : null}

        {successMessage ? (
          <div className="alert alert-success" role="status">
            <strong>Registration received:</strong> {successMessage}
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <label>
              Owner full name
              <input required value={fullName} onChange={(e) => setFullName(e.target.value)} />
            </label>
            <label>
              Phone number
              <input required value={phone} onChange={(e) => setPhone(e.target.value)} />
            </label>
            <label>
              Email (optional)
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </label>
            <label>
              Password (min 12 chars)
              <input
                required
                minLength={12}
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="new-password"
              />
            </label>
            <label>
              Shop name
              <input required value={shopName} onChange={(e) => setShopName(e.target.value)} />
            </label>
            <label>
              Shop address
              <input required value={shopAddress} onChange={(e) => setShopAddress(e.target.value)} />
            </label>
            <label>
              GSTIN (optional)
              <input value={gstin} onChange={(e) => setGstin(e.target.value)} />
            </label>
            <label>
              Drug Licence No (Form 20B/21B, optional)
              <input value={drugLicenseNo} onChange={(e) => setDrugLicenseNo(e.target.value)} />
            </label>
            <label>
              Area / Beat (optional)
              <input value={area} onChange={(e) => setArea(e.target.value)} />
            </label>
            <button className="btn btn-primary full" type="submit" disabled={loading}>
              {loading ? "Submitting..." : "Submit registration"}
            </button>
          </form>
        )}

        <p className="muted small">
          Already registered? <Link href="/login">Back to sign in</Link>
        </p>
      </section>
    </main>
  );
}
