"use client";

export function ErrorPanel({
  message,
  onRetry,
  referenceId,
}: {
  message: string;
  onRetry?: () => void;
  referenceId?: string | null;
}) {
  return (
    <div
      role="alert"
      className="bg-danger-container text-on-danger-container border border-light-border rounded-lg p-space-4 space-y-space-3"
    >
      <p className="font-body text-body-md">{message}</p>
      {referenceId ? (
        <p className="font-mono text-mono-sm opacity-80">Ref: {referenceId}</p>
      ) : null}
      {onRetry ? (
        <button
          type="button"
          onClick={onRetry}
          className="h-10 px-space-4 rounded bg-light-surface-card text-light-on-surface font-label text-label-md border border-light-border"
        >
          Retry
        </button>
      ) : null}
    </div>
  );
}
