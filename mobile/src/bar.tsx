// AP-UI2: the floating glass bottom bar (Home · Money · orb · Sales · Settings) and the "All reports" Cover Flow sheet.
import { BlurView } from "expo-blur";
import { LinearGradient } from "expo-linear-gradient";
import { useGlobalSearchParams, usePathname, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import {
  type GestureResponderEvent,
  Platform,
  Pressable,
  Text,
  useWindowDimensions,
  View,
} from "react-native";
import Animated, {
  interpolate,
  type SharedValue,
  useAnimatedScrollHandler,
  useAnimatedStyle,
  useSharedValue,
  withRepeat,
  withSequence,
  withSpring,
  withTiming,
} from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { HEADLINES, type Report } from "./cards";
import { Fit } from "./fit";
import { figure, short } from "./format";
import Svg, { Defs, Ellipse, RadialGradient, Stop } from "react-native-svg";

import { ACCENTS, BLENDS, type SectionId, sectionOf } from "./accents";
import { LensTab } from "./ui/liquid/LensTab";
import { useNameTip } from "./ui/liquid/Orb";
import { LiquidSkin } from "./ui/liquid/Skin";
import { useRadar } from "./bulge";
import { Icon, Sheet, Spring, useSheetOpen } from "./kit";

const SPRING = { damping: 16, stiffness: 220 };
import { GlassSheen, useCalm } from "./motion";
import { modeWord } from "./reports";
import { useSession } from "./session";
import { makeStyles, useTheme } from "./theme";

// AP-UI5: the orb's iridescent lens ring (cyan → pink → violet → gold).
const ORB_IRIS = ["#7FE7FF", "#FF9AD5", "#B79CFF", "#FFD58A"] as const;

export const BAR_SPACE = 100; // the bar (68) + its gap (12) + 16 + the orb rise; screens add the safe area

export function BottomBar() {
  const { inside } = useSession();
  const router = useRouter();
  const path = usePathname();
  const { folder, id: rid } = useGlobalSearchParams<{
    folder?: string;
    id?: string;
  }>();
  const insets = useSafeAreaInsets();
  const { colors, scheme } = useTheme();
  const styles = useStyles();
  const [all, setAll] = useState(false);
  const hidden = useSheetOpen();
  const radarOn = useRadar(); // a pull-to-refresh on any screen sweeps the orb
  // AP-UI3: the current section (a report's own, the open folder, or Universal) colours the active pill.
  const sec: SectionId | null = path.startsWith("/report/")
    ? sectionOf(String(rid ?? ""))
    : path === "/universal" || path === "/downloads"
      ? "universal"
      : path === "/home" && folder && folder in ACCENTS
        ? (folder as SectionId)
        : null;
  const active = path.startsWith("/settings")
    ? "settings"
    : sec === "money" || sec === "sales"
      ? sec
      : "home";
  const acc = sec && active !== "settings" ? ACCENTS[sec] : null;
  const ink = acc ? (scheme === "dark" ? acc.inkDark : acc.inkLight) : null;
  // AP-UI5 Lens Tabs: the same five targets and actions; only the look changes.
  const tab = (id: string, icon: string, label: string, go: () => void) => (
    <LensTab
      key={id}
      active={active === id}
      accent={active === id ? acc?.a : null}
      onPress={go}
      style={styles.tab}
      testID={`tab-${id}`}
      icon={
        <Icon
          name={icon}
          size={19}
          color={active === id ? (ink ?? colors.onSurface) : colors.muted}
        />
      }
    >
      <Text
        style={[
          styles.tabText,
          active === id && styles.tabTextOn,
          active === id && ink ? { color: ink } : null,
        ]}
      >
        {label}
      </Text>
    </LensTab>
  );
  // Home tabs pop back to the one Home screen (never stack a second one); a nonce re-opens the same folder.
  const goHome = (folder: string) => {
    const params = { folder, t: String(Date.now()) };
    if (path === "/home") router.setParams(params);
    else router.dismissTo({ pathname: "/home", params });
  };
  return (
    <>
      <View
        style={[
          styles.barWrap,
          { bottom: insets.bottom + 12 },
          hidden && styles.barHidden,
        ]}
        pointerEvents={hidden ? "none" : "box-none"}
      >
        <View style={styles.bar} testID="bottom-bar">
          <BlurView
            intensity={50}
            tint={scheme}
            experimentalBlurMethod={
              Platform.OS === "android" ? "dimezisBlurView" : undefined
            }
            style={styles.fill}
          />
          <View style={[styles.fill, { backgroundColor: colors.barGlass }]} />
          <LiquidSkin radius={34} strength={0.85} />
          {tab("home", "home", "Home", () => goHome(""))}
          {tab("money", "money", "Money", () => goHome("money"))}
          <View style={styles.tab} />
          {tab("sales", "sales", "Sales", () => goHome("sales"))}
          {tab("settings", "settings", "Settings", () =>
            router.navigate("/settings"),
          )}
        </View>
        <Orb busy={inside.loading || radarOn} onPress={() => setAll(true)} />
      </View>
      {all && <AllReports onClose={() => setAll(false)} />}
    </>
  );
}

// The raised dark glossy orb: breathes when idle, a radar sweep while refreshing.
function Orb({ busy, onPress }: { busy: boolean; onPress: () => void }) {
  const tip = useNameTip("All reports", "center", true); // AP-UI7b (REQ-1847): the centre orb says its name
  const styles = useStyles();
  const calm = useCalm();
  const b = useSharedValue(0);
  const r = useSharedValue(0);
  useEffect(() => {
    if (!calm)
      b.value = withRepeat(
        withSequence(
          withTiming(1, { duration: 1800 }),
          withTiming(0, { duration: 1800 }),
        ),
        -1,
      );
  }, [calm, b]);
  useEffect(() => {
    r.value = 0;
    if (busy && !calm)
      r.value = withRepeat(withTiming(1, { duration: 1100 }), -1, false);
  }, [busy, calm, r]);
  // Magnetic press: the orb leans a little toward the finger and springs back (fade-only under reduced motion).
  const mx = useSharedValue(0);
  const my = useSharedValue(0);
  const ps = useSharedValue(1);
  const pull = (e: GestureResponderEvent) => {
    if (calm) return;
    mx.value = withSpring((e.nativeEvent.locationX - 33) * 0.2, SPRING);
    my.value = withSpring((e.nativeEvent.locationY - 33) * 0.2, SPRING);
    ps.value = withSpring(0.94, SPRING);
  };
  const release = () => {
    mx.value = withSpring(0, SPRING);
    my.value = withSpring(0, SPRING);
    ps.value = withSpring(1, SPRING);
  };
  const breathe = useAnimatedStyle(() => ({
    transform: [
      { translateX: mx.value },
      { translateY: my.value },
      { scale: (1 + b.value * 0.04) * ps.value },
    ],
    shadowOpacity: 0.35 + b.value * 0.3,
  }));
  const sweep = useAnimatedStyle(() => ({
    opacity: busy ? 1 : 0,
    transform: [{ rotate: `${r.value * 360}deg` }],
  }));
  return (
    <View style={styles.orbBox}>
      <Pressable
        onPress={onPress}
        onLongPress={tip.onLongPress}
        delayLongPress={tip.delayLongPress}
        onPressIn={pull}
        onPressOut={release}
        testID="centre-orb"
        accessibilityRole="button"
        accessibilityLabel="All reports"
      >
        <Animated.View style={[styles.orbRim, breathe]}>
          <LinearGradient
            colors={["#FFFFFF", ...ORB_IRIS, "#FFFFFF"]}
            start={{ x: 0.1, y: 0 }}
            end={{ x: 0.9, y: 1 }}
            style={styles.orbFill}
          />
          <View style={styles.orb}>
            <LinearGradient
              colors={["#B9A6FF", "#6D4BD8", "#24145E"]} // AP-UI6: a clear violet glass bubble with a glowing core
              start={{ x: 0.3, y: 0 }}
              end={{ x: 0.7, y: 1 }}
              style={styles.orbFill}
            />
            <Animated.View
              style={[styles.radar, sweep]}
              testID={busy ? "orb-radar" : undefined}
            />
            <Svg width={64} height={64} style={styles.orbFill}>
              <Defs>
                <RadialGradient
                  id="orbSpec"
                  cx="38%"
                  cy="22%"
                  rx="42%"
                  ry="30%"
                >
                  <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0.7} />
                  <Stop offset="1" stopColor="#FFFFFF" stopOpacity={0} />
                </RadialGradient>
              </Defs>
              <Ellipse cx={26} cy={16} rx={24} ry={14} fill="url(#orbSpec)" />
            </Svg>
            <View style={styles.orbIcon}>
              <Icon name="grid" size={24} color="#F1F3FF" />
            </View>
          </View>
        </Animated.View>
        {tip.tip}
      </Pressable>
    </View>
  );
}

