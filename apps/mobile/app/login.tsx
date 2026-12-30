import { useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import { useRouter } from "expo-router";
import { mobileLogin, MobileApiError } from "../src/lib/api";
import { brandColors, lightPalette, radii, spacing, typography } from "../src/theme/tokens";

export default function MobileLoginScreen() {
  const router = useRouter();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSignIn() {
    setError(null);
    if (!identifier.trim() || !password) {
      setError("Enter your registered mobile number or email and password.");
      return;
    }
    setLoading(true);
    try {
      const session = await mobileLogin(identifier.trim(), password);
      if (session.user.roleCode === "DELIVERY") {
        router.replace("/delivery");
      } else if (session.user.roleCode === "SHOPKEEPER") {
        router.replace("/chemist");
      } else {
        setError(`Role ${session.user.roleCode} uses the web portal (apps/web).`);
      }
    } catch (err) {
      setError(err instanceof MobileApiError ? err.message : "Unable to reach server. Check connection.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <View style={styles.container}>
      <View style={styles.card}>
        <Text style={styles.eyebrow}>PHARMACY FANTASY</Text>
        <Text style={styles.title}>Field &amp; Chemist Sign-In</Text>
        <Text style={styles.subtitle}>
          Sign in to access your Retail Chemist (RS) or Delivery Rider (DB) workspace.
        </Text>

        {error ? (
          <View style={styles.errorBox}>
            <Text style={styles.errorText}>{error}</Text>
          </View>
        ) : null}

        <Text style={styles.label}>Mobile or Email</Text>
        <TextInput
          style={styles.input}
          value={identifier}
          onChangeText={setIdentifier}
          placeholder="+91 98XXXXXXXX or email"
          placeholderTextColor={lightPalette.textMuted}
          autoCapitalize="none"
          editable={!loading}
        />

        <Text style={styles.label}>Password</Text>
        <TextInput
          style={styles.input}
          value={password}
          onChangeText={setPassword}
          placeholder="Enter password"
          placeholderTextColor={lightPalette.textMuted}
          secureTextEntry
          editable={!loading}
        />

        <Pressable
          style={[styles.primaryBtn, loading && styles.btnDisabled]}
          onPress={() => void handleSignIn()}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator color={lightPalette.onPrimary} />
          ) : (
            <Text style={styles.primaryBtnText}>Sign In</Text>
          )}
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: lightPalette.canvas,
    padding: spacing.pageGutterMobile,
    justifyContent: "center",
  },
  card: {
    backgroundColor: lightPalette.card,
    borderRadius: radii.card,
    borderWidth: 1,
    borderColor: lightPalette.border,
    padding: spacing.cardPadding,
  },
  eyebrow: {
    color: brandColors.emerald,
    fontSize: typography.caption,
    fontWeight: "700",
    letterSpacing: 1.2,
  },
  title: {
    fontSize: typography.h1,
    fontWeight: "700",
    color: lightPalette.textPrimary,
    marginTop: spacing.s2,
  },
  subtitle: {
    fontSize: typography.body,
    color: lightPalette.textSecondary,
    lineHeight: 20,
    marginTop: spacing.s2,
    marginBottom: spacing.s4,
  },
  errorBox: {
    backgroundColor: lightPalette.dangerContainer,
    borderRadius: radii.control,
    padding: spacing.s3,
    marginBottom: spacing.s4,
  },
  errorText: {
    color: lightPalette.onDangerContainer,
    fontSize: typography.body,
    fontWeight: "500",
  },
  label: {
    fontSize: typography.labelMd,
    fontWeight: "600",
    color: lightPalette.textPrimary,
    marginBottom: spacing.s1_5,
  },
  input: {
    minHeight: spacing.touchTargetMin,
    borderWidth: 1,
    borderColor: lightPalette.borderStrong,
    borderRadius: radii.control,
    paddingHorizontal: spacing.s3,
    fontSize: typography.body,
    color: lightPalette.textPrimary,
    backgroundColor: lightPalette.card,
    marginBottom: spacing.s4,
  },
  primaryBtn: {
    minHeight: spacing.touchTargetMin,
    backgroundColor: lightPalette.primary,
    borderRadius: radii.control,
    alignItems: "center",
    justifyContent: "center",
    marginTop: spacing.s2,
  },
  btnDisabled: {
    opacity: 0.7,
  },
  primaryBtnText: {
    color: lightPalette.onPrimary,
    fontSize: typography.bodyLg,
    fontWeight: "600",
  },
});
