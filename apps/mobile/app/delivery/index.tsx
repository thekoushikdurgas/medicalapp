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
  MobileApiError,
  respondToOffer,
  setMobileSession,
  toggleRiderDuty,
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

export default function DeliveryDashboardScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [data, setData] = useState<RiderDashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [togglingDuty, setTogglingDuty] = useState(false);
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
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to sync rider trips.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleDutyToggle() {
    if (!session || !data?.profile) return;
    const nextDuty = !data.profile.isOnDuty;
    setTogglingDuty(true);
    setError(null);
    setNotice(null);
    try {
      const updated = await toggleRiderDuty(nextDuty, session.accessToken);
      setOffline(false);
      setNotice(updated ? "You are now On Duty and ready for dispatch." : "You are now Off Duty.");
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to update duty status.");
      }
    } finally {
      setTogglingDuty(false);
    }
  }

  async function handleOffer(offerId: string, response: "ACCEPT" | "DECLINE") {
    if (!session) return;
    setTogglingDuty(true);
    setError(null);
    setNotice(null);
    try {
      const trip = await respondToOffer(offerId, response, session.accessToken);
      setOffline(false);
      setNotice(
        response === "ACCEPT"
          ? `Trip ${trip.tripNumber} accepted.`
          : `Offer #${offerId.slice(0, 8)} declined.`
      );
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Failed to respond to trip offer.");
      }
    } finally {
      setTogglingDuty(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={brandColors.emerald} />
        <Text style={styles.mutedText}>Syncing delivery workspace...</Text>
      </View>
    );
  }

  const stops = data?.currentTrip?.stops ?? [];
  const completedStops = stops.filter((s) => s.status === "COMPLETED" || s.status === "DELIVERED").length;
  const nextStop = stops.find((s) => s.status !== "COMPLETED" && s.status !== "DELIVERED" && s.status !== "FAILED") ?? stops[0];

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
          <Text style={styles.eyebrow}>DEL-04 · COURIER</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.title}>{session?.user.displayName ?? "Rider"}</Text>
            {data?.profile ? (
              <Text style={styles.monoSub}>
                {data.profile.vehicleType}
                {data.profile.vehicleNumber ? ` · ${data.profile.vehicleNumber}` : ""} · {data.profile.verificationStatus}
              </Text>
            ) : null}
          </View>
          <Pressable
            style={styles.signOutBtn}
            onPress={() => {
              setMobileSession(null);
              router.replace("/login");
            }}
          >
            <Text style={styles.signOutText}>Sign Out</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to sync trips or toggle duty.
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
              <Text style={styles.retryText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {data?.profile ? (
          <View style={styles.card}>
            <View style={styles.metaRow}>
              <View style={{ flex: 1 }}>
                <Text style={styles.cardLabel}>Duty Availability</Text>
                <Text style={styles.cardValue}>
                  {data.profile.isOnDuty ? "On Duty — Ready for Dispatch" : "Off Duty"}
                </Text>
              </View>
              <View
                style={[
                  styles.badge,
                  data.profile.isOnDuty ? styles.badgeSuccess : styles.badgeNeutral,
                ]}
              >
                <Text
                  style={[
                    styles.badgeText,
                    data.profile.isOnDuty ? styles.badgeSuccessText : styles.badgeNeutralText,
                  ]}
                >
                  {data.profile.isOnDuty ? "ON DUTY" : "OFF DUTY"}
                </Text>
              </View>
            </View>
            <Pressable
              style={[styles.primaryBtn, togglingDuty && styles.disabled]}
              onPress={() => void handleDutyToggle()}
              disabled={togglingDuty}
            >
              <Text style={styles.primaryBtnText}>
                {togglingDuty
                  ? "Updating..."
                  : data.profile.isOnDuty
                    ? "Go Off Duty"
                    : "Go On Duty"}
              </Text>
            </Pressable>
          </View>
        ) : null}

        {data?.offers && data.offers.length > 0 ? (
          <View style={styles.offerAlertCard}>
            <Text style={styles.offerAlertTitle}>
              Pending Trip Offers ({data.offers.length})
            </Text>
            {data.offers.map((offer) => (
              <View key={offer.id} style={styles.offerRow}>
                <Text style={styles.offerMeta}>
                  Offer #{offer.id.slice(0, 8)} · {offer.status}
                </Text>
                <View style={styles.row}>
                  <Pressable
                    style={[styles.primaryBtn, { flex: 1, marginTop: 0 }, togglingDuty && styles.disabled]}
                    disabled={togglingDuty}
                    onPress={() => void handleOffer(offer.id, "ACCEPT")}
                  >
                    <Text style={styles.primaryBtnText}>Accept</Text>
                  </Pressable>
                  <Pressable
                    style={[styles.outlineBtn, { flex: 1 }, togglingDuty && styles.disabled]}
                    disabled={togglingDuty}
                    onPress={() => void handleOffer(offer.id, "DECLINE")}
                  >
                    <Text style={styles.outlineBtnText}>Decline</Text>
                  </Pressable>
                </View>
              </View>
            ))}
          </View>
        ) : null}

        <View style={data?.currentTrip ? styles.activeTripCard : styles.card}>
          <View style={styles.metaRow}>
            <Text style={styles.cardLabel}>
              {data?.currentTrip ? "ACTIVE TRIP" : "ACTIVE TRIP"}
            </Text>
            {data?.currentTrip ? (
              <View style={styles.badgeInfo}>
                <Text style={styles.badgeInfoText}>{data.currentTrip.status}</Text>
              </View>
            ) : null}
          </View>

          {data?.currentTrip ? (
            <>
              <Text style={styles.tripNumber}>{data.currentTrip.tripNumber}</Text>
              <Text style={styles.mutedText}>
                Planned: {data.currentTrip.plannedDate} · {stops.length} Stops ({completedStops} done)
              </Text>
              {nextStop ? (
                <View style={styles.nextStopPreview}>
                  <Text style={styles.nextStopLabel}>
                    Next: Stop #{nextStop.sequence} · {nextStop.order?.orderNumber ?? nextStop.id.slice(0, 8)}
                  </Text>
                  {formatAddress(nextStop.addressSnapshot) ? (
                    <Text style={styles.mutedText}>{formatAddress(nextStop.addressSnapshot)}</Text>
                  ) : null}
                </View>
              ) : null}
              <View style={styles.row}>
                <Pressable
                  style={[styles.primaryBtn, { flex: 1, marginTop: 0 }]}
                  onPress={() => router.push("/delivery/trip")}
                >
                  <Text style={styles.primaryBtnText}>Open Trip &amp; Stops</Text>
                </Pressable>
                {nextStop ? (
                  <Pressable
                    style={[styles.secondaryBtn, { flex: 1 }]}
                    onPress={() =>
                      router.push({ pathname: "/delivery/pod", params: { stopId: nextStop.id } })
                    }
                  >
                    <Text style={styles.secondaryBtnText}>Stop POD</Text>
                  </Pressable>
                ) : null}
              </View>
            </>
          ) : (
            <View style={styles.emptyBox}>
              <Text style={styles.mutedText}>
                No active delivery trip assigned yet. Stay On Duty to receive dispatch offers.
              </Text>
            </View>
          )}
        </View>

        <View style={styles.kpiRow}>
          <View style={styles.kpiCard}>
            <Text style={styles.cardLabel}>Trip Stops</Text>
            <Text style={styles.kpiValue}>
              {completedStops} / {stops.length}
            </Text>
          </View>
          <View style={styles.kpiCard}>
            <Text style={styles.cardLabel}>Pending Offers</Text>
            <Text style={styles.kpiValue}>{data?.offers.length ?? 0}</Text>
          </View>
        </View>

        <View style={styles.card}>
          <View style={styles.metaRow}>
            <Text style={styles.cardTitle}>Cash &amp; Earnings</Text>
            <Pressable onPress={() => router.push("/delivery/handover")}>
              <Text style={styles.linkText}>Settle at Hub →</Text>
            </Pressable>
          </View>
          <View style={styles.kpiRow}>
            <View style={{ flex: 1 }}>
              <Text style={styles.cardLabel}>Total Accrued</Text>
              <Text style={styles.kpiValue}>₹{data?.totalAccrued ?? "0.00"}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.cardLabel}>Total Paid</Text>
              <Text style={styles.kpiValue}>₹{data?.totalPaid ?? "0.00"}</Text>
            </View>
          </View>
        </View>
      </ScrollView>

      <View style={styles.bottomNav}>
        <Pressable style={[styles.navItem, styles.navItemActive]} onPress={() => router.replace("/delivery")}>
          <Text style={[styles.navText, styles.navTextActive]}>Home</Text>
        </Pressable>
        <Pressable style={styles.navItem} onPress={() => router.push("/delivery/trip")}>
          <Text style={styles.navText}>Trip</Text>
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
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary },
    monoSub: { fontSize: typography.monoSm, color: palette.textMuted, fontFamily: MONO_FONT, marginTop: spacing.s1 },
    signOutBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    signOutText: { color: palette.danger, fontWeight: "600", fontSize: typography.body },
    card: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s2 },
    activeTripCard: { backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 2, borderColor: palette.borderSelected, padding: spacing.compactCardPadding, gap: spacing.s2 },
    offerAlertCard: { backgroundColor: palette.warningContainer, borderRadius: radii.card, borderWidth: 1, borderColor: palette.warning, padding: spacing.compactCardPadding, gap: spacing.s2 },
    offerAlertTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.onWarningContainer },
    offerRow: { paddingTop: spacing.s2, borderTopWidth: 1, borderTopColor: palette.border, gap: spacing.s2 },
    offerMeta: { fontSize: typography.body, fontWeight: "600", color: palette.onWarningContainer, fontFamily: MONO_FONT },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    cardLabel: { fontSize: typography.caption, color: palette.textMuted, fontWeight: "600" },
    cardTitle: { fontSize: typography.titleMd, color: palette.textPrimary, fontWeight: "700" },
    cardValue: { fontSize: typography.titleMd, color: palette.textPrimary, fontWeight: "700", marginTop: spacing.s1 },
    tripNumber: { fontSize: typography.h2, fontWeight: "700", color: palette.textPrimary, fontFamily: MONO_FONT },
    nextStopPreview: { backgroundColor: palette.subtle, borderRadius: radii.control, padding: spacing.s3, gap: spacing.s1 },
    nextStopLabel: { fontSize: typography.labelMd, fontWeight: "700", color: palette.textPrimary },
    emptyBox: { paddingVertical: spacing.s2 },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    linkText: { fontSize: typography.labelMd, fontWeight: "700", color: palette.primary },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeNeutral: { backgroundColor: palette.subtle },
    badgeNeutralText: { color: palette.textSecondary },
    badgeInfo: { backgroundColor: palette.infoContainer, paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeInfoText: { fontSize: typography.caption, fontWeight: "700", color: palette.onInfoContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700" },
    kpiRow: { flexDirection: "row", gap: spacing.s3 },
    kpiCard: { flex: 1, backgroundColor: palette.card, borderRadius: radii.card, borderWidth: 1, borderColor: palette.border, padding: spacing.compactCardPadding, gap: spacing.s1 },
    kpiValue: { fontSize: typography.h2, fontWeight: "700", color: palette.textPrimary, fontVariant: ["tabular-nums"] },
    row: { flexDirection: "row", gap: spacing.s2, marginTop: spacing.s1 },
    primaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primary, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s3, marginTop: spacing.s2 },
    primaryBtnText: { color: palette.onPrimary, fontSize: typography.body, fontWeight: "600" },
    secondaryBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.primaryContainer, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s3 },
    secondaryBtnText: { color: palette.onPrimaryContainer, fontSize: typography.body, fontWeight: "600" },
    outlineBtn: { minHeight: spacing.touchTargetMin, backgroundColor: palette.card, borderWidth: 1, borderColor: palette.borderStrong, borderRadius: radii.control, alignItems: "center", justifyContent: "center", paddingHorizontal: spacing.s3 },
    outlineBtnText: { color: palette.textPrimary, fontSize: typography.body, fontWeight: "600" },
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
