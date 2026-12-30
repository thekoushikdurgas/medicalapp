"use client";

const TONE: Record<string, string> = {
  success: "bg-success-container text-on-success-container",
  warning: "bg-warning-container text-on-warning-container",
  danger: "bg-danger-container text-on-danger-container",
  info: "bg-info-container text-on-info-container",
  neutral: "bg-light-primary-container text-light-on-primary-container",
};

export function StatusBadge({
  label,
  status,
  tone = "neutral",
}: {
  label?: string;
  status?: string;
  tone?: keyof typeof TONE | string;
}) {
  const text = label ?? status ?? "";
  const resolvedTone =
    tone !== "neutral"
      ? tone
      : /DELIVERED|PAID|APPROVED|ACTIVE|READ|SUCCESS/i.test(text)
        ? "success"
        : /PENDING|PLACED|CONFIRMED|UNREAD|ASSIGNED|IN_TRANSIT/i.test(text)
          ? "warning"
          : /CANCELLED|FAILED|REJECTED|DENIED|INACTIVE/i.test(text)
            ? "danger"
            : "info";
  const cls = TONE[resolvedTone] ?? TONE.neutral;
  return (
    <span className={`inline-flex px-space-2 py-0.5 rounded font-caption text-caption font-medium ${cls}`}>
      {text}
    </span>
  );
}
