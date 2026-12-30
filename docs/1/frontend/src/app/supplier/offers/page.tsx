"use client";

import { EmptyState } from "@/components/ui/EmptyState";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";

export default function SupplierOffersPage() {
  return (
    <AuthGuard>
      {(user) => (
        <AppShell user={user} title="Supplier offers" subtitle="Quoted prices and availability declarations.">
          <EmptyState
            title="Select a supplier organisation"
            description="Open the supplier portal home, then load offers with supplierOffers(supplierId) once an organisation is linked to your user."
            actionLabel="Portal home"
            actionHref="/supplier"
          />
        </AppShell>
      )}
    </AuthGuard>
  );
}
