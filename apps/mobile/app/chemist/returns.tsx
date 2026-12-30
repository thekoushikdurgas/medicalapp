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
  createChemistSalesReturn,
  fetchChemistLedgerAndInvoices,
  fetchChemistReturnRequests,
  getMobileSession,
  MobileApiError,
  type ChemistInvoiceItem,
  type ReturnReasonCode,
  type SalesReturnRequestItem,
} from "../../src/lib/api";
import { getPalette, radii, spacing, typography } from "../../src/theme/tokens";

const MONO_FONT = Platform.OS === "ios" ? "Menlo" : "monospace";

const REASONS: ReturnReasonCode[] = [
  "DAMAGED",
  "EXPIRED",
  "WRONG_ITEM",
  "QUALITY",
  "SHORT_SHELF_LIFE",
  "OTHER",
];

const CHEMIST_TABS = [
  { key: "index", label: "Catalog", path: "/chemist" },
  { key: "cart", label: "Cart", path: "/chemist/cart" },
  { key: "orders", label: "Orders", path: "/chemist/orders" },
  { key: "ledger", label: "Ledger", path: "/chemist/ledger" },
  { key: "returns", label: "Returns", path: "/chemist/returns" },
  { key: "team", label: "Team", path: "/chemist/team" },
] as const;

