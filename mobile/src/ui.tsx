import { DAY_GLASS, DoneMark, useDay } from "./ui/liquid/Controls";
import { useNameTip } from "./ui/liquid/Orb";
import type { ReactNode } from "react";
import { LinearGradient } from "expo-linear-gradient";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Icon, PulseDots } from "./kit";
import { makeStyles, useTheme } from "./theme";
import { LiquidSkin } from "./ui/liquid/Skin";
import { useCalm } from "./motion";

// AP-BK-r1: the pressed look; with reduced motion it only dims (no shrink).
const usePressed = () => {
  const styles = useStyles();
  return useCalm() ? styles.pressedCalm : styles.pressed;
};

// AP-UI2 fix: the glass header of every inside screen: transparent over the soft gradient, a round glass
// back button with a chevron, a bold indigo (light) / white (dark) title and a muted line under it.
export function Header(p: {
  title: string;
  sub?: string;
  onBack?: () => void;
  right?: ReactNode;
  testID: string;
}) {
  const pressedLook = usePressed();
  const backTip = useNameTip("Back");
  const day = useDay();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { colors, variant } = useTheme();
  // AP-BK-r1: on Pearl the satin's brightest band (tablet widths) needs a deeper ink for ≥ 7:1 — visual only.
  const ink = variant === "pearl" ? { color: "#1C1511" } : null;
  return (
    <View
      style={[styles.header, { paddingTop: insets.top + 10 }]}
      testID={p.testID}
    >
      <View style={styles.headerRow}>
        {p.onBack && (
          <Pressable
            onPress={p.onBack}
            onLongPress={backTip.onLongPress}
            delayLongPress={backTip.delayLongPress}
            hitSlop={6}
            accessibilityRole="button"
            accessibilityLabel="Back"
            style={({ pressed }) => [styles.back, day && DAY_GLASS, pressed && pressedLook]}
            testID={`${p.testID}-back-button`}
          >
            <View style={styles.flip}>
              <Icon name="chevron" size={20} color={colors.heading} />
            </View>
            {backTip.tip}
          </Pressable>
        )}
        <View style={styles.flex} />
        {p.right}
      </View>
      <Text style={[styles.title, ink]} numberOfLines={2} testID={`${p.testID}-title`}>
        {p.title}
      </Text>
      {!!p.sub && (
        <Text style={styles.sub} testID={`${p.testID}-sub`}>
          {p.sub}
        </Text>
      )}
    </View>
  );
}

type ButtonKind = "primary" | "danger" | "quiet" | "ghost";

export function Button(p: {
  label: string;
  onPress: () => void;
  kind?: ButtonKind;
  busy?: boolean;
  testID: string;
  tint?: [string, string]; // AP-UI3: a section accent fills a primary button
  onTint?: string; // its text colour (≥ 4.5:1 on the fill)
  done?: boolean; // AP-UI7b (REQ-1843): the action already ended in success → a short "✓ Done" morph
}) {
  const pressedLook = usePressed();
  const styles = useStyles();
  const { colors, scheme, variant } = useTheme();
  const kind = p.kind ?? "primary";
  const tinted = kind === "primary" && !!p.tint;
  // AP-UI7 (REQ-1846): in Day the primary is a glowing blue-violet pill that tilts a little when pressed
  const dayPill = kind === "primary" && !tinted && variant === "glass";
  // AP-UI7b (REQ-1846): in Day the other buttons are white liquid glass pills with a soft shadow
  const dayGlass = variant === "glass" && (kind === "quiet" || kind === "danger");
  const r = variant === "glass" && kind !== "ghost" ? 24 : 12;
  return (
    <Pressable
      testID={p.testID}
      onPress={p.onPress}
      disabled={p.busy || p.done}
      style={({ pressed }) => [
        styles.button,
        styles[kind],
        { borderRadius: r },
        dayGlass && kind === "quiet" && DAY_GLASS,
        dayGlass && kind === "danger" && styles.dayDanger,
        tinted && { overflow: "hidden", shadowColor: p.tint![0] },
        dayPill && styles.dayPill,
        pressed && pressedLook,
        // AP-UI7 (REQ-1844): a soft jelly squish on press (the Day primary also tilts)
        pressed && { transform: dayPill ? [{ perspective: 600 }, { rotateX: "12deg" }, { scale: 0.97 }] : [{ scale: 0.97 }] },
      ]}
    >
      {kind === "primary" && (
        <LinearGradient
          colors={p.tint ?? (dayPill ? ["#3D5BF5", "#6A3FE6"] : [colors.pillA, colors.pillB])}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={StyleSheet.absoluteFill}
        />
      )}
      {kind === "danger" && (
        // AP-UI5 danger glass: a deep red lens with a top gloss (the action and its rule are unchanged)
        <LinearGradient
          colors={[colors.error, scheme === "dark" ? "#E35D52" : "#7F1D1D"]} // Night keeps dark text ≥ 4.5:1
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={[StyleSheet.absoluteFill, { borderRadius: r }]}
        />
      )}
      {kind !== "ghost" && (
        <LiquidSkin
          radius={r}
          accent={kind === "danger" ? colors.error : undefined}
          strength={kind === "quiet" ? 0.6 : 0.9}
        />
      )}
      {p.busy ? (
        <PulseDots
          color={
            tinted
              ? (p.onTint ?? "#111827")
              : kind === "quiet"
                ? colors.onSurface
                : colors.onBrandPrimary
          }
          testID={`${p.testID}-busy`}
        />
      ) : p.done ? (
        <DoneMark
          color={tinted ? (p.onTint ?? "#111827") : kind === "quiet" ? colors.onSurface : kind === "danger" ? colors.onError : "#FFFFFF"}
          testID={`${p.testID}-done`}
        />
      ) : (
        <Text
          style={[
            styles.buttonText,
            styles[`${kind}Text`],
            tinted && { color: p.onTint ?? "#111827" },
          ]}
        >
          {p.label}
        </Text>
      )}
    </Pressable>
  );
}

