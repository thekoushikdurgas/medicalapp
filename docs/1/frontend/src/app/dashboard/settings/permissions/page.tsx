"use client";

import { useState } from "react";
import { AuthGuard } from "@/components/auth/AuthGuard";
import { AppShell } from "@/components/layout/AppShell";
import { AuthUser } from "@/lib/auth";

export default function DevicePermissionsPage() {
  return (
    <AuthGuard>
      {(user) => <Permissions user={user} />}
    </AuthGuard>
  );
}

function Permissions({ user }: { user: AuthUser }) {
  const [camera, setCamera] = useState<string>("Not requested");
  const [location, setLocation] = useState<string>("Not requested");
  const [notify, setNotify] = useState<string>(
    typeof Notification !== "undefined" ? Notification.permission : "unsupported"
  );

  async function requestCamera() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      stream.getTracks().forEach((t) => t.stop());
      setCamera("Granted");
    } catch {
      setCamera("Denied or unavailable");
    }
  }

  function requestLocation() {
    if (!navigator.geolocation) {
      setLocation("Unsupported");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      () => setLocation("Granted"),
      () => setLocation("Denied or unavailable")
    );
  }

  async function requestNotify() {
    if (typeof Notification === "undefined") {
      setNotify("unsupported");
      return;
    }
    const result = await Notification.requestPermission();
    setNotify(result);
  }

  return (
    <AppShell user={user} title="Device permissions" subtitle="ACC-06 · Browser capabilities used for POD and alerts">
      <div className="bg-light-surface-card border border-light-border rounded-lg p-space-6 space-y-space-5 max-w-2xl">
        <div className="flex flex-wrap items-center justify-between gap-space-3">
          <div>
            <p className="font-label text-label-md">Camera</p>
            <p className="font-body text-body-md text-light-on-surface-secondary">Used for proof-of-delivery photos.</p>
            <p className="font-caption text-caption mt-space-1">Status: {camera}</p>
          </div>
          <button type="button" onClick={requestCamera} className="h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md">
            Request
          </button>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-space-3">
          <div>
            <p className="font-label text-label-md">Location</p>
            <p className="font-body text-body-md text-light-on-surface-secondary">Optional delivery stop context.</p>
            <p className="font-caption text-caption mt-space-1">Status: {location}</p>
          </div>
          <button type="button" onClick={requestLocation} className="h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md">
            Request
          </button>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-space-3">
          <div>
            <p className="font-label text-label-md">Notifications</p>
            <p className="font-body text-body-md text-light-on-surface-secondary">Browser permission for push-style alerts.</p>
            <p className="font-caption text-caption mt-space-1">Status: {notify}</p>
          </div>
          <button type="button" onClick={requestNotify} className="h-10 px-space-4 rounded border border-light-border-strong font-label text-label-md">
            Request
          </button>
        </div>
      </div>
    </AppShell>
  );
}
