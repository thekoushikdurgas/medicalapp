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
  fetchShopTeamMembers,
  getMobileSession,
  inviteShopTeamMember,
  MobileApiError,
  removeShopTeamMember,
  type ShopTeamMemberItem,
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

export default function ChemistTeamScreen() {
  const router = useRouter();
  const scheme = useColorScheme();
  const palette = getPalette(scheme === "dark" ? "dark" : "light");
  const styles = useMemo(() => createStyles(palette), [palette]);

  const session = getMobileSession();
  const [members, setMembers] = useState<ShopTeamMemberItem[]>([]);
  const [displayName, setDisplayName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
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
      const list = await fetchShopTeamMembers(session.accessToken);
      setMembers(list);
      setOffline(false);
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
        setError(null);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to load shop team members.");
      }
    } finally {
      setLoading(false);
    }
  }, [router, session]);

  useEffect(() => {
    void load();
  }, [load]);

  async function handleInvite() {
    if (!session) return;
    if (!displayName.trim() || (!phone.trim() && !email.trim())) {
      setError("Display name and either phone or email are required.");
      return;
    }
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await inviteShopTeamMember(
        {
          displayName: displayName.trim(),
          ...(phone.trim() ? { phone: phone.trim() } : {}),
          ...(email.trim() ? { email: email.trim() } : {}),
        },
        session.accessToken
      );
      setOffline(false);
      setNotice(`Invited ${displayName.trim()} to shop team.`);
      setDisplayName("");
      setPhone("");
      setEmail("");
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to invite team member.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleRemove(member: ShopTeamMemberItem) {
    if (!session) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      await removeShopTeamMember(member.userId, session.accessToken);
      setOffline(false);
      setNotice(`Removed ${member.user?.displayName ?? member.userId} from shop team.`);
      await load();
    } catch (err) {
      if (err instanceof MobileApiError && err.code === "OFFLINE") {
        setOffline(true);
      } else {
        setError(err instanceof MobileApiError ? err.message : "Unable to remove team member.");
      }
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={palette.primary} />
        <Text style={styles.mutedText}>Loading shop team...</Text>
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
          <Text style={styles.eyebrow}>RS-18 · SHOP TEAM</Text>
        </View>

        <View style={styles.headerRow}>
          <View style={styles.headerTitleWrap}>
            <Text style={styles.title}>Team Members</Text>
            <Text style={styles.monoSub}>{members.length} MEMBERS</Text>
          </View>
          <Pressable style={styles.backBtn} onPress={() => router.back()}>
            <Text style={styles.backBtnText}>Back</Text>
          </Pressable>
        </View>

        {offline ? (
          <View style={styles.offlineBox}>
            <Text style={styles.offlineText}>
              Offline mode — network unavailable. Reconnect to invite or manage staff members.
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
          <Text style={styles.sectionTitle}>Invite Staff Member</Text>
          <Text style={styles.label}>Full Name</Text>
          <TextInput
            style={styles.input}
            value={displayName}
            onChangeText={setDisplayName}
            placeholder="Pharmacist / Billing Staff"
            placeholderTextColor={palette.textMuted}
          />
          <Text style={styles.label}>Phone</Text>
          <TextInput
            style={[styles.input, styles.tabularInput]}
            value={phone}
            onChangeText={setPhone}
            keyboardType="phone-pad"
            placeholder="+91 98XXXXXXXX"
            placeholderTextColor={palette.textMuted}
          />
          <Text style={styles.label}>Email</Text>
          <TextInput
            style={styles.input}
            value={email}
            onChangeText={setEmail}
            keyboardType="email-address"
            autoCapitalize="none"
            placeholder="staff@pharmacy.in"
            placeholderTextColor={palette.textMuted}
          />
          <Pressable
            style={[styles.primaryBtn, busy && styles.disabled]}
            disabled={busy}
            onPress={() => void handleInvite()}
          >
            <Text style={styles.primaryBtnText}>{busy ? "Inviting..." : "Send Invite"}</Text>
          </Pressable>
        </View>

        <Text style={styles.sectionTitle}>Active &amp; Invited ({members.length})</Text>
        {members.length === 0 && !error ? (
          <View style={styles.card}>
            <Text style={styles.mutedText}>No team members found.</Text>
          </View>
        ) : (
          members.map((member) => {
            const isOwner = member.memberRole === "OWNER";
            return (
              <View key={member.id} style={styles.card}>
                <View style={styles.metaRow}>
                  <Text style={styles.cardTitle}>{member.user?.displayName ?? member.userId}</Text>
                  <View style={[styles.badge, isOwner ? styles.badgeSuccess : styles.badgeInfo]}>
                    <Text
                      style={[
                        styles.badgeText,
                        isOwner ? styles.badgeSuccessText : styles.badgeInfoText,
                      ]}
                    >
                      {member.memberRole}
                    </Text>
                  </View>
                </View>
                <Text style={styles.monoSub}>USER · {member.userId.slice(0, 8)}</Text>
                <Text style={styles.tabularMuted}>
                  Status: {member.status}
                  {member.user?.phone ? ` · ${member.user.phone}` : ""}
                  {member.user?.email ? ` · ${member.user.email}` : ""}
                </Text>
                {!isOwner ? (
                  <Pressable
                    style={[styles.removeBtn, busy && styles.disabled]}
                    disabled={busy}
                    onPress={() => void handleRemove(member)}
                  >
                    <Text style={styles.removeBtnText}>Remove Member</Text>
                  </Pressable>
                ) : null}
              </View>
            );
          })
        )}
      </ScrollView>

      <View style={styles.bottomNav}>
        {CHEMIST_TABS.map((tab) => {
          const active = tab.key === "team";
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
    cardTitle: { fontSize: typography.titleMd, fontWeight: "700", color: palette.textPrimary },
    metaRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.s2 },
    badge: { paddingHorizontal: spacing.s2, paddingVertical: spacing.s1, borderRadius: radii.pill },
    badgeSuccess: { backgroundColor: palette.successContainer },
    badgeSuccessText: { color: palette.onSuccessContainer },
    badgeInfo: { backgroundColor: palette.infoContainer },
    badgeInfoText: { color: palette.onInfoContainer },
    badgeText: { fontSize: typography.caption, fontWeight: "700" },
    label: { fontSize: typography.labelMd, fontWeight: "600", color: palette.textPrimary },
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
    removeBtn: {
      minHeight: spacing.touchTargetMin,
      backgroundColor: palette.dangerContainer,
      borderRadius: radii.control,
      alignItems: "center",
      justifyContent: "center",
      marginTop: spacing.s1,
    },
    removeBtnText: { color: palette.onDangerContainer, fontWeight: "600", fontSize: typography.body },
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