// A small rounded pill: filters, dates, levels.
export function Chip(p: {
  label: string;
  onPress: () => void;
  active?: boolean;
  testID: string;
}) {
  const pressedLook = usePressed();
  const styles = useStyles();
  const day = useDay(); // AP-UI7b (REQ-1846): Day pills are white liquid glass with a soft shadow
  return (
    <Pressable
      testID={p.testID}
      onPress={p.onPress}
      style={({ pressed }) => [
        styles.chip,
        day && !p.active && DAY_GLASS,
        p.active && styles.chipOn,
        pressed && pressedLook,
        pressed && { transform: [{ scale: 0.96 }] },
      ]}
    >
      <LiquidSkin radius={20} strength={0.6} />
      <Text
        style={[styles.chipText, p.active && styles.chipTextOn]}
        numberOfLines={1}
      >
        {p.label}
      </Text>
    </Pressable>
  );
}

const useStyles = makeStyles((c) => ({
  dayDanger: { shadowColor: "#B91C1C", shadowOpacity: 0.3, shadowRadius: 14, shadowOffset: { width: 0, height: 5 }, elevation: 4, borderWidth: 1, borderColor: "rgba(255,255,255,0.7)" },
  dayPill: { shadowColor: "#6D5CFF", shadowOpacity: 0.5, shadowRadius: 16, shadowOffset: { width: 0, height: 6 }, elevation: 8, borderWidth: 1, borderColor: "rgba(255,255,255,0.7)" },
  chip: {
    minHeight: 44, // AP-Q3: tap targets ≥ 44
    paddingHorizontal: 14,
    borderRadius: 20,
    justifyContent: "center",
    borderWidth: 1,
    borderColor: c.borderStrong,
    backgroundColor: c.surfaceSecondary,
  },
  chipOn: { backgroundColor: c.brandPrimary, borderColor: c.brandPrimary },
  chipText: { color: c.onSurfaceSecondary, fontSize: 13, fontWeight: "600" },
  chipTextOn: { color: c.onBrandPrimary },
  flex: { flex: 1 },
  header: { paddingHorizontal: 20, paddingBottom: 18 },
  headerRow: {
    flexDirection: "row",
    alignItems: "center",
    minHeight: 48,
    marginBottom: 10,
  },
  back: {
    width: 46,
    height: 46,
    borderRadius: 23,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: c.glassShadow,
    shadowOpacity: 0.16,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 6 },
    elevation: 3,
  },
  flip: { transform: [{ rotate: "180deg" }] },
  title: {
    color: c.onBg, // the header sits on the navy page
    fontSize: 28,
    fontWeight: "800",
    letterSpacing: -0.5,
  },
  sub: {
    color: c.onBgMuted,
    fontSize: 13,
    marginTop: 6,
    fontWeight: "500",
  },
  button: {
    minHeight: 48,
    borderRadius: 12,
    paddingHorizontal: 20,
    alignItems: "center",
    justifyContent: "center",
  },
  primary: { backgroundColor: c.pillB, overflow: "hidden" }, // + the pink → violet glow pill
  danger: { backgroundColor: c.error },
  quiet: { backgroundColor: c.surfaceTertiary },
  ghost: {
    minHeight: 44,
    paddingHorizontal: 0,
    backgroundColor: c.coverShadeClear,
  },
  pressed: { opacity: 0.75, transform: [{ scale: 0.98 }] },
  pressedCalm: { opacity: 0.75 },
  buttonText: { fontSize: 15, fontWeight: "600" },
  primaryText: { color: "#FFFFFF" },
  dangerText: { color: c.onError },
  quietText: { color: c.onSurface },
  ghostText: { color: c.onSurfaceInverse, fontSize: 15 },
}));
