"use client";

import { useEffect, useState } from "react";
import { PublicPageShell } from "@/components/layout/PublicPageShell";
import { EmptyState } from "@/components/ui/EmptyState";

type Ticket = { name: string; email: string; message: string; at: string };

export default function SupportTicketsPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem("pf_support_inbox");
      setTickets(raw ? (JSON.parse(raw) as Ticket[]) : []);
    } catch {
      setTickets([]);
    }
  }, []);

  return (
    <PublicPageShell
      eyebrow="SUP-03"
      title="Support tickets"
      description="Messages submitted from Contact Support on this browser. Production ticketing will move these into the server outbox."
      primaryHref="/contact"
      primaryLabel="New message"
      secondaryHref="/help"
      secondaryLabel="Help centre"
    >
      {tickets.length === 0 ? (
        <EmptyState
          title="No tickets yet"
          description="Submit a contact message to see it listed here."
          actionLabel="Contact support"
          actionHref="/contact"
        />
      ) : (
        <ul className="space-y-space-3">
          {tickets.map((ticket) => (
            <li key={`${ticket.at}-${ticket.email}`} className="border border-light-border rounded p-space-3 space-y-space-1">
              <p className="font-label text-label-md">{ticket.name}</p>
              <p className="font-caption text-caption text-light-on-surface-muted">{ticket.email} · {new Date(ticket.at).toLocaleString()}</p>
              <p className="font-body text-body-md text-light-on-surface-secondary">{ticket.message}</p>
            </li>
          ))}
        </ul>
      )}
    </PublicPageShell>
  );
}
