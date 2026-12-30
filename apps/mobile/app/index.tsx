import { Pressable, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { brandColors, lightPalette, radii, spacing, typography } from "../src/theme/tokens";

export default function Home() {
  const router = useRouter();
  return (
    <View style={styles.page}>
      <Text style={styles.brand}>PHARMACY FANTASY</Text>
      <Text style={styles.title}>Retail Chemist &amp; Delivery App</Text>
      <Text style={styles.copy}>
        Design system tokens aligned with Stitch Project 10804518956669211489.
        Sign in to access your Retail Chemist (RS) or Delivery Rider (DB) workspace.
      </Text>
      <Pressable style={styles.primaryBtn} onPress={() => router.push("/login")}>
        <Text style={styles.primaryBtnText}>Sign In to Workspace</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  page: {
    flex: 1,
    backgroundColor: lightPalette.canvas,
    padding: spacing.s6,
    justifyContent: "center",
  },
  brand: {
    color: brandColors.emerald,
    fontWeight: "700",
    letterSpacing: 1.5,
    fontSize: typography.caption,
  },
  title: {
    fontSize: typography.displayLgMobile,
    fontWeight: "700",
    color: lightPalette.textPrimary,
    marginTop: spacing.s4,
  },
  copy: {
    fontSize: typography.bodyLg,
    lineHeight: 24,
    color: lightPalette.textSecondary,
    marginTop: spacing.s3,
    marginBottom: spacing.s6,
  },
  primaryBtn: {
    minHeight: spacing.touchTargetMin,
    backgroundColor: lightPalette.primary,
    borderRadius: radii.control,
    alignItems: "center",
    justifyContent: "center",
  },
  primaryBtnText: {
    color: lightPalette.onPrimary,
    fontSize: typography.bodyLg,
    fontWeight: "600",
  },
});
