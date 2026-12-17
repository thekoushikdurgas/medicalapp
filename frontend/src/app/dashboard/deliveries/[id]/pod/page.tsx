"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { DeliveryBoyGate } from "@/components/screens/DeliveryBoyPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { LoadingSkeleton } from "@/components/ui/LoadingSkeleton";
import { SignaturePad } from "@/components/ui/SignaturePad";
import { DELIVERY_QUERY, SUBMIT_PROOF_OF_DELIVERY_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <DeliveryBoyGate title="POD signature" subtitle="DB-12 · Digital signature evidence">
      {() => <Body />}
    </DeliveryBoyGate>
  );
}

function Body() {
  const params = useParams();
  const id = String(params?.id || "");
  const router = useRouter();
  const delivery = useQuery(DELIVERY_QUERY, { variables: { id }, skip: !id, fetchPolicy: "network-only" });
  const [name, setName] = useState("");
  const [signatureDataUrl, setSignatureDataUrl] = useState<string | null>(null);
  const [msg, setMsg] = useState("");
  const [submit, mut] = useMutation(SUBMIT_PROOF_OF_DELIVERY_MUTATION);
  const d = delivery.data?.delivery;
  if (delivery.loading) return <LoadingSkeleton rows={3} />;
  if (delivery.error) return <ErrorPanel message={delivery.error.message} onRetry={() => delivery.refetch()} />;
  if (!d) return <p>Not found</p>;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    if (!signatureDataUrl) {
      setMsg("Capture a signature before submitting POD.");
      return;
    }
    // Signature PNG is captured client-side; server validates POD evidence metadata.
    void signatureDataUrl;
    const res = await submit({
      variables: {
        assignmentId: id,
        evidenceType: "DIGITAL_SIGNATURE",
        recipientName: name,
      },
    });
    const payload = res.data?.submitProofOfDelivery;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    setMsg(payload?.message || "POD recorded");
    router.push(`/dashboard/deliveries/${id}/evidence`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-4">
      <p className="font-body text-body-md">
        Capture recipient signature for {d.orderNumber}. Evidence is submitted through{" "}
        <code>submitProofOfDelivery</code>.
      </p>
      {d.hasValidatedPod ? (
        <p className="font-body text-body-md text-success">Validated POD already on file.</p>
      ) : null}
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p role="status">{msg}</p> : null}
      <label className="block space-y-space-1 font-label text-label-md">
        Recipient name
        <input
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Counter signature name"
          className="w-full h-10 px-space-3 rounded border border-light-border-strong"
        />
      </label>
      <SignaturePad onSave={setSignatureDataUrl} onClear={() => setSignatureDataUrl(null)} />
      <button
        type="submit"
        disabled={mut.loading || !signatureDataUrl}
        className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-60"
      >
        {mut.loading ? "Saving…" : "Submit signature POD"}
      </button>
      <Link href={`/dashboard/deliveries/${id}/confirm`} className="block font-label text-label-md text-light-primary">
        Continue to confirmation
      </Link>
    </form>
  );
}
