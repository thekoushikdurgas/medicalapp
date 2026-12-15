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
    <main className="auth-shell">
      <section className="auth-card">
        <Link className="brand" href="/">
          Pharmacy <span>Fantasy</span>
        </Link>
        <p className="eyebrow">SECURE WORKSPACE</p>
        <h1>Sign in</h1>
        <p className="muted">Use your registered email address or phone number.</p>

        {errorMessage ? (
          <div className="alert alert-error" role="alert">
            {errorMessage}
          </div>
        ) : null}

        <form onSubmit={handleSubmit}>
          <label>
            Email or phone
            <input
              required
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              autoComplete="username"
              placeholder="name@pharmacy.in or 9876543210"
            />
          </label>
          <label>
            Password
            <input
              required
              type={showPassword ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </label>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => setShowPassword((prev) => !prev)}
          >
            {showPassword ? "Hide password" : "Show password"}
          </button>
          <button className="btn btn-primary full" type="submit" disabled={loading}>
            {loading ? "Signing in..." : "Continue"}
          </button>
        </form>

        <p className="muted small">
          New retail pharmacy? <Link href="/register">Request access</Link>
        </p>
      </section>
    </main>
  );
}
