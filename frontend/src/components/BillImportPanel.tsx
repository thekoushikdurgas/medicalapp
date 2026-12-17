"use client";

import { useCallback, useMemo, useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { SideDrawer } from "@/components/ui/SideDrawer";
import { EmptyState } from "@/components/ui/EmptyState";
import { getAccessToken } from "@/lib/apollo-client";
import {
  BILL_DOCUMENTS_QUERY,
  CONFIRM_BILL_IMPORT_MUTATION,
  PURCHASE_ORDERS_QUERY,
} from "@/lib/graphql-queries";

type DraftLine = {
  product_name?: string;
  pack_size?: string;
  batch_number?: string;
  expiry_date?: string;
  quantity?: number;
  free_quantity?: number;
  rate?: number;
  mrp?: number;
  discount_pct?: number;
  line_amount?: number;
};

type Draft = {
  doc_class?: string;
  warnings?: string[];
  header?: Record<string, unknown>;
  lines?: DraftLine[];
  totals?: Record<string, number | null>;
  products?: Array<{ name?: string; pack_size?: string; manufacturer?: string }>;
};

function apiBase(): string {
  const gql =
    process.env.NEXT_PUBLIC_GRAPHQL_ENDPOINT ||
    process.env.NEXT_PUBLIC_GRAPHQL_URL ||
    "http://localhost:8000/graphql";
  return gql.replace(/\/graphql\/?$/, "");
}

export function BillImportPanel() {
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [reviewOpen, setReviewOpen] = useState(false);
  const [activeBillId, setActiveBillId] = useState<string | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [confirmMsg, setConfirmMsg] = useState<string | null>(null);

  const { data: billsData, refetch: refetchBills } = useQuery(BILL_DOCUMENTS_QUERY, {
    variables: { limit: 30 },
    fetchPolicy: "network-only",
  });
  const { data: purchasesData, refetch: refetchPurchases } = useQuery(PURCHASE_ORDERS_QUERY, {
    fetchPolicy: "network-only",
  });
  const [confirmImport, { loading: confirming }] = useMutation(CONFIRM_BILL_IMPORT_MUTATION);

  const bills = billsData?.billDocuments || [];
  const purchases = purchasesData?.purchaseOrders || [];

  const lineSum = useMemo(() => {
    if (!draft?.lines?.length) return 0;
    return draft.lines.reduce((acc, ln) => acc + Number(ln.line_amount || 0), 0);
  }, [draft]);

  const grandTotal = Number(draft?.totals?.grand_total || 0);
  const totalsMismatch =
    grandTotal > 0 && lineSum > 0 && Math.abs(grandTotal - lineSum) > Math.max(5, grandTotal * 0.02);

  const openReview = (bill: {
    id: string;
    docClass?: string;
    parsedJson?: Draft | null;
  }) => {
    setActiveBillId(bill.id);
    setDraft(
      bill.parsedJson
        ? JSON.parse(JSON.stringify(bill.parsedJson))
        : {
            doc_class: bill.docClass || "UNKNOWN",
            header: {},
            lines: [],
            totals: {},
            warnings: ["No parsed draft — fill fields manually."],
          },
    );
    setConfirmMsg(null);
    setReviewOpen(true);
  };

  const onUpload = useCallback(
    async (file: File | null) => {
      if (!file) return;
      setUploading(true);
      setUploadError(null);
      try {
        const token = getAccessToken() || "";
        const form = new FormData();
        form.append("file", file);
        const res = await fetch(`${apiBase()}/api/bills/upload?auto_parse=true`, {
          method: "POST",
          headers: token ? { Authorization: `Bearer ${token}` } : {},
          credentials: "include",
          body: form,
        });
        const body = await res.json();
        if (!res.ok) throw new Error(body.detail || "Upload failed");
        await refetchBills();
        openReview({
          id: body.id,
          docClass: body.doc_class,
          parsedJson: body.parsed_json,
        });
      } catch (err: unknown) {
        setUploadError(err instanceof Error ? err.message : "Upload failed");
      } finally {
        setUploading(false);
      }
    },
    [refetchBills],
  );

  const updateHeader = (key: string, value: string) => {
    setDraft((prev) =>
      prev ? { ...prev, header: { ...(prev.header || {}), [key]: value || null } } : prev,
    );
  };

  const updateLine = (idx: number, key: keyof DraftLine, value: string) => {
    setDraft((prev) => {
      if (!prev?.lines) return prev;
      const lines = [...prev.lines];
      const row = { ...lines[idx] };
      if (
        key === "quantity" ||
        key === "free_quantity" ||
        key === "rate" ||
        key === "mrp" ||
        key === "discount_pct" ||
        key === "line_amount"
      ) {
        (row as Record<string, unknown>)[key] = value === "" ? 0 : Number(value);
      } else {
        (row as Record<string, unknown>)[key] = value;
      }
      lines[idx] = row;
      return { ...prev, lines };
    });
  };

  const handleConfirm = async () => {
    if (!activeBillId || !draft) return;
    setConfirmMsg(null);
    try {
      const res = await confirmImport({
        variables: {
          input: {
            billDocumentId: activeBillId,
            reviewedDraft: draft,
          },
        },
      });
      const payload = res.data?.confirmBillImport;
      if (payload?.code) {
        setConfirmMsg(payload.message);
        return;
      }
      setConfirmMsg(
        payload?.parseStatus === "COMMITTED"
          ? `Committed as ${payload.committedRefType || "record"}`
          : "Saved",
      );
      await refetchBills();
      await refetchPurchases();
      setTimeout(() => setReviewOpen(false), 800);
    } catch (err: unknown) {
      setConfirmMsg(err instanceof Error ? err.message : "Confirm failed");
    }
  };

  return (
    <div className="space-y-space-4 mb-space-6">
      <div className="bg-light-surface-card border border-dashed border-light-border rounded-lg p-space-4">
        <div className="flex flex-wrap items-center justify-between gap-space-3">
          <div>
            <h2 className="font-headline text-headline-sm m-0">Bill upload → review → import</h2>
            <p className="font-body text-body-md text-light-on-surface-secondary m-0 mt-space-1">
              Upload supplier GST invoices or closing-stock PDFs. Confirm writes stock via goods receipt.
            </p>
          </div>
          <label className="inline-flex h-10 px-space-4 items-center rounded bg-light-primary text-light-on-primary font-label text-label-md cursor-pointer">
            {uploading ? "Uploading…" : "Upload PDF / JPEG"}
            <input
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,.webp,application/pdf,image/*"
              className="hidden"
              disabled={uploading}
              onChange={(e) => onUpload(e.target.files?.[0] || null)}
            />
          </label>
        </div>
        {uploadError ? <p className="text-danger font-body text-body-md mt-space-2">{uploadError}</p> : null}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-space-4">
        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4">
          <h3 className="font-headline text-headline-sm mt-0">Uploaded bills</h3>
          {!bills.length ? (
            <EmptyState title="No bills uploaded" description="Upload a supplier bill to begin review." />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr>
                    <th scope="col" className="text-left py-2">File</th>
                    <th scope="col" className="text-left py-2">Class</th>
                    <th scope="col" className="text-left py-2">Status</th>
                    <th scope="col" className="text-left py-2" />
                  </tr>
                </thead>
                <tbody>
                  {bills.map((b: { id: string; originalFilename: string; docClass: string; parseStatus: string; parsedJson?: Draft }) => (
                    <tr key={b.id} className="border-t border-light-border">
                      <td className="py-2">{b.originalFilename}</td>
                      <td>{b.docClass}</td>
                      <td>{b.parseStatus}</td>
                      <td>
                        <button
                          type="button"
                          className="h-8 px-space-3 rounded border border-light-border font-label text-label-md"
                          onClick={() => openReview(b)}
                          disabled={b.parseStatus === "COMMITTED"}
                        >
                          {b.parseStatus === "COMMITTED" ? "Done" : "Review"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="bg-light-surface-card border border-light-border rounded-lg p-space-4">
          <h3 className="font-headline text-headline-sm mt-0">Purchase orders</h3>
          {!purchases.length ? (
            <EmptyState title="No purchase orders" description="Confirmed bill imports create goods receipts against configured suppliers." />
          ) : (
            <ul className="m-0 pl-space-4 font-body text-body-md space-y-space-2">
              {purchases.slice(0, 20).map((p: { id: string; poNumber: string; status: string; totalAmount?: string }) => (
                <li key={p.id}>
                  <strong>{p.poNumber}</strong> · {p.status}
                  {p.totalAmount != null ? ` · ₹${Number(p.totalAmount).toFixed(2)}` : ""}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <SideDrawer open={reviewOpen} onClose={() => setReviewOpen(false)} title="Review bill draft">
        {draft ? (
          <div className="space-y-space-3">
            {(draft.warnings || []).map((w, i) => (
              <p key={i} className="font-caption text-caption text-warning m-0">{w}</p>
            ))}
            <label className="block font-label text-label-md space-y-space-1">
              Document class
              <select
                className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                value={draft.doc_class || "UNKNOWN"}
                onChange={(e) => setDraft((prev) => (prev ? { ...prev, doc_class: e.target.value } : prev))}
              >
                <option value="PURCHASE">PURCHASE</option>
                <option value="CLOSING_STOCK">CLOSING_STOCK</option>
                <option value="UNKNOWN">UNKNOWN</option>
              </select>
            </label>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-space-2">
              {[
                ["supplier_name", "Supplier"],
                ["invoice_number", "Invoice #"],
                ["invoice_date", "Invoice date (YYYY-MM-DD)"],
                ["supplier_gstin", "Supplier GSTIN"],
              ].map(([key, label]) => (
                <label key={key} className="block font-caption text-caption space-y-space-1">
                  {label}
                  <input
                    className="w-full h-10 px-space-3 rounded border border-light-border-strong"
                    value={String((draft.header || {})[key] ?? "")}
                    onChange={(e) => updateHeader(key, e.target.value)}
                  />
                </label>
              ))}
            </div>
            {totalsMismatch ? (
              <p className="text-danger font-caption text-caption">
                Warning: line amounts (₹{lineSum.toFixed(2)}) differ from grand total (₹{grandTotal.toFixed(2)}).
              </p>
            ) : null}
            {(draft.lines || []).length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr>
                      <th scope="col">Product</th>
                      <th scope="col">Batch</th>
                      <th scope="col">Exp</th>
                      <th scope="col">Qty</th>
                      <th scope="col">Free</th>
                      <th scope="col">Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(draft.lines || []).map((ln, idx) => (
                      <tr key={idx}>
                        <td>
                          <input className="w-28 h-8 px-1 border rounded" value={ln.product_name || ""} onChange={(e) => updateLine(idx, "product_name", e.target.value)} />
                        </td>
                        <td>
                          <input className="w-20 h-8 px-1 border rounded" value={ln.batch_number || ""} onChange={(e) => updateLine(idx, "batch_number", e.target.value)} />
                        </td>
                        <td>
                          <input className="w-24 h-8 px-1 border rounded" value={ln.expiry_date || ""} onChange={(e) => updateLine(idx, "expiry_date", e.target.value)} />
                        </td>
                        <td>
                          <input className="w-14 h-8 px-1 border rounded" type="number" value={ln.quantity ?? 0} onChange={(e) => updateLine(idx, "quantity", e.target.value)} />
                        </td>
                        <td>
                          <input className="w-14 h-8 px-1 border rounded" type="number" value={ln.free_quantity ?? 0} onChange={(e) => updateLine(idx, "free_quantity", e.target.value)} />
                        </td>
                        <td>
                          <input className="w-16 h-8 px-1 border rounded" type="number" step="0.01" value={ln.rate ?? 0} onChange={(e) => updateLine(idx, "rate", e.target.value)} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : null}
            {confirmMsg ? <p className="font-label text-label-md">{confirmMsg}</p> : null}
            <button
              type="button"
              className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary font-label text-label-md disabled:opacity-60"
              disabled={confirming || !activeBillId}
              onClick={handleConfirm}
            >
              {confirming ? "Committing…" : "Confirm & save to DB"}
            </button>
          </div>
        ) : null}
      </SideDrawer>
    </div>
  );
}
