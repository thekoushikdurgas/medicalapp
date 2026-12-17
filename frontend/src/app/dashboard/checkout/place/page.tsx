"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation } from "@apollo/client";
import { ChemistGate } from "@/components/screens/ChemistPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import { clearCart, readCart } from "@/lib/chemist-cart";
import { PLACE_ORDER_MUTATION } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistGate title="Place order" subtitle="RS-13">
      {() => <Body />}
    </ChemistGate>
  );
}

function Body() {
  const router = useRouter();
  const [lines, setLines] = useState(readCart());
  const [msg, setMsg] = useState("");
  const [place, mut] = useMutation(PLACE_ORDER_MUTATION);
  useEffect(() => { setLines(readCart()); }, []);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    if (!lines.length) {
      setMsg("Cart is empty");
      return;
    }
    const res = await place({
      variables: {
        lines: lines.map((l) => ({ productId: l.productId, quantity: l.quantity })),
        idempotencyKey: `cart-${Date.now()}`,
        remarks: "Placed from chemist mobile checkout",
      },
    });
    const payload = res.data?.placeOrder;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    clearCart();
    if (payload?.id) {
      sessionStorage.setItem("pf_last_order_id", payload.id);
      router.push(`/dashboard/orders/confirmation?orderId=${payload.id}`);
    }
  }

  return (
    <form onSubmit={onSubmit} className="max-w-md space-y-space-3">
      <p className="font-body text-body-md">{lines.length} line(s) ready to place.</p>
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <button type="submit" disabled={mut.loading || !lines.length} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary disabled:opacity-50">
        {mut.loading ? "Placing…" : "Confirm place order"}
      </button>
      <Link href="/dashboard/checkout" className="block font-label text-label-md text-light-primary">Back to summary</Link>
    </form>
  );
}
