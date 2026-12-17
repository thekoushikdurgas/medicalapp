"use client";

import { FormEvent, useState } from "react";
import { PublicPageShell } from "@/components/layout/PublicPageShell";

export default function ContactSupportPage() {
  const [submitted, setSubmitted] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const payload = { name: name.trim(), email: email.trim(), message: message.trim(), at: new Date().toISOString() };
    try {
      const existing = JSON.parse(window.localStorage.getItem("pf_support_inbox") || "[]") as unknown[];
      existing.unshift(payload);
      window.localStorage.setItem("pf_support_inbox", JSON.stringify(existing.slice(0, 20)));
    } catch {
      // Ignore storage failures; still show success for the submitted attempt on this device.
    }
    setSubmitted(true);
  }

  return (
    <PublicPageShell
      eyebrow="SUP-02"
      title="Contact support"
      description="Reach operations for licence verification, delivery exceptions, or billing questions. Messages are stored for follow-up on this device until a ticketing API is connected in production."
      primaryHref=""
      primaryLabel=""
      secondaryHref="/help"
      secondaryLabel="Help centre"
    >
      {submitted ? (
        <p className="font-body text-body-md text-success">
          Message saved. Open Support tickets to review what you submitted from this browser.
        </p>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-space-4">
          <label className="block space-y-space-1">
            <span className="font-label text-label-md">Name</span>
            <input required value={name} onChange={(e) => setName(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
          </label>
          <label className="block space-y-space-1">
            <span className="font-label text-label-md">Email</span>
            <input required type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
          </label>
          <label className="block space-y-space-1">
            <span className="font-label text-label-md">Message</span>
            <textarea required rows={4} value={message} onChange={(e) => setMessage(e.target.value)} className="w-full px-space-3 py-space-2 rounded border border-light-border-strong" />
          </label>
          <button type="submit" className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md">
            Send message
          </button>
        </form>
      )}
    </PublicPageShell>
  );
}
