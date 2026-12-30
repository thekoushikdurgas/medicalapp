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
  fetchChemistCart,
  getMobileSession,
  MobileApiError,
  placeChemistOrder,
  quoteChemistOrder,
  setCartItemQty,
  type ChemistCartData,
  type ChemistQuoteData,
} from "../../src/lib/api";
import { getPalette, radii, spacing, typography } from "../../src/theme/tokens";

type PayMode = "CREDIT" | "PREPAID" | "PAY_ON_DELIVERY";

const MONO_FONT = Platform.OS === "ios" ? "Menlo" : "monospace";

const CHEMIST_TABS = [
  { key: "index", label: "Catalog", path: "/chemist" },
  { key: "cart", label: "Cart", path: "/chemist/cart" },
  { key: "orders", label: "Orders", path: "/chemist/orders" },
  { key: "ledger", label: "Ledger", path: "/chemist/ledger" },
  { key: "returns", label: "Returns", path: "/chemist/returns" },
  { key: "team", label: "Team", path: "/chemist/team" },
] as const;

export default function ChemistCartScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [cart, setCart] = useState<ChemistCartData | null>(null);
  const [quote, setQuote] = useState<ChemistQuoteData | null>(null);
  const [paymentMode, setPaymentMode] = useState<PayMode>("CREDIT");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [offline, setOffline] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [orderSuccess, setOrderSuccess] = useState<string | null>(null);

  const loadCart = useCallback(async () => {
    if (!session) {
      router.replace("/login");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await fetchChemistCart(session.accessToken);
      setCart(res);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load cart.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void loadCart();
  }, [loadCart]);

  async function handleQty(productId: string, nextQty: number) {
    if (!session) return;
    setBusy(true);
    setError(null);
    setQuote(null);
    try {
      const updated = await setCartItemQty(productId, Math.max(0, nextQty), session.accessToken);
      setOffline(false);
      setCart((prev) => ({
        ...updated,
        shop: prev?.shop ?? updated.shop,
      }));
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to update quantity.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleQuote() {
    if (!session) return;
    setBusy(true);
    setError(null);
    try {
      const addressId = cart?.shop?.addresses?.[0]?.id;
      const q = await quoteChemistOrder(paymentMode, session.accessToken, addressId);
      setOffline(false);
      setQuote(q);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to calculate quote.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function handlePlaceOrder() {
    if (!session || !quote) return;
    const addressId = cart?.shop?.addresses?.[0]?.id;
    if (!addressId) {
      setError("No confirmed delivery address found on your shop profile.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const order = await placeChemistOrder(quote.id, paymentMode, addressId, session.accessToken);
      setOffline(false);
      setOrderSuccess(`Order ${order.orderNumber} placed (₹${order.grandTotal})!`);
      setQuote(null);
      await loadCart();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to place order.");
      }
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={palette.primary} />
        <Text style={styles.mutedText}>Loading wholesale cart...</Text>
      </View>
    );
  }

  const items = cart?.items ?? [];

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
          <Text style={styles.eyebrow}>RS-09 · WHOLESALE CART</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>Order Checkout</Text>
            {cart?.id ? <Text style={styles.monoSub}>CART · {cart.id.slice(0, 8)}</Text> : null}
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.back()}>
            <Text style={styles.backBtnText}>Back</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to sync cart or place orders.
            </Text>
            <Pressable style={styles.retryWarningBtn} onPress={() => void loadCart()}>
              <Text style={styles.retryWarningText}>Retry Sync</Text>
            </Pressable>
          </View>
        ) : null}

        {orderSuccess ? (
          <View style={styles.successBox}>
            <Text style={styles.successText}>{orderSuccess}</Text>
          </View>
        ) : null}

        {error ? (
          <View style={styles.errorBox}>
            <Text style={styles.errorText}>{error}</Text>
            <Pressable style={styles.retryBtn} onPress={() => void loadCart()}>
              <Text style={styles.retryText}>Retry</Text>
            </Pressable>
          </View>
        ) : null}

        {items.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>Cart Empty</Text>
            <Text style={styles.mutedText}>
              Your wholesale cart is empty. Add medicines from the catalogue to request a quote.
            </Text>
            <Pressable style={styles.secondaryBtn} onPress={() => router.push("/chemist")}>
              <Text style={styles.secondaryBtnText}>Browse Catalogue</Text>
            </Pressable>
          </View>
        ) : (
          <>
            {items.map((item) => (
              <View key={item.id} style={styles.card}>
                <Text style={styles.sku}>{item.product?.sku ?? item.productId}</Text>
                <Text style={styles.cardTitle}>{item.product?.name ?? "Medicine"}</Text>
                {item.product?.currentTradePrice ? (
                  <Text style={styles.price}>₹{item.product.currentTradePrice} / unit</Text>
                ) : null}
                <View style={styles.stepperRow}>
                  <Pressable
                    style={[styles.stepBtn, busy && styles.disabled]}
                    disabled={busy}
                    onPress={() => void handleQty(item.productId, item.quantity - 1)}
                  >
                    <Text style={styles.stepBtnText}>−</Text>
                  </Pressable>
                  <Text style={styles.qtyText}>{item.quantity}</Text>
                  <Pressable
                    style={[styles.stepBtn, busy && styles.disabled]}
                    disabled={busy}
                    onPress={() => void handleQty(item.productId, item.quantity + 1)}
                  >
                    <Text style={styles.stepBtnText}>+</Text>
                  </Pressable>
                </View>
              </View>
            ))}

            <View style={styles.card}>
              <Text style={styles.cardTitle}>Payment Mode</Text>
              <View style={styles.modeRow}>
                {(["CREDIT", "PREPAID", "PAY_ON_DELIVERY"] as PayMode[]).map((mode) => (
                  <Pressable
                    key={mode}
                    style={[styles.modeChip, paymentMode === mode && styles.modeChipActive]}
                    onPress={() => {
                      setPaymentMode(mode);
                      setQuote(null);
                    }}
                  >
                    <Text style={[styles.modeText, paymentMode === mode && styles.modeTextActive]}>
                      {mode}
                    </Text>
                  </Pressable>
                ))}
              </View>

              <Pressable
                style={[styles.secondaryBtn, busy && styles.disabled]}
                disabled={busy}
                onPress={() => void handleQuote()}
              >
                <Text style={styles.secondaryBtnText}>
                  {busy ? "Calculating..." : "Get Server Quote"}
                </Text>
              </Pressable>
            </View>

            {quote ? (
              <View style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.cardTitle}>Server Quote Summary</Text>
                  <Text style={styles.sku}>#{quote.id.slice(0, 8)}</Text>
                </View>
                <View style={styles.metaRow}>
                  <Text style={styles.mutedText}>Subtotal</Text>
                  <Text style={styles.tabularValue}>₹{quote.subtotal}</Text>
                </View>
                <View style={styles.metaRow}>
                  <Text style={styles.mutedText}>Discount</Text>
                  <Text style={styles.tabularValue}>−₹{quote.discountTotal}</Text>
                </View>
                <View style={styles.metaRow}>
                  <Text style={styles.mutedText}>Tax (GST)</Text>
                  <Text style={styles.tabularValue}>₹{quote.taxTotal}</Text>
                </View>
                <View style={styles.metaRow}>
                  <Text style={styles.grandTotal}>Grand Total</Text>
                  <Text style={styles.grandTotal}>₹{quote.grandTotal}</Text>
                </View>
                <View
                  style={[
                    styles.badge,
                    quote.creditOk ? styles.badgeSuccess : styles.badgeDanger,
                    styles.alignStart,
                  ]}
                >
                  <Text
                    style={[
                      styles.badgeText,
                      quote.creditOk ? styles.badgeSuccessText : styles.badgeDangerText,
                    ]}
                  >
                    {quote.creditOk ? "Credit Check Passed" : "Credit Limit Exceeded"}
                  </Text>
                </View>

                <Pressable
                  style={[styles.primaryBtn, (busy || !quote.creditOk) && styles.disabled]}
                  disabled={busy || !quote.creditOk}
                  onPress={() => void handlePlaceOrder()}
                >
                  <Text style={styles.primaryBtnText}>
                    {busy ? "Placing Order..." : "Confirm & Place Order"}
                  </Text>
                </Pressable>
              </View>
            ) : null}
          </>
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "cart";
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
    headerRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    headerTitleWrap: { flex: 1 },
    title: { fontSize: typography.h1, fontWeight: "700", color: palette.textPrimary },
    monoSub: {
      fontSize: typography.monoSm,
      color: palette.textMuted,
      fontFamily: MONO_FONT,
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
      gap: spacing.s2,
    },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    sku: {
      fontSize: typography.monoSm,
      color: palette.textMuted,
      fontWeight: "600",
      fontFamily: MONO_FONT,
    },
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    mutedText: { fontSize: typography.body, color: palette.textSecondary },
    tabularValue: {
      fontSize: typography.body,
      fontWeight: "600",
      color: palette.textPrimary,
      fontVariant: ["tabular-nums"],
    },
    price: {
      fontSize: typography.body,
      fontWeight: "600",
      color: palette.primary,
      fontVariant: ["tabular-nums"],
    },
    stepperRow: { flexDirection: "row", alignItems: "center", gap: spacing.s3, marginTop: spacing.s1 },
    stepBtn: {
      width: spacing.touchTargetMin,
      height: spacing.touchTargetMin,
      borderRadius: radii.control,
      borderWidth: 1,
      borderColor: palette.borderStrong,
      backgroundColor: palette.subtle,
      alignItems: "center",
      justifyContent: "center",
    },
    stepBtnText: { fontSize: typography.h2, fontWeight: "700", color: palette.textPrimary },
    qtyText: {
      fontSize: typography.titleMd,
      fontWeight: "700",
      color: palette.textPrimary,
      minWidth: 28,
      textAlign: "center",
      fontVariant: ["tabular-nums"],
    },
    modeRow: { flexDirection: "row", flexWrap: "wrap", gap: spacing.s2 },
    modeChip: {
      minHeight: spacing.touchTargetMin,
      paddingHorizontal: spacing.s3,
      borderRadius: radii.control,
      borderWidth: 1,
      borderColor: palette.borderStrong,
      backgroundColor: palette.subtle,
      justifyContent: "center",
    },
    modeChipActive: { backgroundColor: palette.selected, borderColor: palette.borderSelected },
    modeText: { fontSize: typography.caption, fontWeight: "600", color: palette.textSecondary },
    modeTextActive: { color: palette.onPrimaryContainer },
    grandTotal: {
      fontSize: typography.h2,
      fontWeight: "700",
      color: palette.textPrimary,
      marginTop: spacing.s1,
      fontVariant: ["tabular-nums"],
    },
    alignStart: { alignSelf: "flex-start" },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeDanger: { backgroundColor: palette.dangerContainer },
    badgeDangerText: { color: palette.onDangerContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700" },
    secondaryBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.primaryContainer,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s2,
    },
    secondaryBtnText: { color: palette.onPrimaryContainer, fontWeight: "600", fontSize: typography.body },
    primaryBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.primary,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s2,
    },
    primaryBtnText: { color: palette.onPrimary, fontWeight: "600", fontSize: typography.bodyLg },
    disabled: { opacity: 0.6 },
    successBox: { backgroundColor: palette.successContainer, borderRadius: radii.control, padding: spacing.s3 },
    successText: { color: palette.onSuccessContainer, fontSize: typography.body, fontWeight: "600" },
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
