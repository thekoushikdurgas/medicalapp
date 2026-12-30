"use client";

export function passwordStrengthScore(password: string): number {
  let score = 0;
  if (password.length >= 12) score += 1;
  if (password.length >= 16) score += 1;
  if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score += 1;
  if (/\d/.test(password)) score += 1;
  if (/[^A-Za-z0-9]/.test(password)) score += 1;
  return Math.min(score, 4);
}

const LABELS = ["Too short", "Weak", "Fair", "Good", "Strong"] as const;

export function PasswordStrength({ password }: { password: string }) {
  const score = passwordStrengthScore(password);
  const pct = password ? ((score + (password.length >= 12 ? 0 : 0)) / 4) * 100 : 0;
  const label = !password ? "Enter a password" : password.length < 12 ? "Minimum 12 characters" : LABELS[score];

  return (
    <div className="space-y-space-1" aria-live="polite">
      <div className="h-2 rounded bg-light-border overflow-hidden">
        <div
          className={`h-full transition-all ${
            score <= 1 ? "bg-danger" : score === 2 ? "bg-warning" : "bg-success"
          }`}
          style={{ width: `${password ? Math.max(pct, 12.5) : 0}%` }}
        />
      </div>
      <p className="font-caption text-caption text-light-on-surface-muted">{label}</p>
    </div>
  );
}
