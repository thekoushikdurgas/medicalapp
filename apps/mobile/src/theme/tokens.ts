/**
 * Pharmacy Fantasy — Canonical React Native Design Tokens
 * Source of truth: Stitch Project 10804518956669211489 (Direction A — Clinical Enterprise)
 * Mirrors styles/tokens.css for Light and Dark modes.
 */

export type ThemeMode = "light" | "dark";

export const brandColors = {
  emerald: "#059669",
  emeraldHover: "#047857",
  emeraldSoft: "#ECFDF5",
  accentSoft: "#EFF6FF",
} as const;

export const lightPalette = {
  primary: "#047857",
  primary600: "#059669",
  primaryContainer: "#ECFDF5",
  onPrimary: "#FFFFFF",
  onPrimaryContainer: "#065F46",

  canvas: "#F8FAFC",
  card: "#FFFFFF",
  elevated: "#FFFFFF",
  subtle: "#F1F5F9",
  selected: "#ECFDF5",

  textPrimary: "#0F172A",
  textSecondary: "#475569",
  textMuted: "#64748B",
  textDisabled: "#94A3B8",
  textInverse: "#FFFFFF",

  border: "#E2E8F0",
  borderStrong: "#CBD5E1",
  borderSelected: "#059669",

  success: "#15803D",
  successContainer: "#DCFCE7",
  onSuccessContainer: "#14532D",

  warning: "#B45309",
  warningContainer: "#FEF3C7",
  onWarningContainer: "#78350F",

  danger: "#B91C1C",
  dangerContainer: "#FEE2E2",
  onDangerContainer: "#7F1D1D",

  info: "#1D4ED8",
  infoContainer: "#DBEAFE",
  onInfoContainer: "#1E3A8A",

  scrim: "rgba(15, 23, 42, 0.45)",
} as const;

export const darkPalette = {
  primary: "#10B981",
  primary600: "#10B981",
  primaryContainer: "#064E3B",
  onPrimary: "#022C22",
  onPrimaryContainer: "#A7F3D0",

  canvas: "#0B1120",
  card: "#1E293B",
  elevated: "#1E293B",
  subtle: "#0F172A",
  selected: "#064E3B",

  textPrimary: "#F8FAFC",
  textSecondary: "#CBD5E1",
  textMuted: "#94A3B8",
  textDisabled: "#64748B",
  textInverse: "#0F172A",

  border: "#334155",
  borderStrong: "#475569",
  borderSelected: "#10B981",

  success: "#22C55E",
  successContainer: "#052E16",
  onSuccessContainer: "#86EFAC",

  warning: "#F59E0B",
  warningContainer: "#451A03",
  onWarningContainer: "#FCD34D",

  danger: "#EF4444",
  dangerContainer: "#450A0A",
  onDangerContainer: "#FCA5A5",

  info: "#3B82F6",
  infoContainer: "#172554",
  onInfoContainer: "#93C5FD",

  scrim: "rgba(2, 6, 23, 0.65)",
} as const;

export const spacing = {
  s1: 4,
  s1_5: 6,
  s2: 8,
  s3: 12,
  s4: 16,
  s5: 20,
  s6: 24,
  s8: 32,
  s10: 40,
  s12: 48,
  pageGutterMobile: 16,
  cardPadding: 20,
  compactCardPadding: 16,
  touchTargetMin: 48,
} as const;

export const radii = {
  xs: 4,
  controlSm: 6,
  control: 8,
  cardCompact: 8,
  md: 10,
  card: 14,
  modal: 16,
  pill: 9999,
} as const;

export const typography = {
  displayLgMobile: 28,
  kpi: 28,
  h1: 26,
  h2: 20,
  titleMd: 16,
  bodyLg: 16,
  body: 14,
  labelMd: 13,
  caption: 12,
  monoSm: 12,
} as const;

export function getPalette(mode: ThemeMode = "light") {
  return mode === "dark" ? darkPalette : lightPalette;
}