// "All reports": a Cover Flow carousel of every catalog card with Stories-style segments on top.
function AllReports({ onClose }: { onClose: () => void }) {
  const { inside } = useSession();
  const router = useRouter();
  const styles = useStyles();
  const { width } = useWindowDimensions();
  const cardW = Math.min(230, width * 0.6);
  const gap = 14;
  const x = useSharedValue(0);
  const [at, setAt] = useState(0);
  const reports = (inside.catalog?.reports ?? []).filter(
    (r) => inside.figures[r.id]?.kind !== "hidden",
  );
  // AP-UI3: two rows: the carousel moves by columns of two cards (still a Cover Flow, segment per column).
  const cols = Array.from({ length: Math.ceil(reports.length / 2) }, (_, k) =>
    reports.slice(k * 2, k * 2 + 2),
  );
  const onScroll = useAnimatedScrollHandler((e) => {
    x.value = e.contentOffset.x;
  });
  return (
    <Sheet onClose={onClose} testID="all-reports-sheet">
      <Text style={styles.sheetTitle}>All reports</Text>
      <View style={styles.segments}>
        {cols.map((c, i) => (
          <View
            key={c[0].id}
            style={[styles.segment, i <= at && styles.segmentOn]}
          />
        ))}
      </View>
      <Animated.ScrollView
        horizontal
        snapToInterval={cardW + gap}
        decelerationRate="fast"
        showsHorizontalScrollIndicator={false}
        onScroll={onScroll}
        onMomentumScrollEnd={(e) =>
          setAt(Math.round(e.nativeEvent.contentOffset.x / (cardW + gap)))
        }
        scrollEventThrottle={16}
        contentContainerStyle={{
          paddingHorizontal: (width - cardW) / 2,
          gap,
          paddingVertical: 12,
        }}
        testID="cover-flow"
      >
        {cols.map((col, i) => (
          <Flow
            key={col[0].id}
            i={i}
            x={x}
            span={cardW + gap}
            width={cardW}
            reports={col}
            onOpen={(id) => {
              onClose();
              router.push({ pathname: "/report/[id]", params: { id } });
            }}
          />
        ))}
      </Animated.ScrollView>
    </Sheet>
  );
}

