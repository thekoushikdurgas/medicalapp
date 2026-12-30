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
  fetchChemistOrders,
  getMobileSession,
  MobileApiError,
  type ChemistOrderItem,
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

export default function ChemistOrdersScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [orders, setOrders] = useState<ChemistOrderItem[]>([]);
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
      const list = await fetchChemistOrders(session.accessToken);
      setOrders(list);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load orders.");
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
        <Text style={styles.mutedText}>Loading your orders...</Text>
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
          <Text style={styles.eyebrow}>RS-15 · MY ORDERS</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>Order History</Text>
            <Text style={styles.monoSub}>{orders.length} ORDERS</Text>
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.back()}>
            <Text style={styles.backBtnText}>Back</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to refresh order status.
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

        {orders.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>No Orders Yet</Text>
            <Text style={styles.mutedText}>
              No wholesale orders placed yet. Browse the catalogue to start an order.
            </Text>
            <Pressable style={styles.secondaryBtn} onPress={() => router.push("/chemist")}>
              <Text style={styles.secondaryBtnText}>Browse Catalogue</Text>
            </Pressable>
          </View>
        ) : (
          orders.map((ord) => {
            const isDelivered = ord.status === "DELIVERED" || ord.status === "COMPLETED";
            const isCancelled = ord.status === "CANCELLED" || ord.status === "REJECTED";
            return (
              <View key={ord.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.orderNumber}>{ord.orderNumber}</Text>
                  <View
                    style={[
                      styles.badge,
                      isDelivered
                        ? styles.badgeSuccess
                        : isCancelled
                          ? styles.badgeDanger
                          : styles.badgeInfo,
                    ]}
                  >
                    <Text
                      style={[
                        styles.badgeText,
                        isDelivered
                          ? styles.badgeSuccessText
                          : isCancelled
                            ? styles.badgeDangerText
                            : styles.badgeInfoText,
                      ]}
                    >
                      {ord.status}
                    </Text>
                  </View>
                </View>
                <Text style={styles.price}>₹{ord.grandTotal}</Text>
                <Text style={styles.tabularMuted}>
                  {ord.paymentMode} · {new Date(ord.placedAt).toLocaleDateString("en-IN")}
                </Text>
              </View>
            );
          })
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "orders";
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
    card: {
      backgroundColor: palette.card,
      borderRadius: radii.card,
      borderWidth: 1,
      borderColor: palette.border,
      padding: spacing.compactCardPadding,
      gap: spacing.s1_5,
    },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    orderNumber: {
      fontSize: typography.titleMd,
      color: palette.textPrimary,
      fontWeight: "700",
      fontFamily: MONO_FONT,
    },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeDanger: { backgroundColor: palette.dangerContainer },
    badgeDangerText: { color: palette.onDangerContainer },
    badgeInfo: { backgroundColor: palette.infoContainer },
    badgeInfoText: { color: palette.onInfoContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700" },
    price: {
      fontSize: typography.bodyLg,
      fontWeight: "700",
      color: palette.primary,
      marginTop: spacing.s1,
      fontVariant: ["tabular-nums"],
    },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    tabularMuted: {
      fontSize: typography.body,
      color: palette.textSecondary,
      fontVariant: ["tabular-nums"],
    },
    secondaryBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.primaryContainer,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s2,
    },
    secondaryBtnText: { color: palette.onPrimaryContainer, fontWeight: "600", fontSize: typography.body },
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
