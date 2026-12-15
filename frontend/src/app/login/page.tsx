"use client";
import Link from "next/link";
import { useState } from "react";

export default function LoginPage() {
  const [identifier,setIdentifier]=useState(""); const [password,setPassword]=useState("");
  return <main className="auth-shell"><section className="auth-card"><Link className="brand" href="/">Pharmacy <span>Fantasy</span></Link><p className="eyebrow">SECURE WORKSPACE</p><h1>Sign in</h1><p className="muted">Use your registered email address or phone number.</p><form onSubmit={e=>{e.preventDefault(); alert("Authentication UI scaffold only. Connect the login mutation in the identity implementation phase.");}}><label>Email or phone<input required value={identifier} onChange={e=>setIdentifier(e.target.value)} autoComplete="username"/></label><label>Password<input required type="password" value={password} onChange={e=>setPassword(e.target.value)} autoComplete="current-password"/></label><button className="button button-primary full" type="submit">Continue</button></form><p className="muted small">New retail pharmacy? <Link href="/register">Request access</Link></p></section></main>;
}
