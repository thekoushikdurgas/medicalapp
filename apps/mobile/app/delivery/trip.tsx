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
  fetchRiderDashboard,
  getMobileSession,
  markStopFailed,
  MobileApiError,
  recordTripMilestone,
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

function formatAddress(snapshot?: Record<string, unknown> | null): string | null {
  if (!snapshot) return null;
  const parts = [snapshot.shopName, snapshot.addressLine1, snapshot.city]
    .filter((v): v is string => typeof v === "string" && v.trim().length > 0);
  return parts.length > 0 ? parts.join(" · ") : null;
}

export default function DeliveryTripScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [data, setData] = useState<RiderDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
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
      const res = await fetchRiderDashboard(session.accessToken);
      setData(res);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load trip stops.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleMilestone(
    milestoneType: "TRIP_STARTED" | "ARRIVED" | "TRIP_COMPLETED",
    stopId?: string
  ) {
    if (!session || !data?.currentTrip) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await recordTripMilestone(data.currentTrip.id, milestoneType, session.accessToken, stopId);
      setOffline(false);
      setNotice(`Recorded ${milestoneType}.`);
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to record milestone.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleFailStop(stopId: string) {
    if (!session) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await markStopFailed(stopId, "Recipient unavailable at stop", session.accessToken);
      setOffline(false);
      setNotice("Stop marked failed; return to warehouse queued.");
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to mark stop failed.");
      }
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={brandColors.emerald} />
        <Text style={styles.mutedText}>Loading active trip &amp; route...</Text>
      </View>
    );
  }

  const trip = data?.currentTrip;
  const stops = trip?.stops ?? [];
  const remainingStops = stops.filter(
    (s) => s.status !== "COMPLETED" && s.status !== "DELIVERED" && s.status !== "FAILED"
  ).length;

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
          <Text style={styles.eyebrow}>DEL-06 / DEL-15 · ROUTE</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.title}>{trip?.tripNumber ?? "No Active Trip"}</Text>
            {trip ? (
              <Text style={styles.monoSub}>
                {trip.plannedDate} · {remainingStops} of {stops.length} stops remaining
              </Text>
            ) : null}
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.replace("/delivery")}>
            <Text style={styles.backBtnText}>Dashboard</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — reconnect to sync stop arrivals or milestones.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void load()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {notice ? (
          <View style={styles.successBox}>
            <Text style={styles.successText}>{notice}</Text>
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

        {!trip ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>No Active Trip Assigned</Text>
            <Text style={styles.mutedText}>
              Return to the Courier Dashboard to accept a pending trip offer or go On Duty.
            </Text>
            <Pressable style={styles.primaryBtn} onPress={() => router.replace("/delivery")}>
              <Text style={styles.primaryBtnText}>Back to Courier Dashboard</Text>
            </Pressable>
          </View>
        ) : (
          <>
            <View style={styles.card}>
              <View style={styles.metaRow}>
                <Text style={styles.cardLabel}>TRIP CONTROLS</Text>
                <View style={styles.badgeInfo}>
                  <Text style={styles.badgeInfoText}>{trip.status}</Text>
                </View>
              </View>
              <View style={styles.row}>
                <Pressable
                  style={[styles.primaryBtn, { flex: 1 }, busy && styles.disabled]}
                  disabled={busy}
                  onPress={() => void handleMilestone("TRIP_STARTED")}
                >
                  <Text style={styles.primaryBtnText}>Start Trip</Text>
                </Pressable>
                <Pressable
                  style={[styles.secondaryBtn, { flex: 1 }, busy && styles.disabled]}
                  disabled={busy}
                  onPress={() => void handleMilestone("TRIP_COMPLETED")}
                >
                  <Text style={styles.secondaryBtnText}>Complete Trip</Text>
                </Pressable>
              </View>
            </View>

            <View style={styles.sectionHeader}>
              <Text style={styles.sectionTitle}>Stop Sequence ({stops.length})</Text>
              <Text style={styles.mutedText}>{remainingStops} Remaining</Text>
            </View>

            {stops.length === 0 ? (
              <View style={styles.card}>
                <Text style={styles.mutedText}>No stops scheduled on this trip yet.</Text>
              </View>
            ) : (
              stops.map((stop, idx) => {
                const isDone = stop.status === "COMPLETED" || stop.status === "DELIVERED";
                const isFailed = stop.status === "FAILED";
                const isActive = !isDone && !isFailed && idx === stops.findIndex((s) => s.status !== "COMPLETED" && s.status !== "DELIVERED" && s.status !== "FAILED");
                const address = formatAddress(stop.addressSnapshot);
                const isCod = stop.order?.paymentMode === "PAY_ON_DELIVERY";

                return (
                  <View key={stop.id} style={isActive ? styles.activeStopCard : styles.card}>
                    <View style={styles.metaRow}>
                      <Text style={styles.sku}>
                        STOP #{stop.sequence} · {stop.status}
                      </Text>
                      {stop.order?.paymentMode ? (
                        <View style={isCod ? styles.badgeWarning : styles.badgeInfo}>
                          <Text style={isCod ? styles.badgeWarningText : styles.badgeInfoText}>
                            {isCod ? "Collect COD" : stop.order.paymentMode}
                          </Text>
                        </View>
                      ) : null}
                    </View>
                    <Text style={styles.cardTitle}>
                      Order {stop.order?.orderNumber ?? stop.id.slice(0, 8)}
                    </Text>
                    {address ? <Text style={styles.mutedText}>{address}</Text> : null}
                    {stop.order?.grandTotal ? (
                      <Text style={styles.price}>Amount: ₹{stop.order.grandTotal}</Text>
                    ) : null}
                    <View style={styles.row}>
                      <Pressable
                        style={[styles.secondaryBtn, { flex: 1 }, busy && styles.disabled]}
                        disabled={busy}
                        onPress={() => void handleMilestone("ARRIVED", stop.id)}
                      >
                        <Text style={styles.secondaryBtnText}>Arrived</Text>
                      </Pressable>
                      <Pressable
                        style={[styles.primaryBtn, { flex: 1 }, busy && styles.disabled]}
                        disabled={busy}
                        onPress={() =>
                          router.push({ pathname: "/delivery/pod", params: { stopId: stop.id } })
                        }
                      >
                        <Text style={styles.primaryBtnText}>Verify &amp; POD</Text>
                      </Pressable>
                      <Pressable
                        style={[styles.dangerBtn, { flex: 1 }, busy && styles.disabled]}
                        disabled={busy}
                        onPress={() => void handleFailStop(stop.id)}
                      >
                        <Text style={styles.dangerBtnText}>Failed</Text>
                      </Pressable>
                    </View>
                  </View>
                );
              })
            )}
          </>
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        <Pressable style={styles.navItem} onPress={() => router.replace("/delivery")}>
          <Text style={styles.navText}>Home</Text>
        </Pressable>
        <Pressable style={[styles.navItem, styles.navItemActive]} onPress={() => router.replace("/delivery/trip")}>
          <Text style={[styles.navText, styles.navTextActive]}>Trip</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/pod")}>
          <Text style={styles.navText}>POD</Text>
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
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary, fontFamily: MONO_FONT },
    monoSub: { fontSize: typography.monoSm, color: palette.textMuted, fontFamily: MONO_FONT, marginTop: spacing.s1 },
    backBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    backBtnText: { color: palette.primary, fontWeight: "600", fontSize: typography.body },
    sectionHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginTop: spacing.s1 },
    sectionTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    card: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s2 },
    activeStopCard: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 2, borderColor: palette.borderSelected, padding: spacing.compactCardPadding, gap: spacing.s2 },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    cardLabel: { fontSize: typography.caption, color: palette.textMuted, fontWeight: "600" },
    sku: { fontSize: typography.caption, color: palette.textMuted, fontWeight: "600", fontFamily: MONO_FONT },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    price: { fontSize: typography.body, fontWeight: "700", color: palette.primary, fontVariant: ["tabular-nums"] },
    badgeInfo: { backgroundColor: palette.infoContainer, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeInfoText: { fontSize: typography.caption, fontWeight: "700", color: palette.onInfoContainer },
    badgeWarning: { backgroundColor: palette.warningContainer, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeWarningText: { fontSize: typography.caption, fontWeight: "700", color: palette.onWarningContainer },
    row: { flexDirection: "row", gap: spacing.s2, marginTop: spacing.s1 },
    primaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primary, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s2 },
    primaryBtnText: { color: palette.onPrimary, fontWeight: "600", fontSize: typography.body },
    secondaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primaryContainer, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s2 },
    secondaryBtnText: { color: palette.onPrimaryContainer, fontWeight: "600", fontSize: typography.body },
    dangerBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.dangerContainer, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s2 },
    dangerBtnText: { color: palette.onDangerContainer, fontWeight: "600", fontSize: typography.body },
    disabled: { opacity: 0.6 },
    successBox: { backgroundColor: palette.successContainer, borderRadius: radii.control, padding: spacing.s3 },
    successText: { color: palette.onSuccessContainer, fontSize: typography.body, fontWeight: "600" },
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