function Flow({
  i,
  x,
  span,
  width,
  reports,
  onOpen,
}: {
  i: number;
  x: SharedValue<number>;
  span: number;
  width: number;
  reports: Report[];
  onOpen: (id: string) => void;
}) {
  const calm = useCalm();
  const a = useAnimatedStyle(() => {
    const d = interpolate(
      x.value,
      [(i - 1) * span, i * span, (i + 1) * span],
      [1, 0, 1],
      "clamp",
    );
    return calm
      ? { opacity: 1 - d * 0.35 }
      : {
          opacity: 1 - d * 0.35,
          transform: [{ scale: 1 - d * 0.12 }, { translateY: d * 14 }],
        };
  });
  return (
    <Animated.View style={[{ width, gap: 12 }, a]}>
      {reports.map((r) => (
        <FlowCard key={r.id} report={r} onPress={() => onOpen(r.id)} />
      ))}
    </Animated.View>
  );
}

function FlowCard({
  report,
  onPress,
}: {
  report: Report;
  onPress: () => void;
}) {
  const { inside } = useSession();
  const { scheme } = useTheme();
  const styles = useStyles();
  const acc = ACCENTS[sectionOf(report.id)];
  const ink = scheme === "dark" ? acc.inkDark : acc.inkLight;
  const h = HEADLINES[report.id];
  const f = inside.figures[report.id];
  const text = f?.kind === "value" && h ? figure(h.kind, f.value) : "—";
  return (
    <Spring
      onPress={onPress}
      style={[styles.flowCard, { shadowColor: acc.a }]}
      testID={`flow-${report.id}`}
    >
      <GlassSheen
        radius={24}
        blend={BLENDS[sectionOf(report.id)]}
        accent={ACCENTS[sectionOf(report.id)].a}
      />
      {scheme === "dark" && (
        <LinearGradient
          colors={[acc.a, acc.b]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={styles.flowGlow}
        />
      )}
      <Text
        style={[styles.flowCode, { color: ink, backgroundColor: `${acc.a}26` }]}
      >
        {report.code}
      </Text>
      <View style={styles.flowFig}>
        <Fit
          text={text}
          short={
            h?.kind === "money" &&
            f?.kind === "value" &&
            typeof f.value === "number"
              ? short(f.value)
              : null
          }
          size={22}
          style={styles.flowFigure}
        />
      </View>
      <Text style={styles.flowLabel} numberOfLines={1}>
        {h
          ? h.label.replace("{mode}", modeWord(inside.catalog?.options))
          : report.section}
      </Text>
      <Text style={styles.flowName} numberOfLines={1}>
        {report.name}
      </Text>
    </Spring>
  );
}

const useStyles = makeStyles((c) => ({
  fill: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  barWrap: { position: "absolute", left: 14, right: 14, alignItems: "center" },
  barHidden: { opacity: 0 },
  bar: {
    flexDirection: "row",
    width: "100%",
    maxWidth: 520,
    height: 68,
    borderRadius: 34,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: c.glassShadow,
    shadowOpacity: 0.25,
    shadowRadius: 20,
    shadowOffset: { width: 0, height: 10 },
    elevation: 10,
  },
  tab: { flex: 1, alignItems: "center", justifyContent: "center", gap: 4 },
  tabPill: {
    width: 46,
    height: 30,
    borderRadius: 15,
    alignItems: "center",
    justifyContent: "center",
  },
  tabPillOn: {
    backgroundColor: c.glassSolid,
    shadowColor: c.glow,
    shadowOpacity: 0.6,
    shadowRadius: 10,
    elevation: 3,
  },
  tabText: { color: c.muted, fontSize: 10, fontWeight: "600" },
  tabTextOn: { color: c.onSurface, fontWeight: "800" },
  orbBox: { position: "absolute", top: -34 }, // floats fully above the bar's top edge by half
  orbRim: {
    width: 70,
    height: 70,
    borderRadius: 35,
    padding: 3,
    overflow: "hidden",
    shadowColor: "#000000",
    shadowOpacity: 0.35,
    shadowRadius: 14,
    shadowOffset: { width: 0, height: 8 },
    elevation: 14,
  },
  orb: {
    flex: 1,
    borderRadius: 32,
    alignItems: "center",
    justifyContent: "center",
    overflow: "hidden",
  },
  orbIcon: { zIndex: 3, elevation: 3 },
  orbFill: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  orbShine: {
    position: "absolute",
    top: 3,
    left: 13,
    right: 13,
    height: 22,
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    borderBottomLeftRadius: 40,
    borderBottomRightRadius: 40,
  },
  radar: {
    position: "absolute",
    width: 64,
    height: 32,
    top: 0,
    borderTopLeftRadius: 32,
    borderTopRightRadius: 32,
    backgroundColor: "rgba(56,189,248,0.35)",
  },
  sheetTitle: {
    color: c.heading,
    fontSize: 22,
    fontWeight: "800",
    paddingHorizontal: 20,
  },
  segments: {
    flexDirection: "row",
    gap: 4,
    paddingHorizontal: 20,
    paddingTop: 10,
  },
  segment: { flex: 1, height: 3, borderRadius: 2, backgroundColor: c.border },
  segmentOn: { backgroundColor: c.glow },
  flowGlow: { position: "absolute", top: 0, left: 0, right: 0, height: 4 },
  flowCard: {
    minHeight: 150,
    borderRadius: 24,
    padding: 16,
    paddingTop: 18,
    gap: 4,
    overflow: "hidden",
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: c.glassShadow,
    shadowOpacity: 0.2,
    shadowRadius: 16,
    elevation: 6,
  },
  flowCode: {
    alignSelf: "flex-start",
    color: c.onBrandTertiary,
    backgroundColor: c.brandTertiary,
    fontSize: 11,
    fontWeight: "700",
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    overflow: "hidden",
  },
  flowFig: { marginTop: 12 },
  flowFigure: { color: c.onSurface, fontWeight: "800" },
  flowLabel: { color: c.muted, fontSize: 12, fontWeight: "600" },
  flowName: {
    color: c.onSurfaceSecondary,
    fontSize: 15,
    fontWeight: "700",
    marginTop: 6,
  },
}));
