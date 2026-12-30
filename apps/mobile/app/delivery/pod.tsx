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
import { useLocalSearchParams, useRouter } from "expo-router";
import {
  fetchRiderDashboard,
  getMobileSession,
  MobileApiError,
  recordStopVerification,
  submitStopPod,
  type DeliveryStopItem,
} from "../../src/lib/api";
import {
  brandColors,
  getPalette,
  radii,
  spacing,
  typography,
} from "../../src/theme/tokens";

const MONO_FONT = Platform.OS === "ios" ? "Menlo" : "monospace";

type RecipientRole = "OWNER" | "STAFF" | "OTHER";
type CollectionMethod = "CASH" | "UPI" | "CHEQUE";
type EvidenceMode = "CARTON_PHOTO" | "SHOP_STAMP";

export default function DeliveryPodScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const { stopId: paramStopId } = useLocalSearchParams<{ stopId?: string }>();
  const session = getMobileSession();

  const [stops, setStops] = useState<DeliveryStopItem[]>([]);
  const [selectedStopId, setSelectedStopId] = useState<string>(paramStopId ?? "");
  const [loading, setLoading] = useState(true);
  const [offline, setOffline] = useState(false);

  const [recipientName, setRecipientName] = useState("");
  const [recipientRole, setRecipientRole] = useState<RecipientRole>("OWNER");
  const [discrepancyNote, setDiscrepancyNote] = useState("");
  const [verified, setVerified] = useState(false);

  const [evidenceMode, setEvidenceMode] = useState<EvidenceMode>("CARTON_PHOTO");
  const [photoFileId, setPhotoFileId] = useState("");
  const [evidenceSha256, setEvidenceSha256] = useState("");
  const [collectionAmount, setCollectionAmount] = useState("");
  const [collectionMethod, setCollectionMethod] = useState<CollectionMethod>("CASH");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const loadStops = useCallback(async () => {
    if (!session) {
      router.replace("/login");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetchRiderDashboard(session.accessToken);
      const list = res.currentTrip?.stops ?? [];
      setStops(list);
      setOffline(false);
      if (!paramStopId && list.length > 0) {
        const next =
          list.find((s) => s.status !== "COMPLETED" && s.status !== "DELIVERED" && s.status !== "FAILED") ??
          list[0];
        setSelectedStopId(next.id);
      }
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load stop details.");
      }
    } finally {
      setLoading(false);
    }
  }, [paramStopId, router, session]);

  useEffect(() => {
    if (paramStopId) setSelectedStopId(paramStopId);
  }, [paramStopId]);

  useEffect(() => {
    void loadStops();
  }, [loadStops]);

  const activeStop = stops.find((s) => s.id === selectedStopId);

  async function handleVerify() {
    if (!session) {
      router.replace("/login");
      return;
    }
    if (!selectedStopId || !recipientName.trim()) {
      setError("Stop selection and recipient name are required.");
      return;
    }
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      await recordStopVerification(
        {
          stopId: selectedStopId,
          recipientName: recipientName.trim(),
          recipientRole,
          itemsVerified: true,
          ...(discrepancyNote.trim() ? { discrepancyNote: discrepancyNote.trim() } : {}),
        },
        session.accessToken
      );
      setOffline(false);
      setVerified(true);
      setSuccess("Recipient verification recorded. Now submit POD photo evidence.");
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to record verification.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleSubmitPod() {
    if (!session) {
      router.replace("/login");
      return;
    }
    if (!selectedStopId || !photoFileId.trim() || !evidenceSha256.trim()) {
      setError("Uploaded POD photo file ID and SHA-256 hash are required.");
      return;
    }
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      await submitStopPod(
        {
          stopId: selectedStopId,
          photoFileId: photoFileId.trim(),
          otpVerified: false,
          evidenceSha256: evidenceSha256.trim(),
          ...(collectionAmount.trim()
            ? { collectionAmount: collectionAmount.trim(), collectionMethod }
            : {}),
        },
        session.accessToken
      );
      setOffline(false);
      setSuccess("Proof of Delivery submitted! Stop completed.");
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to submit POD.");
      }
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={brandColors.emerald} />
        <Text style={styles.mutedText}>Loading POD verification...</Text>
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
              {offline ? "Offline · Queued" : "Online · Sync OK"}
            </Text>
          </View>
          <Text style={styles.eyebrow}>DEL-22 / DEL-23 · POD</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.title}>Verify &amp; Submit POD</Text>
            {activeStop ? (
              <Text style={styles.monoSub}>
                Stop #{activeStop.sequence} · {activeStop.order?.orderNumber ?? activeStop.id.slice(0, 8)}
                {activeStop.order?.grandTotal ? ` · ₹${activeStop.order.grandTotal}` : ""}
              </Text>
            ) : null}
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.push("/delivery/trip")}>
            <Text style={styles.backBtnText}>Trip</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — POD submission requires connectivity to upload and verify evidence.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void loadStops()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {success ? (
          <View style={styles.successBox}>
            <Text style={styles.successText}>{success}</Text>
          </View>
        ) : null}

        {error ? (
          <View style={styles.errorBox}>
            <Text style={styles.errorText}>{error}</Text>
          </View>
        ) : null}

        {!selectedStopId && stops.length === 0 ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>No Active Stop Selected</Text>
            <Text style={styles.mutedText}>
              Open an active trip and select a stop to verify recipient and capture POD evidence.
            </Text>
            <Pressable style={styles.primaryBtn} onPress={() => router.push("/delivery/trip")}>
              <Text style={styles.primaryBtnText}>Go to Trip Stops</Text>
            </Pressable>
          </View>
        ) : (
          <>
            {stops.length > 1 ? (
              <View style={styles.card}>
                <Text style={styles.label}>Select Stop</Text>
                <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                  <View style={styles.chipRow}>
                    {stops.map((s) => (
                      <Pressable
                        key={s.id}
                        style={[styles.chip, selectedStopId === s.id && styles.chipActive]}
                        onPress={() => {
                          setSelectedStopId(s.id);
                          setVerified(false);
                        }}
                      >
                        <Text
                          style={[
                            styles.chipText,
                            selectedStopId === s.id && styles.chipTextActive,
                          ]}
                        >
                          #{s.sequence} {s.order?.orderNumber ?? s.id.slice(0, 6)}
                        </Text>
                      </Pressable>
                    ))}
                  </View>
                </ScrollView>
              </View>
            ) : null}

            <View style={styles.card}>
              <View style={styles.metaRow}>
                <Text style={styles.cardTitle}>1. Recipient Verification</Text>
                <View style={verified ? styles.badgeSuccess : styles.badgeNeutral}>
                  <Text style={verified ? styles.badgeSuccessText : styles.badgeNeutralText}>
                    {verified ? "Verified" : "Pending"}
                  </Text>
                </View>
              </View>

              <Text style={styles.label}>Recipient Name</Text>
              <TextInput
                style={styles.input}
                value={recipientName}
                onChangeText={setRecipientName}
                placeholder="e.g. Ramesh Dutta"
                placeholderTextColor={palette.textMuted}
                editable={!busy}
              />

              <Text style={styles.label}>Recipient Role</Text>
              <View style={styles.chipRow}>
                {(["OWNER", "STAFF", "OTHER"] as RecipientRole[]).map((role) => (
                  <Pressable
                    key={role}
                    style={[styles.chip, recipientRole === role && styles.chipActive]}
                    onPress={() => setRecipientRole(role)}
                  >
                    <Text style={[styles.chipText, recipientRole === role && styles.chipTextActive]}>
                      {role}
                    </Text>
                  </Pressable>
                ))}
              </View>

              <Text style={styles.label}>Discrepancy Note (Optional)</Text>
              <TextInput
                style={styles.input}
                value={discrepancyNote}
                onChangeText={setDiscrepancyNote}
                placeholder="Note any short/damaged items"
                placeholderTextColor={palette.textMuted}
                editable={!busy}
              />

              <Pressable
                style={[styles.secondaryBtn, busy && styles.disabled]}
                disabled={busy}
                onPress={() => void handleVerify()}
              >
                <Text style={styles.secondaryBtnText}>
                  {verified ? "Verification Recorded" : "Record Recipient Verification"}
                </Text>
              </Pressable>
            </View>

            <View style={styles.card}>
              <Text style={styles.cardTitle}>2. POD Capture &amp; Collection</Text>
              <View style={styles.chipRow}>
                {(
                  [
                    { key: "CARTON_PHOTO", label: "Carton Photo" },
                    { key: "SHOP_STAMP", label: "Shop Stamp" },
                  ] as const
                ).map((mode) => (
                  <Pressable
                    key={mode.key}
                    style={[
                      styles.chip,
                      { flex: 1, alignItems: "center" },
                      evidenceMode === mode.key && styles.chipActive,
                    ]}
                    onPress={() => setEvidenceMode(mode.key)}
                  >
                    <Text
                      style={[
                        styles.chipText,
                        evidenceMode === mode.key && styles.chipTextActive,
                      ]}
                    >
                      {mode.label}
                    </Text>
                  </Pressable>
                ))}
              </View>

              <Text style={styles.label}>POD Photo File ID (/v1/files)</Text>
              <TextInput
                style={[styles.input, styles.monoInput]}
                value={photoFileId}
                onChangeText={setPhotoFileId}
                placeholder="UUID from file upload"
                placeholderTextColor={palette.textMuted}
                editable={!busy}
              />

              <Text style={styles.label}>Evidence SHA-256</Text>
              <TextInput
                style={[styles.input, styles.monoInput]}
                value={evidenceSha256}
                onChangeText={setEvidenceSha256}
                placeholder="64-char hex digest"
                placeholderTextColor={palette.textMuted}
                editable={!busy}
              />

              <Text style={styles.label}>Collection Amount ₹ (Optional)</Text>
              <TextInput
                style={styles.input}
                value={collectionAmount}
                onChangeText={setCollectionAmount}
                placeholder="e.g. 2450.00"
                placeholderTextColor={palette.textMuted}
                keyboardType="decimal-pad"
                editable={!busy}
              />

              <View style={styles.chipRow}>
                {(["CASH", "UPI", "CHEQUE"] as CollectionMethod[]).map((method) => (
                  <Pressable
                    key={method}
                    style={[styles.chip, collectionMethod === method && styles.chipActive]}
                    onPress={() => setCollectionMethod(method)}
                  >
                    <Text
                      style={[
                        styles.chipText,
                        collectionMethod === method && styles.chipTextActive,
                      ]}
                    >
                      {method}
                    </Text>
                  </Pressable>
                ))}
              </View>

              <Pressable
                style={[styles.primaryBtn, busy && styles.disabled]}
                disabled={busy}
                onPress={() => void handleSubmitPod()}
              >
                <Text style={styles.primaryBtnText}>
                  {busy ? "Submitting..." : "Submit POD & Complete Stop"}
                </Text>
              </Pressable>
            </View>
          </>
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        <Pressable style={styles.navItem} onPress={() => router.replace("/delivery")}>
          <Text style={styles.navText}>Home</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/trip")}>
          <Text style={styles.navText}>Trip</Text>
        </Pressable>
        <Pressable style={[styles.navItem, styles.navItemActive]} onPress={() => router.replace("/delivery/pod")}>
          <Text style={[styles.navText, styles.navTextActive]}>POD</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/handover")}>
          <Text style={styles.navText}>Handover</Text>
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
    headerRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary },
    monoSub: { fontSize: typography.monoSm, color: palette.textMuted, fontFamily: MONO_FONT, marginTop: spacing.s1 },
    backBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    backBtnText: { color: palette.primary, fontWeight: "600", fontSize: typography.body },
    card: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s2 },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    badgeSuccess: { backgroundColor: palette.successContainer, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccessText: { fontSize: typography.caption, fontWeight: "700", color: palette.onSuccessContainer },
    badgeNeutral: { backgroundColor: palette.subtle, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeNeutralText: { fontSize: typography.caption, fontWeight: "700", color: palette.textSecondary },
    label: { fontSize: typography.labelMd, fontWeight: "600", color: palette.textPrimary },
    input: { minHeight: spacing.touchTargetMin, borderWidth: 1, borderColor: palette.borderStrong, borderRadius: radii.control, paddingHorizontal: spacing.s3, fontSize: typography.body, color: palette.textPrimary, backgroundColor: palette.card },
    monoInput: { fontFamily: MONO_FONT, fontSize: typography.monoSm },
    chipRow: { flexDirection: "row", gap: spacing.s2, marginVertical: spacing.s1 },
    chip: { minHeight: spacing.touchTargetMin, paddingHorizontal: spacing.s3, borderRadius: radii.control, borderWidth: 1, borderColor: palette.borderStrong, justifyContent: "center" },
    chipActive: { backgroundColor: palette.primaryContainer, borderColor: palette.primary },
    chipText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    chipTextActive: { color: palette.onPrimaryContainer },
    secondaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primaryContainer, borderRadius: radii.control, alignItems: "center", justifyContent: "center", marginTop: spacing.s2 },
    secondaryBtnText: { color: palette.onPrimaryContainer, fontWeight: "600", fontSize: typography.body },
    primaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primary, borderRadius: radii.control, alignItems: "center", justifyContent: "center", marginTop: spacing.s2 },
    primaryBtnText: { color: palette.onPrimary, fontWeight: "600", fontSize: typography.bodyLg },
    disabled: { opacity: 0.6 },
    successBox: { backgroundColor: palette.successContainer, borderRadius: radii.control, padding: spacing.s3 },
    successText: { color: palette.onSuccessContainer, fontSize: typography.body, fontWeight: "600" },
    offlineBox: { backgroundColor: palette.warningContainer, borderRadius: radii.control, padding: spacing.s3, gap: spacing.s2 },
    offlineText: { color: palette.onWarningContainer, fontSize: typography.body, fontWeight: "500" },
    retryWarningBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.warning, borderRadius: radii.control, alignItems: "center", justifyContent: "center" },
    retryWarningText: { color: palette.textInverse, fontWeight: "600" },
    errorBox: { backgroundColor: palette.dangerContainer, borderRadius: radii.control, padding: spacing.s3 },
    errorText: { color: palette.onDangerContainer, fontSize: typography.body },
    bottomNav: { flexDirection: "row", backgroundColor: palette.card, borderTopWidth: 1, borderTopColor: palette.border, paddingHorizontal: spacing.s2, paddingVertical: spacing.s2, gap: spacing.s1 },
    navItem: { flex: 1, minHeight: spacing.touchTargetMin, borderRadius: radii.control, alignItems: "center", justifyContent: "center" },
    navItemActive: { backgroundColor: palette.primaryContainer },
    navText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    navTextActive: { color: palette.onPrimaryContainer, fontWeight: "700" },
  });
}
