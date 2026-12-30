"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { useMutation } from "@apollo/client";
import { saveAuthSession } from "@/lib/auth";
import { LOGIN_MUTATION } from "@/lib/graphql-queries";

export default function LoginPage() {
  const router = useRouter();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberDevice, setRememberDevice] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [login, { loading }] = useMutation(LOGIN_MUTATION);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setErrorMessage(null);
    try {
      const { data } = await login({
        variables: { identifier: identifier.trim(), password },
      });
      const result = data?.login;
      if (!result) {
        setErrorMessage("Unexpected response from authentication server.");
        return;
      }
      if (result.__typename === "AuthErrorType") {
        setErrorMessage(result.message || "Invalid credentials.");
        return;
      }
      saveAuthSession(result.accessToken, result.user);
      router.replace("/dashboard");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to sign in.");
    }
  }

  return (
    <div className="min-h-screen flex flex-col justify-between p-space-4 sm:p-space-6 bg-light-surface text-light-on-surface">
      {/* Top Minimal Bar */}
      <header className="max-w-md w-full mx-auto flex items-center justify-between pt-space-2">
        <Link
          href="/"
          className="inline-flex items-center gap-space-2 font-label text-label-md text-light-on-surface-secondary hover:text-light-on-surface no-underline hover:no-underline"
        >
          <span aria-hidden="true">←</span>
          <span>Back to Portal</span>
        </Link>
        <span className="font-caption text-caption text-light-on-surface-muted">EN / বাংলা</span>
      </header>

      {/* Centered Auth Card */}
      <main className="max-w-md w-full mx-auto my-space-8">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 sm:p-space-8 shadow-sm space-y-space-6">
          <div className="space-y-space-2">
            <div className="w-10 h-10 rounded bg-light-primary text-light-on-primary flex items-center justify-center font-bold text-sm">
              PF
            </div>
            <h1 className="font-headline text-headline-lg text-light-on-surface">
              Sign in to Pharmacy Fantasy
            </h1>
            <p className="font-body text-body-md text-light-on-surface-secondary">
              Enter your registered email or mobile number to access your role workspace.
            </p>
            <div className="flex flex-wrap gap-space-2 pt-space-2" aria-label="Supported roles">
              {["Super Admin", "Operations", "Warehouse", "Delivery", "Shopkeeper"].map((role) => (
                <span
                  key={role}
                  className="inline-flex h-7 px-space-2 items-center rounded border border-light-border font-caption text-caption text-light-on-surface-secondary"
                >
                  {role}
                </span>
              ))}
            </div>
          </div>

          {errorMessage ? (
            <div
              className="p-space-3 rounded bg-danger-container text-on-danger-container font-body text-body-md"
              role="alert"
            >
              {errorMessage}
            </div>
          ) : null}

          <form onSubmit={handleSubmit} className="space-y-space-4">
            <label className="flex flex-col gap-space-1">
              <span className="font-label text-label-md">
                Email or mobile number <span className="text-danger">*</span>
              </span>
              <input
                type="text"
                name="identifier"
                autoComplete="username"
                placeholder="name@pharmacy.in or +91 98XXXXXXXX"
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                className="w-full h-11 px-space-3 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
              />
            </label>

            <div className="flex flex-col gap-space-1">
              <div className="flex items-center justify-between">
                <label htmlFor="login-password" className="font-label text-label-md">
                  Password <span className="text-danger">*</span>
                </label>
                <Link
                  href="/forgot-password"
                  className="font-caption text-caption font-medium text-light-on-primary-container hover:underline"
                >
                  Forgot password?
                </Link>
              </div>
              <div className="relative">
                <input
                  id="login-password"
                  type={showPassword ? "text" : "password"}
                  name="password"
                  autoComplete="current-password"
                  placeholder="Enter your password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full h-11 px-space-3 pr-16 rounded border border-light-border-strong bg-light-surface-card text-body-md focus:border-brand-emerald focus:outline-none"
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
            </div>

            <label className="inline-flex items-center gap-space-2 font-body text-body-md cursor-pointer">
              <input
                type="checkbox"
                checked={rememberDevice}
                onChange={(e) => setRememberDevice(e.target.checked)}
                className="rounded border-light-border-strong text-light-primary focus:ring-brand-emerald"
              />
              <span>Keep me signed in on this device</span>
            </label>

            <button
              type="submit"
              disabled={loading}
              className="w-full h-11 rounded bg-light-primary text-light-on-primary hover:bg-brand-emerald-hover font-label text-label-lg transition-colors disabled:opacity-60"
            >
              {loading ? "Signing in..." : "Sign In"}
            </button>
          </form>

          <div className="p-space-3 rounded bg-light-surface border border-light-border flex items-start gap-space-2">
            <span className="font-caption text-caption text-light-on-primary-container font-bold">
              🔒
            </span>
            <p className="font-caption text-caption text-light-on-surface-secondary">
              Role access and permissions are enforced on the server. All sessions are encrypted and
              audited.
            </p>
          </div>

          <p className="text-center font-body text-body-md text-light-on-surface-secondary">
            New chemist or delivery partner?{" "}
            <Link
              href="/register"
              className="font-medium text-light-on-primary-container hover:underline"
            >
              Register here
            </Link>
          </p>
        </div>
      </main>

      <footer className="max-w-md w-full mx-auto text-center pb-space-2 font-caption text-caption text-light-on-surface-muted">
        Pharmacy Fantasy · B2B Wholesale Platform
      </footer>
    </div>
  );
}
