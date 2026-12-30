"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { PasswordStrength } from "@/components/ui/PasswordStrength";
import { REGISTER_SHOPKEEPER_MUTATION } from "@/lib/graphql-queries";

type RegRole = "retailer" | "delivery";

export default function RegisterPage() {
  const [role, setRole] = useState<RegRole>("retailer");

  // Retailer fields
  const [shopName, setShopName] = useState("");
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [gstin, setGstin] = useState("");
  const [shopAddress, setShopAddress] = useState("");
  const [drugLicenseNo, setDrugLicenseNo] = useState("");
  const [area, setArea] = useState("");

  // Delivery fields (demo UI)
  const [deliveryName, setDeliveryName] = useState("");
  const [deliveryPhone, setDeliveryPhone] = useState("");
  const [vehicleType, setVehicleType] = useState("");
  const [vehiclePlate, setVehiclePlate] = useState("");
  const [deliveryBeat, setDeliveryBeat] = useState("");

  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const [registerShopkeeper, { loading }] = useMutation(REGISTER_SHOPKEEPER_MUTATION);

  async function handleRetailerSubmit(event: FormEvent<HTMLFormElement>) {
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

  function handleDeliverySubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSuccessMessage(null);
    setErrorMessage(
      "Delivery partner self-registration is not enabled yet. Ask an Operations Admin to create your staff account from Users.",
    );
  }

  return (
    <div className="min-h-screen flex flex-col justify-between p-space-4 sm:p-space-6 bg-light-surface text-light-on-surface">
      <header className="max-w-2xl w-full mx-auto flex items-center justify-between pt-space-2">
        <Link
          href="/login"
          className="inline-flex items-center gap-space-2 font-label text-label-md text-light-on-surface-secondary hover:text-light-on-surface no-underline hover:no-underline"
        >
          <span aria-hidden="true">←</span>
          <span>Back to Sign In</span>
        </Link>
        <span className="font-caption text-caption text-light-on-surface-muted">
          Self-Service Onboarding
        </span>
      </header>

      <main className="max-w-2xl w-full mx-auto my-space-6">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 shadow-sm space-y-space-6">
          <div className="space-y-space-2">
            <h1 className="font-headline text-headline-lg text-light-on-surface">
              Register for Pharmacy Fantasy
            </h1>
            <p className="font-body text-body-md text-light-on-surface-secondary">
              Select your account type. Administrative and warehouse staff accounts are provisioned
              internally.
            </p>
          </div>

          {/* Eligible Self-Service Role Selector */}
          <div role="tablist" aria-label="Registration role" className="grid grid-cols-1 sm:grid-cols-2 gap-space-3">
            <button
              type="button"
              role="tab"
              aria-selected={role === "retailer"}
              onClick={() => {
                setRole("retailer");
                setErrorMessage(null);
                setSuccessMessage(null);
              }}
              className={`p-space-4 rounded-lg text-left space-y-space-1 transition-colors ${role === "retailer"
                  ? "border-2 border-brand-emerald bg-light-primary-container"
                  : "border border-light-border-strong bg-light-surface-card hover:bg-light-surface"
                }`}
            >
              <div className="flex items-center justify-between">
                <span
                  className={`font-title text-title-md ${role === "retailer" ? "text-light-on-primary-container" : "text-light-on-surface"
                    }`}
                >
                  Retail Shopkeeper
                </span>
              </div>
              <p
                className={`font-caption text-caption ${role === "retailer"
                    ? "text-light-on-primary-container"
                    : "text-light-on-surface-muted"
                  }`}
              >
                Licensed chemist purchasing wholesale stock
              </p>
            </button>

            <button
              type="button"
              role="tab"
              aria-selected={role === "delivery"}
              onClick={() => {
                setRole("delivery");
                setErrorMessage(null);
                setSuccessMessage(null);
              }}
              className={`p-space-4 rounded-lg text-left space-y-space-1 transition-colors ${role === "delivery"
                  ? "border-2 border-brand-emerald bg-light-primary-container"
                  : "border border-light-border-strong bg-light-surface-card hover:bg-light-surface"
                }`}
            >
              <div className="flex items-center justify-between">
                <span
                  className={`font-title text-title-md ${role === "delivery" ? "text-light-on-primary-container" : "text-light-on-surface"
                    }`}
                >
                  Delivery Boy
                </span>
              </div>
              <p
                className={`font-caption text-caption ${role === "delivery"
                    ? "text-light-on-primary-container"
                    : "text-light-on-surface-muted"
                  }`}
              >
                Distribution courier for assigned beats
              </p>
            </button>
          </div>

          {errorMessage ? (
            <div
              className="p-space-3 rounded bg-danger-container text-on-danger-container font-body text-body-md"
              role="alert"
            >
              {errorMessage}
            </div>
          ) : null}

          {successMessage ? (
            <div
              className="p-space-3 rounded bg-success-container text-on-success-container font-body text-body-md"
              role="status"
            >
              <strong>Registration received:</strong> {successMessage}
            </div>
          ) : role === "retailer" ? (
            <form onSubmit={handleRetailerSubmit} className="space-y-space-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-space-4">
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Shop / Pharmacy Name <span className="text-danger">*</span>
                  </span>
                  <input
                    type="text"
                    placeholder="e.g. Ma Tara Pharmacy"
                    required
                    value={shopName}
                    onChange={(e) => setShopName(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Owner / Contact Name <span className="text-danger">*</span>
                  </span>
                  <input
                    type="text"
                    placeholder="Full name"
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Mobile Number <span className="text-danger">*</span>
                  </span>
                  <input
                    type="tel"
                    inputMode="numeric"
                    placeholder="+91 98XXXXXXXX"
                    required
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">Email (optional)</span>
                  <input
                    type="email"
                    placeholder="name@pharmacy.in"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
              </div>

              <label className="flex flex-col gap-space-1">
                <span className="font-label text-label-md">
                  Password (min 12 chars) <span className="text-danger">*</span>
                </span>
                <div className="relative">
                  <input
                    type={showPassword ? "text" : "password"}
                    required
                    minLength={12}
                    placeholder="Minimum 12 characters"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    autoComplete="new-password"
                    className="w-full h-10 px-space-3 pr-16 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((prev) => !prev)}
                    aria-label={showPassword ? "Hide password" : "Show password"}
                    className="absolute inset-y-0 right-0 px-space-3 flex items-center font-label text-caption text-light-on-primary-container hover:text-brand-emerald-hover"
                  >
                    {showPassword ? "Hide" : "Show"}
                  </button>
                </div>
                <PasswordStrength password={password} />
              </label>

              <label className="flex flex-col gap-space-1">
                <span className="font-label text-label-md">
                  Shop Address &amp; Delivery Area <span className="text-danger">*</span>
                </span>
                <textarea
                  rows={2}
                  placeholder="Street address, landmark, PIN code, West Bengal"
                  required
                  value={shopAddress}
                  onChange={(e) => setShopAddress(e.target.value)}
                  className="p-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                />
              </label>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-space-4">
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">GSTIN (optional)</span>
                  <input
                    type="text"
                    placeholder="19XXXXXXXXXXXXX"
                    value={gstin}
                    onChange={(e) => setGstin(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card font-mono text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">Drug Licence No</span>
                  <input
                    type="text"
                    placeholder="WB/KOL/20/XXXXX"
                    value={drugLicenseNo}
                    onChange={(e) => setDrugLicenseNo(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card font-mono text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">Area / Beat</span>
                  <input
                    type="text"
                    placeholder="e.g. City Centre"
                    value={area}
                    onChange={(e) => setArea(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full h-11 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-lg transition-colors disabled:opacity-60"
              >
                {loading ? "Submitting..." : "Submit Chemist Registration"}
              </button>
            </form>
          ) : (
            <form onSubmit={handleDeliverySubmit} className="space-y-space-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-space-4">
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Full Name <span className="text-danger">*</span>
                  </span>
                  <input
                    type="text"
                    placeholder="Full name"
                    required
                    value={deliveryName}
                    onChange={(e) => setDeliveryName(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Mobile Number <span className="text-danger">*</span>
                  </span>
                  <input
                    type="tel"
                    inputMode="numeric"
                    placeholder="+91 98XXXXXXXX"
                    required
                    value={deliveryPhone}
                    onChange={(e) => setDeliveryPhone(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Vehicle Type <span className="text-danger">*</span>
                  </span>
                  <select
                    required
                    value={vehicleType}
                    onChange={(e) => setVehicleType(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                  >
                    <option value="">Select vehicle type</option>
                    <option value="Two-Wheeler">Two-Wheeler</option>
                    <option value="Three-Wheeler Cargo">Three-Wheeler Cargo</option>
                    <option value="Light Commercial Van">Light Commercial Van</option>
                  </select>
                </label>
                <label className="flex flex-col gap-space-1">
                  <span className="font-label text-label-md">
                    Vehicle Plate Number <span className="text-danger">*</span>
                  </span>
                  <input
                    type="text"
                    placeholder="WB 02 AB 1234"
                    required
                    value={vehiclePlate}
                    onChange={(e) => setVehiclePlate(e.target.value)}
                    className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card font-mono text-body-md focus:border-brand-emerald focus:outline-none"
                  />
                </label>
              </div>
              <label className="flex flex-col gap-space-1">
                <span className="font-label text-label-md">
                  Assigned / Preferred Delivery Beat <span className="text-danger">*</span>
                </span>
                <input
                  type="text"
                  placeholder="e.g. Salt Lake, Howrah Maidan, Barasat"
                  required
                  value={deliveryBeat}
                  onChange={(e) => setDeliveryBeat(e.target.value)}
                  className="h-10 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
                />
              </label>
              <button
                type="submit"
                className="w-full h-11 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-lg transition-colors"
              >
                Submit Delivery Registration
              </button>
            </form>
          )}

          {/* Review / Activation Status Notice */}
          <div role="status" className="p-space-3 rounded bg-info-container text-on-info-container flex items-start gap-space-2">
            <span className="font-caption text-caption font-bold">ℹ</span>
            <p className="font-caption text-caption">
              Submitted registrations enter <strong>Pending Review</strong>. Account activation and
              KYC verification are completed by an authorized administrator before operational
              access is enabled.
            </p>
          </div>
        </div>
      </main>

      <footer className="max-w-2xl w-full mx-auto text-center pb-space-2 font-caption text-caption text-light-on-surface-muted">
        Pharmacy Fantasy · B2B Wholesale Platform
      </footer>
    </div>
  );
}
