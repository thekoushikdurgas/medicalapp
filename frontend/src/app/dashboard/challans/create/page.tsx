"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@apollo/client";
import { OpsAdminGate } from "@/components/screens/OpsAdminPage";
import { ErrorPanel } from "@/components/ui/ErrorPanel";
import {
  GENERATE_DELIVERY_CHALLAN_MUTATION,
  WAREHOUSE_QUEUE_QUERY,
} from "@/lib/graphql-queries";

export default function Page() {
  return (
    <OpsAdminGate title="Delivery challan" subtitle="WH-30">
      {() => <Form />}
    </OpsAdminGate>
  );
}

function Form() {
  const router = useRouter();
  const queue = useQuery(WAREHOUSE_QUEUE_QUERY, { fetchPolicy: "network-only" });
  const packed = (queue.data?.warehouseQueue || []).filter((o: any) => o.status === "PACKED");
  const [orderId, setOrderId] = useState("");
  const [cartons, setCartons] = useState("1");
  const [transporter, setTransporter] = useState("Local Van");
  const [vehicle, setVehicle] = useState("");
  const [msg, setMsg] = useState("");
  const [generate, mut] = useMutation(GENERATE_DELIVERY_CHALLAN_MUTATION);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMsg("");
    const res = await generate({
      variables: {
        orderId,
        totalCartons: Number(cartons) || 1,
        transporterName: transporter || null,
        vehicleNumber: vehicle || null,
      },
    });
    const payload = res.data?.generateDeliveryChallan;
    if (payload?.code) {
      setMsg(payload.message);
      return;
    }
    if (payload?.id) router.push(`/dashboard/challans/${payload.id}`);
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg space-y-space-3">
      {mut.error ? <ErrorPanel message={mut.error.message} /> : null}
      {msg ? <p className="text-light-danger">{msg}</p> : null}
      <select required value={orderId} onChange={(e) => setOrderId(e.target.value)} className="w-full h-10 rounded border border-light-border-strong px-space-2">
        <option value="">Packed order…</option>
        {packed.map((o: any) => (
          <option key={o.id} value={o.id}>{o.orderNumber}</option>
        ))}
      </select>
      <input type="number" min={1} value={cartons} onChange={(e) => setCartons(e.target.value)} className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <input value={transporter} onChange={(e) => setTransporter(e.target.value)} placeholder="Transporter" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <input value={vehicle} onChange={(e) => setVehicle(e.target.value)} placeholder="Vehicle number" className="w-full h-10 px-space-3 rounded border border-light-border-strong" />
      <button type="submit" disabled={mut.loading} className="h-10 px-space-4 rounded bg-light-primary text-light-on-primary">
        Generate challan
      </button>
    </form>
  );
}
