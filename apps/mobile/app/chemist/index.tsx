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
  fetchChemistCatalogue,
  getMobileSession,
  MobileApiError,
  setCartItemQty,
  setMobileSession,
  type ChemistProductItem,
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

export default function ChemistHomeScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [products, setProducts] = useState<ChemistProductItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [addingId, setAddingId] = useState<string | null>(null);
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
      const list = await fetchChemistCatalogue(session.accessToken);
      setProducts(list);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load wholesale catalogue.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleAddToCart(item: ChemistProductItem) {
    if (!session) return;
    setAddingId(item.id);
    setError(null);
    setNotice(null);
    try {
      await setCartItemQty(item.id, 1, session.accessToken);
      setOffline(false);
      setNotice(`Added ${item.name} to cart.`);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to add item to cart.");
      }
    } finally {
      setAddingId(null);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={palette.primary} />
        <Text style={styles.mutedText}>Loading wholesale catalogue...</Text>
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
          <Text style={styles.eyebrow}>RS-01 · RETAIL CHEMIST</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>{session?.user.displayName ?? "Chemist"}</Text>
            {session?.user.id ? (
              <Text style={styles.monoSub}>SHOP · {session.user.id.slice(0, 8)}</Text>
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
              Offline mode — network unavailable. Reconnect to refresh catalogue or update cart.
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

        {products.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>No Medicines Available</Text>
            <Text style={styles.mutedText}>
              Wholesale catalogue items will appear here once published by your distributor.
            </Text>
          </View>
        ) : (
          products.map((item) => {
            const inStock = (item.available ?? 0) > 0;
            return (
              <View key={item.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.sku}>{item.sku}</Text>
                  <View style={[styles.badge, inStock ? styles.badgeSuccess : styles.badgeDanger]}>
                    <Text
                      style={[
                        styles.badgeText,
                        inStock ? styles.badgeSuccessText : styles.badgeDangerText,
                      ]}
                    >
                      {inStock ? `In Stock (${item.available})` : "Out of Stock"}
                    </Text>
                  </View>
                </View>
                <Text style={styles.cardTitle}>{item.name}</Text>
                {item.genericName ? <Text style={styles.mutedText}>{item.genericName}</Text> : null}
                <View style={styles.metaRow}>
                  <Text style={styles.price}>
                    {item.currentTradePrice ? `₹${item.currentTradePrice}` : "Trade Rate Pending"}
                  </Text>
                </View>
                {inStock ? (
                  <Pressable
                    style={[styles.addBtn, addingId === item.id && styles.disabled]}
                    disabled={addingId === item.id}
                    onPress={() => void handleAddToCart(item)}
                  >
                    <Text style={styles.addBtnText}>
                      {addingId === item.id ? "Adding..." : "Add to Cart"}
                    </Text>
                  </Pressable>
                ) : null}
              </View>
            );
          })
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "index";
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
      marginTop: spacing.s1,
    },
    signOutBtn: { minHeight: spacing.touchTargetMin, justifyContent: "center", paddingHorizontal: spacing.s3 },
    signOutText: { color: palette.danger, fontWeight: "600", fontSize: typography.body },
    card: {
      backgroundColor: palette.card,
      borderRadius: radii.card,
      borderWidth: 1,
      borderColor: palette.border,
      padding: spacing.compactCardPadding,
      gap: spacing.s1_5,
    },
    sku: {
      fontSize: typography.monoSm,
      color: palette.textMuted,
      fontWeight: "600",
      fontFamily: MONO_FONT,
    },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    price: {
      fontSize: typography.bodyLg,
      fontWeight: "700",
      color: palette.primary,
      fontVariant: ["tabular-nums"],
    },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeDanger: { backgroundColor: palette.dangerContainer },
    badgeDangerText: { color: palette.onDangerContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700", fontVariant: ["tabular-nums"] },
    addBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.primaryContainer,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s2,
    },
    addBtnText: { color: palette.onPrimaryContainer, fontWeight: "600", fontSize: typography.body },
    disabled: { opacity: 0.6 },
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