export default function ChemistReturnsScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [returnsList, setReturnsList] = useState<SalesReturnRequestItem[]>([]);
  const [invoices, setInvoices] = useState<ChemistInvoiceItem[]>([]);
  const [selectedInvoiceId, setSelectedInvoiceId] = useState<string>("");
  const [selectedLineId, setSelectedLineId] = useState<string>("");
  const [quantity, setQuantity] = useState("1");
  const [reasonCode, setReasonCode] = useState<ReturnReasonCode>("DAMAGED");
  const [note, setNote] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [offline, setOffline] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!session) {
      router.replace("/login");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const [reqs, invData] = await Promise.all([
        fetchChemistReturnRequests(session.accessToken),
        fetchChemistLedgerAndInvoices(session.accessToken),
      ]);
      setReturnsList(reqs);
      setInvoices(invData.invoices);
      setOffline(false);
      if (invData.invoices.length > 0 && !selectedInvoiceId) {
        const firstInv = invData.invoices[0];
        setSelectedInvoiceId(firstInv.id);
        if (firstInv.lines.length > 0) {
          setSelectedLineId(firstInv.lines[0].id);
        }
      }
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load return requests.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, selectedInvoiceId, session]);

  useEffect(() => {
    void load();
  }, [load]);

  const activeInvoice = invoices.find((inv) => inv.id === selectedInvoiceId);

  async function handleSubmit() {
    if (!session) return;
    const qtyNum = Number.parseInt(quantity, 10);
    if (!selectedInvoiceId || !selectedLineId || !Number.isFinite(qtyNum) || qtyNum <= 0) {
      setError("Select an invoice, line item, and valid return quantity.");
      return;
    }
    const line = activeInvoice?.lines.find((l) => l.id === selectedLineId);
    setSubmitting(true);
    setError(null);
    setNotice(null);
    try {
      const created = await createChemistSalesReturn(
        {
          invoiceId: selectedInvoiceId,
          reasonCode,
          ...(note.trim() ? { note: note.trim() } : {}),
          items: [{ lineId: selectedLineId, quantity: qtyNum, batchId: line?.batchId }],
        },
        session.accessToken
      );
      setOffline(false);
      setNotice(`Return ${created.returnNumber} submitted (${created.status}).`);
      setNote("");
      setQuantity("1");
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to submit return request.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={palette.primary} />
        <Text style={styles.mutedText}>Loading sales returns...</Text>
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
          <Text style={styles.eyebrow}>RS-17 · SALES RETURNS</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>Return Requests</Text>
            <Text style={styles.monoSub}>{returnsList.length} REQUESTS</Text>
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.back()}>
            <Text style={styles.backBtnText}>Back</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to submit or refresh return requests.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void load()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {notice ? (
          <View style={styles.noticeBox}>
            <Text style={styles.noticeText}>{notice}</Text>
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

        <View style={styles.card}>
          <Text style={styles.sectionTitle}>Request Sales Return</Text>
          {invoices.length === 0 ? (
            <Text style={styles.mutedText}>No invoices available for return requests.</Text>
          ) : (
            <>
              <Text style={styles.label}>Select Invoice</Text>
              <View style={styles.chipRow}>
                {invoices.slice(0, 5).map((inv) => {
                  const selected = inv.id === selectedInvoiceId;
                  return (
                    <Pressable
                      key={inv.id}
                      style={[styles.chip, selected && styles.chipSelected]}
                      onPress={() => {
                        setSelectedInvoiceId(inv.id);
                        setSelectedLineId(inv.lines[0]?.id ?? "");
                      }}
                    >
                      <Text style={[styles.chipMonoText, selected && styles.chipTextSelected]}>
                        {inv.invoiceNumber}
                      </Text>
                    </Pressable>
                  );
                })}
              </View>

              {activeInvoice && activeInvoice.lines.length > 0 ? (
                <>
                  <Text style={styles.label}>Select Invoice Line</Text>
                  <View style={styles.chipRow}>
                    {activeInvoice.lines.map((line) => {
                      const selected = line.id === selectedLineId;
                      return (
                        <Pressable
                          key={line.id}
                          style={[styles.chip, selected && styles.chipSelected]}
                          onPress={() => setSelectedLineId(line.id)}
                        >
                          <Text style={[styles.chipText, selected && styles.chipTextSelected]}>
                            {line.description} (x{line.quantity})
                          </Text>
                        </Pressable>
                      );
                    })}
                  </View>
                </>
              ) : null}

              <Text style={styles.label}>Reason</Text>
              <View style={styles.chipRow}>
                {REASONS.map((r) => {
                  const selected = r === reasonCode;
                  return (
                    <Pressable
                      key={r}
                      style={[styles.chip, selected && styles.chipSelected]}
                      onPress={() => setReasonCode(r)}
                    >
                      <Text style={[styles.chipText, selected && styles.chipTextSelected]}>{r}</Text>
                    </Pressable>
                  );
                })}
              </View>

              <Text style={styles.label}>Return Quantity</Text>
              <TextInput
                style={[styles.input, styles.tabularInput]}
                value={quantity}
                onChangeText={setQuantity}
                keyboardType="numeric"
                placeholder="1"
                placeholderTextColor={palette.textMuted}
              />

              <Text style={styles.label}>Note (optional)</Text>
              <TextInput
                style={styles.input}
                value={note}
                onChangeText={setNote}
                placeholder="Batch damage or expiry details"
                placeholderTextColor={palette.textMuted}
              />

              <Pressable
                style={[styles.primaryBtn, submitting && styles.disabled]}
                disabled={submitting}
                onPress={() => void handleSubmit()}
              >
                <Text style={styles.primaryBtnText}>
                  {submitting ? "Submitting..." : "Submit Return Request"}
                </Text>
              </Pressable>
            </>
          )}
        </View>

        <Text style={styles.sectionTitle}>Submitted Returns ({returnsList.length})</Text>
        {returnsList.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.mutedText}>No sales returns requested yet.</Text>
          </View>
        ) : (
          returnsList.map((ret) => {
            const isApproved = ret.status === "APPROVED" || ret.status === "SETTLED";
            const isRejected = ret.status === "REJECTED";
            return (
              <View key={ret.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.monoTitle}>{ret.returnNumber}</Text>
                  <View
                    style={[
                      styles.badge,
                      isApproved
                        ? styles.badgeSuccess
                        : isRejected
                          ? styles.badgeDanger
                          : styles.badgeInfo,
                    ]}
                  >
                    <Text
                      style={[
                        styles.badgeText,
                        isApproved
                          ? styles.badgeSuccessText
                          : isRejected
                            ? styles.badgeDangerText
                            : styles.badgeInfoText,
                      ]}
                    >
                      {ret.status}
                    </Text>
                  </View>
                </View>
                <Text style={styles.monoMuted}>
                  Invoice: {ret.invoice?.invoiceNumber ?? ret.invoiceId} · {ret.reasonCode}
                </Text>
                <Text style={styles.tabularMuted}>
                  Items: {ret.items.length} · Eligible until{" "}
                  {new Date(ret.eligibleUntil).toLocaleDateString("en-IN")}
                </Text>
                {ret.note ? <Text style={styles.mutedText}>{ret.note}</Text> : null}
              </View>
            );
          })
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "returns";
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
    sectionTitle: {
      fontSize: typography.titleMd,
      fontWeight: "700",
      color: palette.textPrimary,
      fontVariant: ["tabular-nums"],
    },
    card: {
      backgroundColor: palette.card,
      borderRadius: radii.card,
      borderWidth: 1,
      borderColor: palette.border,
      padding: spacing.compactCardPadding,
      gap: spacing.s2,
    },
    monoTitle: {
      fontSize: typography.titleMd,
      fontWeight: "700",
      color: palette.textPrimary,
      fontFamily: MONO_FONT,
    },
    monoMuted: {
      fontSize: typography.monoSm,
      color: palette.textSecondary,
      fontFamily: MONO_FONT,
    },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeDanger: { backgroundColor: palette.dangerContainer },
    badgeDangerText: { color: palette.onDangerContainer },
    badgeInfo: { backgroundColor: palette.infoContainer },
    badgeInfoText: { color: palette.onInfoContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700" },
    label: { fontSize: typography.labelMd, fontWeight: "600", color: palette.textPrimary },
    chipRow: { flexDirection: "row", flexWrap: "wrap", gap: spacing.s2 },
    chip: {
      minHeight: spacing.touchTargetMin,
      paddingHorizontal: spacing.s3,
      borderRadius: radii.control,
      borderWidth: 1,
      borderColor: palette.borderStrong,
      backgroundColor: palette.subtle,
      justifyContent: "center",
    },
    chipSelected: { backgroundColor: palette.selected, borderColor: palette.borderSelected },
    chipText: {
      fontSize: typography.caption,
      fontWeight: "600",
      color: palette.textSecondary,
      fontVariant: ["tabular-nums"],
    },
    chipMonoText: {
      fontSize: typography.monoSm,
      fontWeight: "600",
      color: palette.textSecondary,
      fontFamily: MONO_FONT,
    },
    chipTextSelected: { color: palette.onPrimaryContainer },
    input: {
      minHeight: spacing.touchTargetMin,
      borderWidth: 1,
      borderColor: palette.borderStrong,
      borderRadius: radii.control,
      paddingHorizontal: spacing.s3,
      fontSize: typography.bodyLg,
      color: palette.textPrimary,
      backgroundColor: palette.card,
    },
    tabularInput: { fontVariant: ["tabular-nums"] },
    primaryBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.primary,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s2,
    },
    primaryBtnText: { color: palette.onPrimary, fontWeight: "600", fontSize: typography.body },
    disabled: { opacity: 0.6 },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    tabularMuted: {
      fontSize: typography.body,
      color: palette.textSecondary,
      fontVariant: ["tabular-nums"],
    },
    noticeBox: { backgroundColor: palette.successContainer, borderRadius: radii.control, padding: spacing.s3 },
    noticeText: { color: palette.onSuccessContainer, fontSize: typography.body, fontWeight: "600" },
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
