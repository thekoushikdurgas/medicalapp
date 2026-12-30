import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  useColorScheme,
  View,
} from "react-native";
import { useRouter } from "expo-router";
import {
  confirmRiderCashHandover,
  fetchRiderDashboard,
  getMobileSession,
  MobileApiError,
  type CashHandoverResult,
  type RiderDashboardData,
} from "../../src/lib/api";
import {
  brandColors,
  getPalette,
  radii,
  spacing,
  typography,
} from "../../src/theme/tokens";

const MONO_FONT = Platform.OS === "ios" ? "Menlo" : "monospace";

export default function DeliveryHandoverScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [dashboard, setDashboard] = useState<RiderDashboardData | null>(null);
  const [collectionIdsText, setCollectionIdsText] = useState("");
  const [receivedAmount, setReceivedAmount] = useState("");
  const [note, setNote] = useState("");
  const [result, setResult] = useState<CashHandoverResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [offline, setOffline] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!session) {
      router.replace("/login");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetchRiderDashboard(session.accessToken);
      setDashboard(res);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(
          err instanceof MobileApiError ? err.message : "Unable to load rider earnings and handover."
        );
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleConfirmHandover() {
    if (!session) return;
    const riderUserId = dashboard?.profile?.userId ?? session.user.id;
    const collectionIds = collectionIdsText
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    if (collectionIds.length === 0 || !receivedAmount.trim() || Number(receivedAmount) <= 0) {
      setError("Enter at least one collection ID and a valid received cash amount.");
      return;
    }
    setSubmitting(true);
    setError(null);
    setResult(null);
    try {
      const handover = await confirmRiderCashHandover(
        {
          riderUserId,
          collectionIds,
          receivedAmount: receivedAmount.trim(),
          ...(note.trim() ? { note: note.trim() } : {}),
        },
        session.accessToken
      );
      setOffline(false);
      setResult(handover);
      setCollectionIdsText("");
      setReceivedAmount("");
      setNote("");
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to confirm cash handover.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={brandColors.emerald} />
        <Text style={styles.mutedText}>Loading handover &amp; earnings...</Text>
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
          <Text style={styles.eyebrow}>DEL-27 · CASH SETTLEMENT</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.title}>Handover &amp; Earnings</Text>
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.replace("/delivery")}>
            <Text style={styles.backBtnText}>Dashboard</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — cash handover confirmation requires hub connectivity.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void load()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {result ? (
          <View style={styles.noticeBox}>
            <Text style={styles.noticeText}>
              Handover #{result.id.slice(0, 8)} · {result.status} · Received ₹
              {result.receivedAmount ?? result.declaredAmount}
            </Text>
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

        <View style={styles.kpiRow}>
          <View style={styles.kpiCard}>
            <Text style={styles.cardLabel}>Total Accrued</Text>
            <Text style={styles.kpiValue}>₹{dashboard?.totalAccrued ?? "0.00"}</Text>
          </View>
          <View style={styles.kpiCard}>
            <Text style={styles.cardLabel}>Total Paid</Text>
            <Text style={styles.kpiValue}>₹{dashboard?.totalPaid ?? "0.00"}</Text>
          </View>
        </View>

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Confirm Warehouse Cash Handover</Text>
          <Text style={styles.mutedText}>
            Cashier settlement clears courier cash liability. Retailer ledger records remain read-only.
          </Text>
          <Text style={styles.label}>Collection IDs (comma-separated)</Text>
          <TextInput
            style={[styles.input, styles.monoInput]}
            value={collectionIdsText}
            onChangeText={setCollectionIdsText}
            placeholder="col-uuid-1, col-uuid-2"
            placeholderTextColor={palette.textMuted}
            editable={!submitting}
          />
          <Text style={styles.label}>Received Cash Amount (₹)</Text>
          <TextInput
            style={styles.input}
            value={receivedAmount}
            onChangeText={setReceivedAmount}
            keyboardType="decimal-pad"
            placeholder="0.00"
            placeholderTextColor={palette.textMuted}
            editable={!submitting}
          />
          <Text style={styles.label}>Handover Note / Cashier Ref (optional)</Text>
          <TextInput
            style={styles.input}
            value={note}
            onChangeText={setNote}
            placeholder="Warehouse counter settlement note"
            placeholderTextColor={palette.textMuted}
            editable={!submitting}
          />
          <Pressable
            style={[styles.primaryBtn, submitting && styles.disabled]}
            disabled={submitting}
            onPress={() => void handleConfirmHandover()}
          >
            <Text style={styles.primaryBtnText}>
              {submitting ? "Confirming..." : "Confirm Cash Handover"}
            </Text>
          </Pressable>
        </View>

        <Text style={styles.sectionTitle}>
          Earnings Breakdown ({dashboard?.earnings?.length ?? 0})
        </Text>
        {!dashboard?.earnings || dashboard.earnings.length === 0 ? (
          <View style={styles.card}>
            <Text style={styles.mutedText}>No rider earnings recorded yet.</Text>
          </View>
        ) : (
          dashboard.earnings.map((earning) => (
            <View key={earning.id} style={styles.card}>
              <View style={styles.metaRow}>
                <Text style={styles.cardTitle}>{earning.earningType}</Text>
                <View style={styles.badgeInfo}>
                  <Text style={styles.badgeInfoText}>{earning.status}</Text>
                </View>
              </View>
              <Text style={styles.price}>₹{earning.amount}</Text>
              <Text style={styles.mutedText}>
                {new Date(earning.createdAt).toLocaleDateString("en-IN")}
                {earning.note ? ` · ${earning.note}` : ""}
              </Text>
            </View>
          ))
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        <Pressable style={styles.navItem} onPress={() => router.replace("/delivery")}>
          <Text style={styles.navText}>Home</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/trip")}>
          <Text style={styles.navText}>Trip</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/pod")}>
          <Text style={styles.navText}>POD</Text>
        </Pressable>
        <Pressable style={[styles.navItem, styles.navItemActive]} onPress={() => router.replace("/delivery/handover")}>
          <Text style={[styles.navText, styles.navTextActive]}>Handover</Text>
        </Pressable>
      </View>
    </View>
  );
}

function createStyles(palette: ReturnType<typeof getPalette>) {
  return StyleSheet.create({
    screen: { flex: 1, backgroundColor: palette.canvas },
    container: { flex: 1 },
    content: { padding: spacing.pageGutterMobile, gap: spacing.s3, paddingTop: spacing.s10, paddingBottom: spacing.s6 },
    center: { flex: 1, backgroundColor: palette.canvas, alignItems: "center", justifyContent: "center", gap: spacing.s3 },
    statusBar: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
    statusDotRow: { flexDirection: "row", alignItems: "center", gap: spacing.s1_5 },
    statusDot: { width: 8, height: 8, borderRadius: radii.pill },
    dotOnline: { backgroundColor: palette.success },
    dotWarning: { backgroundColor: palette.warning },
    statusText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    eyebrow: { color: palette.primary, fontSize: typography.caption, fontWeight: "700", letterSpacing: 0.8 },
    headerRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: spacing.s1 },
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary },
    backBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    backBtnText: { color: palette.primary, fontWeight: "600", fontSize: typography.body },
    kpiRow: { flexDirection: "row", gap: spacing.s3 },
    kpiCard: { flex: 1, backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s1 },
    kpiValue: { fontSize: typography.h2, fontWeight: "700", color: palette.textPrimary, fontVariant: ["tabular-nums"] },
    sectionTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    card: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s2 },
    cardLabel: { fontSize: typography.caption, color: palette.textMuted, fontWeight: "700" },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
    badgeInfo: { backgroundColor: palette.infoContainer, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeInfoText: { fontSize: typography.caption, fontWeight: "700", color: palette.onInfoContainer },
    price: { fontSize: typography.bodyLg, fontWeight: "700", color: palette.primary, fontVariant: ["tabular-nums"] },
    label: { fontSize: typography.labelMd, fontWeight: "600", color: palette.textPrimary },
    input: { minHeight: spacing.touchTargetMin, borderWidth: 1, borderColor: palette.borderStrong, borderRadius: radii.control, paddingHorizontal: spacing.s3, fontSize: typography.bodyLg, color: palette.textPrimary, backgroundColor: palette.card },
    monoInput: { fontFamily: MONO_FONT, fontSize: typography.monoSm },
    primaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primary, borderRadius: radii.control, alignItems: "center", justifyContent: "center", marginTop: spacing.s2 },
    primaryBtnText: { color: palette.onPrimary, fontWeight: "600", fontSize: typography.body },
    disabled: { opacity: 0.7 },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    noticeBox: { backgroundColor: palette.successContainer, borderRadius: radii.control, padding: spacing.s3 },
    noticeText: { color: palette.onSuccessContainer, fontSize: typography.body, fontWeight: "500" },
    offlineBox: { backgroundColor: palette.warningContainer, borderRadius: radii.control, padding: spacing.s3, gap: spacing.s2 },
    offlineText: { color: palette.onWarningContainer, fontSize: typography.body, fontWeight: "500" },
    retryWarningBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.warning, borderRadius: radii.control, alignItems: "center", justifyContent: "center" },
    retryWarningText: { color: palette.textInverse, fontWeight: "600" },
    errorBox: { backgroundColor: palette.dangerContainer, borderRadius: radii.control, padding: spacing.s3, gap: spacing.s2 },
    errorText: { color: palette.onDangerContainer, fontSize: typography.body },
    retryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.danger, borderRadius: radii.control, alignItems: "center", justifyContent: "center" },
    retryText: { color: palette.textInverse, fontWeight: "600" },
    bottomNav: { flexDirection: "row", backgroundColor: palette.card, borderTopWidth: 1, borderTopColor: palette.border, paddingHorizontal: spacing.s2, paddingVertical: spacing.s2, gap: spacing.s1 },
    navItem: { flex: 1, minHeight: spacing.touchTargetMin, borderRadius: radii.control, alignItems: "center", justifyContent: "center" },
    navItemActive: { backgroundColor: palette.primaryContainer },
    navText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    navTextActive: { color: palette.onPrimaryContainer, fontWeight: "700" },
  });
}
