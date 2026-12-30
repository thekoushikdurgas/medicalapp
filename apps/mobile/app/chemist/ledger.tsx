import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  useColorScheme,
  View,
} from "react-native";
import { useRouter } from "expo-router";
import {
  fetchChemistLedgerAndInvoices,
  getMobileSession,
  MobileApiError,
  type ChemistInvoiceItem,
  type ChemistLedgerData,
} from "../../src/lib/api";
import { getPalette, radii, spacing, typography } from "../../src/theme/tokens";

const MONO_FONT = Platform.OS === "ios" ? "Menlo" : "monospace";

const CHEMIST_TABS = [
  { key: "index", label: "Catalog", path: "/chemist" },
  { key: "cart", label: "Cart", path: "/chemist/cart" },
  { key: "orders", label: "Orders", path: "/chemist/orders" },
  { key: "ledger", label: "Ledger", path: "/chemist/ledger" },
  { key: "returns", label: "Returns", path: "/chemist/returns" },
  { key: "team", label: "Team", path: "/chemist/team" },
] as const;

export default function ChemistLedgerScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [ledger, setLedger] = useState<ChemistLedgerData | null>(null);
  const [invoices, setInvoices] = useState<ChemistInvoiceItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [offline, setOffline] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!session) {
      router.replace("/login");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetchChemistLedgerAndInvoices(session.accessToken);
      setLedger(res.ledger);
      setInvoices(res.invoices);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load ledger and invoices.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={palette.primary} />
        <Text style={styles.mutedText}>Loading ledger &amp; invoices...</Text>
      </View>
    );
  }

  return (
    <View style={styles.screen}>
      <ScrollView style={styles.container} contentContainerStyle={styles.content}>
        <View style={styles.statusBar}>
          <View style={styles.statusDotRow}>
            <View style={[styles.statusDot, offline ? styles.dotWarning : styles.dotOnline]} />
            <Text style={styles.statusText}>
              {offline ? "Offline · Cached View" : "Online · Synced"}
            </Text>
          </View>
          <Text style={styles.eyebrow}>RS-16 · CREDIT &amp; LEDGER</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>Ledger &amp; Invoices</Text>
            <Text style={styles.monoSub}>{invoices.length} INVOICES</Text>
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.back()}>
            <Text style={styles.backBtnText}>Back</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to sync credit balance and invoices.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void load()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {error ? (
          <View style={styles.errorBox}>
            <Text style={styles.errorText}>{error}</Text>
            <Pressable style={styles.retryBtn} onPress={() => void load()}>
              <Text style={styles.retryText}>Retry</Text>
            </Pressable>
          </View>
        ) : null}

        {ledger ? (
          <View style={styles.kpiRow}>
            <View style={styles.kpiCard}>
              <Text style={styles.cardLabel}>Current Balance</Text>
              <Text style={styles.kpiValue}>₹{ledger.currentBalance}</Text>
              {ledger.paymentTermsDays != null ? (
                <Text style={styles.tabularMuted}>Terms: {ledger.paymentTermsDays} days</Text>
              ) : null}
            </View>
            <View style={styles.kpiCard}>
              <Text style={styles.cardLabel}>Available Credit</Text>
              <Text style={styles.kpiValue}>₹{ledger.availableCredit ?? "0.00"}</Text>
              {ledger.creditLimit ? (
                <Text style={styles.tabularMuted}>Limit: ₹{ledger.creditLimit}</Text>
              ) : null}
            </View>
          </View>
        ) : null}

        <Text style={styles.sectionTitle}>Invoices ({invoices.length})</Text>
        {invoices.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.mutedText}>No invoices issued yet.</Text>
          </View>
        ) : (
          invoices.map((inv) => {
            const paid = Number(inv.balance?.amountPaid ?? 0);
            const credited = Number(inv.balance?.amountCredited ?? 0);
            const total = Number(inv.balance?.invoiceTotal ?? inv.grandTotal);
            const due = Math.max(0, total - paid - credited);
            return (
              <View key={inv.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.monoTitle}>{inv.invoiceNumber}</Text>
                  <View style={[styles.badge, due > 0 ? styles.badgeWarning : styles.badgeSuccess]}>
                    <Text
                      style={[
                        styles.badgeText,
                        due > 0 ? styles.badgeWarningText : styles.badgeSuccessText,
                      ]}
                    >
                      {due > 0 ? `Due ₹${due.toFixed(2)}` : "Settled"}
                    </Text>
                  </View>
                </View>
                <Text style={styles.price}>Total: ₹{inv.grandTotal}</Text>
                <Text style={styles.tabularMuted}>
                  Date: {inv.invoiceDate}
                  {inv.dueDate ? ` · Due: ${inv.dueDate}` : ""}
                </Text>
              </View>
            );
          })
        )}

        <Text style={styles.sectionTitle}>Ledger Entries ({ledger?.entries.length ?? 0})</Text>
        {(!ledger || ledger.entries.length === 0) && !error ? (
          <View style={styles.card}>
            <Text style={styles.mutedText}>No ledger entries recorded yet.</Text>
          </View>
        ) : (
          ledger?.entries.map((entry) => {
            const isDebit = Number(entry.debit) > 0;
            return (
              <View key={entry.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.cardLabel}>{entry.entryType}</Text>
                  <Text style={styles.tabularMuted}>{entry.entryDate}</Text>
                </View>
                <View style={styles.metaRow}>
                  <Text style={isDebit ? styles.debitText : styles.creditText}>
                    {isDebit ? `+₹${entry.debit} DR` : `-₹${entry.credit} CR`}
                  </Text>
                  <Text style={styles.tabularMuted}>Bal: ₹{entry.balanceAfter}</Text>
                </View>
                <Text style={styles.monoRef}>
                  {entry.referenceType} · {entry.referenceId.slice(0, 8)}
                </Text>
                {entry.narration ? <Text style={styles.mutedText}>{entry.narration}</Text> : null}
              </View>
            );
          })
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "ledger";
          return (
            <Pressable
              key={tab.key}
              style={[styles.navItem, active && styles.navItemActive]}
              onPress={() => {
                if (active) {
                  router.replace(tab.path);
                } else {
                  router.push(tab.path);
                }
              }}
            >
              <Text
                numberOfLines={1}
                style={[styles.navText, active && styles.navTextActive]}
              >
                {tab.label}
              </Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

function createStyles(palette: ReturnType<typeof getPalette>) {
  return StyleSheet.create({
    screen: { flex: 1, backgroundColor: palette.canvas },
    container: { flex: 1 },
    content: {
      padding: spacing.pageGutterMobile,
      gap: spacing.s3,
      paddingTop: spacing.s10,
      paddingBottom: spacing.s6,
    },
    center: {
      flex: 1,
      backgroundColor: palette.canvas,
      alignItems: "center",
      justifyContent: "center",
      gap: spacing.s3,
    },
    statusBar: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
    statusDotRow: { flexDirection: "row", alignItems: "center", gap: spacing.s1_5 },
    statusDot: { width: 8, height: 8, borderRadius: radii.pill },
    dotOnline: { backgroundColor: palette.success },
    dotWarning: { backgroundColor: palette.warning },
    statusText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    eyebrow: { color: palette.primary, fontSize: typography.caption, fontWeight: "700", letterSpacing: 0.8 },
    headerRow: {
      flexDirection: "row",
      justifyContent: "space-between",
      alignItems: "center",
      gap: spacing.s2,
      marginBottom: spacing.s1,
    },
    headerTitleWrap: { flex: 1 },
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary },
    monoSub: {
      fontSize: typography.monoSm,
      color: palette.textMuted,
      fontFamily: MONO_FONT,
      fontVariant: ["tabular-nums"],
      marginTop: spacing.s1,
    },
    backBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    backBtnText: { color: palette.primary, fontWeight: "600", fontSize: typography.body },
    kpiRow: { flexDirection: "row", gap: spacing.s3 },
    kpiCard: {
      flex: 1,
      backgroundColor: palette.card,
      borderRadius: radii.card,
      borderWidth: 1,
      borderColor: palette.border,
      padding: spacing.compactCardPadding,
      gap: spacing.s1,
    },
    kpiValue: {
      fontSize: typography.h2,
      fontWeight: "700",
      color: palette.textPrimary,
      fontVariant: ["tabular-nums"],
    },
    sectionTitle: {
      fontSize: typography.titleMd,
      fontWeight: "700",
      color: palette.textPrimary,
      marginTop: spacing.s2,
      fontVariant: ["tabular-nums"],
    },
    card: {
      backgroundColor: palette.card,
      borderRadius: radii.card,
      borderWidth: 1,
      borderColor: palette.border,
      padding: spacing.compactCardPadding,
      gap: spacing.s1_5,
    },
    cardLabel: { fontSize: typography.caption, color: palette.textMuted, fontWeight: "700" },
    monoTitle: {
      fontSize: typography.titleMd,
      fontWeight: "700",
      color: palette.textPrimary,
      fontFamily: MONO_FONT,
    },
    monoRef: {
      fontSize: typography.monoSm,
      color: palette.textMuted,
      fontFamily: MONO_FONT,
    },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    price: {
      fontSize: typography.bodyLg,
      fontWeight: "700",
      color: palette.primary,
      fontVariant: ["tabular-nums"],
    },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeWarning: { backgroundColor: palette.warningContainer },
    badgeWarningText: { color: palette.onWarningContainer },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700", fontVariant: ["tabular-nums"] },
    debitText: {
      fontSize: typography.bodyLg,
      fontWeight: "700",
      color: palette.danger,
      fontVariant: ["tabular-nums"],
    },
    creditText: {
      fontSize: typography.bodyLg,
      fontWeight: "700",
      color: palette.success,
      fontVariant: ["tabular-nums"],
    },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    tabularMuted: {
      fontSize: typography.body,
      color: palette.textSecondary,
      fontVariant: ["tabular-nums"],
    },
    offlineBox: {
      backgroundColor: palette.warningContainer,
      borderRadius: radii.control,
      padding: spacing.s3,
      gap: spacing.s2,
    },
    offlineText: { color: palette.onWarningContainer, fontSize: typography.body, fontWeight: "500" },
    retryWarningBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.warning,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
    },
    retryWarningText: { color: palette.textInverse, fontWeight: "600" },
    errorBox: {
      backgroundColor: palette.dangerContainer,
      borderRadius: radii.control,
      padding: spacing.s3,
      gap: spacing.s2,
    },
    errorText: { color: palette.onDangerContainer, fontSize: typography.body },
    retryBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.danger,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
    },
    retryText: { color: palette.textInverse, fontWeight: "600" },
    bottomNav: {
      flexDirection: "row",
      backgroundColor: palette.card,
      borderTopWidth: 1,
      borderTopColor: palette.border,
      paddingHorizontal: spacing.s1,
      paddingVertical: spacing.s2,
      gap: spacing.s1,
    },
    navItem: {
      flex: 1,
      minHeight: spacing.touchTargetMin,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      paddingHorizontal: 2,
    },
    navItemActive: { backgroundColor: palette.primaryContainer },
    navText: { fontSize: 11, fontWeight: "600", color: palette.textSecondary },
    navTextActive: { color: palette.onPrimaryContainer, fontWeight: "700" },
  });
}
