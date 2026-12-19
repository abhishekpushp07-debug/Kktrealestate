import Constants from "expo-constants";
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import {
  Linking,
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";

import { isBoss, useSession } from "@/src/session";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, {
  cancelAnimation,
  runOnJS,
  useAnimatedStyle,
  useSharedValue,
  withRepeat,
  withSpring,
  withTiming,
} from "react-native-reanimated";
import { LinearGradient } from "expo-linear-gradient";

import { BAR_SPACE } from "@/src/bar";
import { VARIANT, WEBSITE } from "@/src/config";
import {
  DonePill,
  Heartbeat,
  Icon,
  Spring,
  Toggle,
  useHideBar,
} from "@/src/kit";
import { GlassSheen, LiquidBackground, useCalm } from "@/src/motion";
import {
  appCalmPref,
  flipNight,
  makeStyles,
  setThemePref,
  textSizePref,
  type ThemePref,
  useAppCalm,
  useTextSize,
  useTheme,
  useThemePref,
} from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { ElasticThread } from "@/src/ui/liquid/ElasticThread";
import { LiquidSwitch } from "@/src/ui/liquid/LiquidSwitch";
import { LiquidSkin } from "@/src/ui/liquid/Skin";

// AP-UI4: Glass (default: navy page + pastel glass), Night (navy + smoky glass), System (Glass, or Night when
// the phone is dark). The stored ids stay "light" / "dark" / "system", so an old "light" opens as Glass.
const THEMES: [ThemePref, string][] = [
  ["light", "Glass"],
  ["pearl", "Pearl"],
  ["dark", "Night"],
  ["system", "System"],
];

// AP-UI (REQ-1426): applied at once, remembered on the phone; default System.
// Plan-picker theme cards (System / Light / Dark), the reduce-motion toggle, the 3-notch text size, the heartbeat row.
function ThemePicker({ onDone }: { onDone: (what: string) => void }) {
  const styles = useStyles();
  const pref = useThemePref();
  const calm = useAppCalm();
  const size = useTextSize();
  const { inside } = useSession();
  const { colors, scheme } = useTheme();
  return (
    <View style={styles.card} testID="settings-theme">
      <GlassSheen />
      <View style={[styles.pad, styles.themeHead]}>
        <Text style={styles.label}>Theme</Text>
        <LiquidSwitch
          kind="theme"
          on={scheme === "dark"}
          onChange={(v) => {
            flipNight(v);
            onDone(v ? "Night theme" : "Day theme");
          }}
          width={66}
          height={34}
          label="Night theme"
          testID="settings-theme-switch"
        />
      </View>
      <View style={styles.plans}>
        {THEMES.map(([id, name]) => (
          <Spring
            key={id}
            onPress={() => {
              setThemePref(id);
              onDone(`${name} theme`);
            }}
            style={[styles.plan, pref === id && styles.planOn]}
            testID={`settings-theme-${id}`}
          >
            <View
              style={[
                styles.swatch,
                {
                  backgroundColor:
                    id === "dark"
                      ? "#0A0E22"
                      : id === "pearl"
                        ? "#EFE6D8"
                        : "#EADFFF",
                  borderWidth: 3,
                  borderColor: "#0B1030",
                  overflow: "hidden",
                },
              ]}
            >
              {id === "system" && <View style={styles.swatchHalf} />}
            </View>
            <Text style={styles.planName}>{name}</Text>
            {pref === id && <Icon name="check" size={16} color={colors.glow} />}
          </Spring>
        ))}
      </View>
      <View style={[styles.row, styles.rowLine, styles.line]}>
        <Text style={styles.value}>Reduce motion in app</Text>
        <Toggle
          on={calm}
          onChange={(v) => appCalmPref.set(v ? "on" : "off")}
          label="Reduce motion in app"
          testID="settings-reduce-motion"
        />
      </View>
      <View style={[styles.row, styles.rowLine]}>
        <Text style={styles.label}>Text size</Text>
        <View style={styles.notches} testID="settings-text-size">
          <ElasticThread
            index={["small", "normal", "large"].indexOf(size)}
            count={3}
          />
          {(["small", "normal", "large"] as const).map((k) => (
            <Pressable
              key={k}
              onPress={() => {
                textSizePref.set(k);
                onDone("Text size");
              }}
              style={styles.notch}
              testID={`settings-text-${k}`}
            >
              <View
                style={[styles.notchDot, size === k && styles.notchThumb]}
              >
                {size === k && <View style={styles.thumbHi} />}
              </View>
              <Text style={[styles.notchText, size === k && styles.value]}>
                {k === "small" ? "Small" : k === "normal" ? "Normal" : "Large"}
              </Text>
            </Pressable>
          ))}
        </View>
      </View>
      <View
        style={[styles.row, styles.rowLine, styles.line]}
        testID="settings-connection"
      >
        <View>
          <Text style={styles.label}>Server connection</Text>
          <Text style={styles.value}>
            {inside.offline ? "Offline" : "Connected"}
          </Text>
        </View>
        <Heartbeat alive={!inside.offline && !!inside.catalog} />
      </View>
    </View>
  );
}

// AP-V Store (REQ-1469): the Play-policy links. They open the website pages in the browser; the pages
// themselves come from the web builder later (until then the paths are already the final ones).
function StoreLinks() {
  const styles = useStyles();
  const { colors } = useTheme();
  const open = (path: string) => void Linking.openURL(`${WEBSITE}${path}`);
  return (
    <View style={styles.card} testID="settings-store-links">
      <GlassSheen />
      {(
        [
          ["Privacy policy", "/privacy", "settings-privacy-link"],
          ["Delete my account", "/account-deletion", "settings-delete-account-link"],
        ] as const
      ).map(([label, path, id], i) => (
        <Pressable
          key={id}
          onPress={() => open(path)}
          accessibilityRole="link"
          style={[
            styles.row,
            i > 0 && styles.rowLine,
            {
              flexDirection: "row",
              justifyContent: "space-between",
              alignItems: "center",
              minHeight: 48,
            },
          ]}
          testID={id}
        >
          <Text style={styles.label}>{label}</Text>
          <Icon name="chevron" size={18} color={colors.muted} />
        </Pressable>
      ))}
    </View>
  );
}

// Swipe to unlink: dragging the knob to the end opens the same one confirm as before.
// AP-UI5 danger look (the Hold-to-Unlock tile of Reference 2): a thick glass track with an iridescent rim and a
// red caustic, a fill that follows the knob with a soft ripple while it is held, and a rounded-square glass
// knob with a glossy droplet. The gesture rule (drag past 85 % of the track) and the result are unchanged.
function SwipeToUnlink({ onDone }: { onDone: () => void }) {
  const styles = useStyles();
  const { colors } = useTheme();
  const calm = useCalm();
  const [w, setW] = useState(0);
  const x = useSharedValue(0);
  const held = useSharedValue(0); // visual only: the ripple while the knob is held
  const max = Math.max(0, w - 56);
  const pan = Gesture.Pan()
    .onBegin(() => {
      held.value = calm ? 0 : withRepeat(withTiming(1, { duration: 1100 }), -1, false);
    })
    .onUpdate((e) => {
      x.value = Math.min(max, Math.max(0, e.translationX));
    })
    .onEnd(() => {
      if (x.value > max * 0.85) runOnJS(onDone)();
      x.value = withSpring(0, { damping: 16, stiffness: 220 });
    })
    .onFinalize(() => {
      cancelAnimation(held);
      held.value = withTiming(0, { duration: 200 });
    });
  const a = useAnimatedStyle(() => ({ transform: [{ translateX: x.value }] }));
  const fill = useAnimatedStyle(() => ({ width: x.value + 56 }));
  const ripple = useAnimatedStyle(() => ({
    opacity: held.value > 0 ? 0.55 * (1 - held.value) : 0,
    transform: [{ scaleX: 0.3 + held.value * 0.9 }],
  }));
  return (
    <View
      style={styles.swipe}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
      testID="settings-unlink-swipe"
      accessible
      accessibilityRole="button"
      accessibilityLabel="Unlink this phone"
      accessibilityActions={[{ name: "activate" }]}
      onAccessibilityAction={onDone}
    >
      <Animated.View style={[styles.swipeFill, fill]}>
        <LinearGradient
          colors={[`${colors.error}55`, `${colors.error}22`]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={StyleSheet.absoluteFill}
        />
        <Animated.View style={[styles.swipeRipple, ripple]} />
      </Animated.View>
      <LiquidSkin radius={30} accent={colors.error} strength={0.6} />
      <Text style={styles.swipeText}>Swipe to unlink this phone ›››</Text>
      <GestureDetector gesture={pan}>
        <Animated.View
          style={[styles.swipeKnob, a]}
          testID="settings-unlink-button"
        >
          <LinearGradient
            colors={["#F87171", colors.error, "#7F1D1D"]}
            start={{ x: 0.1, y: 0 }}
            end={{ x: 0.9, y: 1 }}
            style={[StyleSheet.absoluteFill, { borderRadius: 18 }]}
          />
          <LiquidSkin radius={18} accent="#FFD58A" />
          <View style={styles.swipeIcon}>
            <Icon name="chevron" size={22} color="#FFFFFF" />
          </View>
          <View style={styles.droplet} />
        </Animated.View>
      </GestureDetector>
    </View>
  );
}

// README §3 Settings (AP1 part): company name and code, the linked person and phone, app version, "Unlink this phone".
export default function Settings() {
  const { inside, deviceName } = useSession();
  const router = useRouter();
  const styles = useStyles();
  const [asking, setAsking] = useState(false);
  const [done, setDone] = useState<{ what: string; at: number } | null>(null);
  const insets = useSafeAreaInsets();
  useEffect(() => {
    if (!done) return;
    const t = setTimeout(() => setDone(null), 1200); // the "Done ✓" pill confirms a theme / text-size change
    return () => clearTimeout(t);
  }, [done]);
  const me = inside.me;
  const rows: [string, string][] = [
    ["Company", me?.company.name ?? "—"],
    ["Company code", me?.company.code ?? "—"],
    ["Linked person", me ? `${me.name} · ${me.role}` : "—"],
    ["This phone", deviceName],
    ["App version", Constants.expoConfig?.version ?? "1.0.0"],
    // P30 (REQ-1794): the server this build talks to (EXPO_PUBLIC_BACKEND_URL, inlined at build time), read-only
    ["Server", WEBSITE.replace(/^https?:\/\//, "").replace(/\/.*$/, "") || "Not set"],
  ];
  return (
    <View style={styles.screen}>
      <LiquidBackground still />
      <Header
        title="Settings"
        onBack={() => router.back()}
        testID="settings-header"
      />
      <ScrollView
        contentContainerStyle={[
          styles.body,
          { paddingBottom: BAR_SPACE + insets.bottom + 16 },
        ]}
      >
        <View style={styles.card}>
          <GlassSheen />
          {rows.map(([label, value], i) => (
            <View
              key={label}
              style={[styles.row, i > 0 && styles.rowLine]}
              testID={`settings-row-${i}`}
            >
              <Text style={styles.label}>{label}</Text>
              <Text style={styles.value} numberOfLines={2} testID={`settings-row-${i}-value`}>
                {value}
              </Text>
            </View>
          ))}
        </View>
        <ThemePicker onDone={(what) => setDone({ what, at: Date.now() })} />
        {VARIANT === "store" && <StoreLinks />}
        <SwipeToUnlink onDone={() => setAsking(true)} />
      </ScrollView>
      {asking && (
        <Confirm boss={isBoss(me?.role)} onClose={() => setAsking(false)} />
      )}
      {done && (
        <View
          style={[styles.doneBox, { bottom: BAR_SPACE + insets.bottom + 8 }]}
          pointerEvents="none"
        >
          <DonePill key={done.at} label="Done" testID="settings-done-pill" />
        </View>
      )}
    </View>
  );
}

// One confirm. Owner / Super Admin: "Lock the whole company?" → POST /panic. Others: POST /unlink.
function Confirm({ boss, onClose }: { boss: boolean; onClose: () => void }) {
  const { leave } = useSession();
  const styles = useStyles();
  const { colors } = useTheme();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  useHideBar(); // no bar ghosting through the dialog
  const go = async () => {
    setBusy(true);
    const e = await leave();
    setBusy(false);
    setError(e);
  };
  return (
    <Modal transparent animationType="fade" onRequestClose={onClose}>
      <View style={styles.scrim}>
        <View style={styles.dialog} testID="unlink-confirm">
          <GlassSheen radius={20} accent={colors.error} />
          <Text style={styles.dialogTitle} testID="unlink-confirm-title">
            {boss ? "Lock the whole company?" : "Unlink this phone?"}
          </Text>
          <Text style={styles.dialogText}>
            {boss
              ? "This locks the whole company: every website screen and every linked phone goes back to its cover, and this phone is wiped and unlinked. The 10-digit unlock code lifts the lock."
              : "This phone is wiped and unlinked. To use it again it must be linked and approved again."}
          </Text>
          {!!error && (
            <Text style={styles.error} testID="unlink-confirm-error">
              {error}
            </Text>
          )}
          <View style={styles.actions}>
            <Button
              kind="quiet"
              label="Cancel"
              onPress={onClose}
              testID="unlink-confirm-cancel-button"
            />
            <Button
              kind="danger"
              label={boss ? "Lock" : "Unlink"}
              onPress={go}
              busy={busy}
              testID="unlink-confirm-ok-button"
            />
          </View>
        </View>
      </View>
    </Modal>
  );
}

const useStyles = makeStyles((c) => ({
  screen: { flex: 1, backgroundColor: c.surface },
  doneBox: { position: "absolute", left: 0, right: 0, alignItems: "center" },
  body: {
    padding: 20,
    gap: 24,
    width: "100%",
    maxWidth: 560,
    alignSelf: "center",
  },
  card: {
    backgroundColor: c.glassSolid,
    borderRadius: 22,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
    paddingHorizontal: 16,
  },
  row: { paddingVertical: 14, gap: 4 },
  pad: { paddingTop: 14 },
  line: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  plans: { flexDirection: "row", gap: 8, paddingVertical: 10 },
  themeHead: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  plan: {
    flex: 1,
    minHeight: 96,
    borderRadius: 18,
    padding: 10,
    gap: 6,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.surfaceTertiary,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  planOn: {
    borderColor: c.glow,
    borderWidth: 2,
    shadowColor: c.glow,
    shadowOpacity: 0.5,
    shadowRadius: 10,
  },
  swatch: {
    width: 36,
    height: 36,
    borderRadius: 18,
    borderWidth: 1,
    borderColor: c.borderStrong,
  },
  swatchHalf: {
    position: "absolute",
    right: 0,
    top: 0,
    bottom: 0,
    width: "50%",
    backgroundColor: "#0A0E22",
  },
  planName: { color: c.onSurface, fontSize: 13, fontWeight: "700" },
  notches: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginTop: 8,
  },
  notchTrack: {
    position: "absolute",
    left: 20,
    right: 20,
    top: 9,
    height: 4,
    borderRadius: 2,
    backgroundColor: c.surfaceTertiary,
  },
  notch: { alignItems: "center", gap: 4, minWidth: 64, minHeight: 44 },
  notchDot: {
    width: 14,
    height: 14,
    borderRadius: 7,
    marginTop: 4,
    backgroundColor: c.borderStrong,
  },
  notchThumb: {
    // AP-UI5: a glass sphere sitting on the elastic thread
    width: 22,
    height: 22,
    borderRadius: 11,
    marginTop: 0,
    backgroundColor: c.discBase,
    borderWidth: 1.5,
    borderColor: c.ringA,
    shadowColor: c.glow,
    shadowOpacity: 0.8,
    shadowRadius: 8,
    elevation: 4,
  },
  thumbHi: {
    position: "absolute",
    top: 3,
    left: 4,
    width: 9,
    height: 5,
    borderRadius: 4,
    backgroundColor: "#FFFFFF",
    opacity: 0.95,
  },
  notchText: { color: c.muted, fontSize: 12 },
  swipe: {
    height: 60,
    borderRadius: 30,
    justifyContent: "center",
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: `${c.error}88`,
    overflow: "hidden",
    shadowColor: c.error,
    shadowOpacity: 0.3,
    shadowRadius: 14,
    shadowOffset: { width: 0, height: 6 },
    elevation: 4,
  },
  swipeFill: {
    position: "absolute",
    left: 0,
    top: 0,
    bottom: 0,
    borderRadius: 30,
    overflow: "hidden",
  },
  swipeRipple: {
    position: "absolute",
    left: 0,
    top: 0,
    bottom: 0,
    width: "100%",
    borderRadius: 30,
    backgroundColor: "#FFFFFF",
  },
  swipeIcon: { alignItems: "center", justifyContent: "center" },
  droplet: {
    position: "absolute",
    right: -2,
    top: 7,
    width: 9,
    height: 9,
    borderRadius: 5,
    backgroundColor: "rgba(255,255,255,0.92)",
    borderWidth: 1,
    borderColor: "rgba(255,213,138,0.9)",
  },
  swipeText: {
    color: c.error,
    fontSize: 14,
    fontWeight: "700",
    textAlign: "center",
    paddingLeft: 40,
  },
  swipeKnob: {
    position: "absolute",
    left: 4,
    width: 52,
    height: 52,
    borderRadius: 18,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.error,
    shadowColor: c.error,
    shadowOpacity: 0.6,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
    elevation: 5,
  },
  themes: { flexDirection: "row", gap: 8, marginTop: 6, flexWrap: "wrap" },
  rowLine: { borderTopWidth: 1, borderTopColor: c.divider },
  label: { color: c.muted, fontSize: 12, fontWeight: "600" },
  value: { color: c.onSurface, fontSize: 16, fontWeight: "500" },
  scrim: {
    flex: 1,
    backgroundColor: c.scrim,
    justifyContent: "center",
    padding: 24,
  },
  dialog: {
    backgroundColor: c.glassSolid,
    borderRadius: 20,
    padding: 24,
    gap: 12,
    width: "100%",
    maxWidth: 440,
    alignSelf: "center",
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  dialogTitle: {
    color: c.onSurface,
    fontSize: 22,
    fontWeight: "700",
    lineHeight: 32,
  },
  dialogText: { color: c.onSurfaceTertiary, fontSize: 14, lineHeight: 21 },
  error: { color: c.error, fontSize: 14 },
  actions: {
    flexDirection: "row",
    justifyContent: "flex-end",
    gap: 12,
    marginTop: 8,
  },
}));
