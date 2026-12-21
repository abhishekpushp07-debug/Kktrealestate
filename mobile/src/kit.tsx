// AP-UI2 kit: the reference elements as small, light components (simulated glass; svg for rings / waves / beats).
import { BlurView } from "expo-blur";
import { LinearGradient } from "expo-linear-gradient";
import {
  type PropsWithChildren,
  type ReactNode,
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import {
  Modal,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  useWindowDimensions,
  View,
  type StyleProp,
  type ViewStyle,
} from "react-native";
import {
  Gesture,
  GestureDetector,
  GestureHandlerRootView,
} from "react-native-gesture-handler";
import Animated, {
  Easing,
  FadeInDown,
  FadeOutDown,
  interpolate,
  runOnJS,
  withDelay,
  useAnimatedStyle,
  useSharedValue,
  withRepeat,
  withSequence,
  withSpring,
  withTiming,
} from "react-native-reanimated";
import Svg, {
  Circle,
  Defs,
  LinearGradient as SvgGrad,
  Path,
  Polyline,
  RadialGradient,
  Rect,
  Stop,
} from "react-native-svg";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useCalm } from "./motion";
import { LiquidSwitch } from "./ui/liquid/LiquidSwitch";
import { LiquidSkin } from "./ui/liquid/Skin";
import { DAY_GLASS, DAY_TRACK, useDay } from "./ui/liquid/Controls";
import { LensDrop, tick, useNameTip } from "./ui/liquid/Orb";
import { makeStyles, useTheme } from "./theme";

const SPRING = { damping: 16, stiffness: 220 };

// Line icons (no icon font): home, money, sales, settings, grid, chevron, check, close, refresh, person.
const ICONS: Record<string, string> = {
  home: "M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
  money: "M6 4h12M6 9h12M9 4c5 0 5 10 0 10H6l8 7",
  sales: "M4 20V10M10 20V4M16 20v-7M22 20H2",
  settings:
    "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2",
  grid: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z",
  stock: "M3 21V8l9-5 9 5v13M9 21v-6h6v6",
  books:
    "M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z",
  chevron: "M9 5l7 7-7 7",
  cash: "M3 7h18v10H3zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM6 7v10M18 7v10",
  download: "M12 4v11M7 10l5 5 5-5M5 20h14",
  check: "M5 12l5 5 9-10",
  close: "M6 6l12 12M18 6L6 18",
  person: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c1-4 4-6 8-6s7 2 8 6",
};
export function Icon({
  name,
  size = 22,
  color,
}: {
  name: string;
  size?: number;
  color: string;
}) {
  return (
    <Svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke={color}
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <Path d={ICONS[name] ?? ICONS.grid} />
    </Svg>
  );
}

// Spring press 0.97 (dim only with reduced motion). The pressable itself animates, so layout styles apply.
const APressable = Animated.createAnimatedComponent(Pressable);
export function Spring(
  p: PropsWithChildren<{
    onPress?: () => void;
    style?: StyleProp<ViewStyle>;
    testID?: string;
    disabled?: boolean;
    label?: string; // AP-Q3: the words for an icon-only button
    tip?: ReturnType<typeof useNameTip>; // AP-UI7b (REQ-1847): an icon-only Spring says its name on a long press
  }>,
) {
  const calm = useCalm();
  const s = useSharedValue(1);
  const a = useAnimatedStyle(() => ({
    transform: [{ scale: s.value }],
    opacity: 0.75 + 0.25 * ((s.value - 0.97) / 0.03),
  }));
  const to = (v: number) => (s.value = calm ? v : withSpring(v, SPRING));
  return (
    <APressable
      onPress={p.onPress}
      onLongPress={p.tip?.onLongPress}
      delayLongPress={p.tip?.delayLongPress}
      onPressIn={() => to(0.97)}
      onPressOut={() => to(1)}
      testID={p.testID}
      disabled={p.disabled}
      accessibilityLabel={p.label}
      accessibilityRole={p.label ? "button" : undefined}
      style={[p.style, a]}
    >
      {p.children}
      {p.tip?.tip}
    </APressable>
  );
}

// The gradient glow pill (v1 "Get Started", v4).
export function GlowButton({
  label,
  onPress,
  testID,
  icon,
  tint,
}: {
  label: string;
  onPress: () => void;
  testID: string;
  icon?: string;
  tint?: [string, string]; // a section accent (AP-UI3); its text turns dark for contrast
}) {
  const { colors } = useTheme();
  const styles = useStyles();
  const ink = tint ? "#111827" : "#FFFFFF";
  return (
    <Spring
      onPress={onPress}
      testID={testID}
      style={[styles.glowWrap, tint && { shadowColor: tint[0] }]}
    >
      <LinearGradient
        colors={tint ?? [colors.pillA, colors.pillB]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.glow}
      >
        {icon && <Icon name={icon} size={18} color={ink} />}
        <Text style={[styles.glowText, { color: ink }]}>{label}</Text>
      </LinearGradient>
    </Spring>
  );
}

// A gradient ring; pct null = a full decorative ring (no guessed ratio).
let ringIds = 0; // unique gradient ids (SVG ids are page-global on web)
export function Ring({
  pct,
  size = 76,
  children,
  tint,
}: PropsWithChildren<{
  pct: number | null;
  size?: number;
  tint?: [string, string]; // the orb's own accent (AP-UI3)
}>) {
  const { colors } = useTheme();
  const r = size / 2 - 5;
  const c = 2 * Math.PI * r;
  const frac = pct === null ? 1 : Math.max(0, Math.min(1, pct / 100));
  const [gid] = useState(() => `ring${++ringIds}`);
  return (
    <View
      style={{
        width: size,
        height: size,
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Svg width={size} height={size} style={{ position: "absolute" }}>
        <Defs>
          <SvgGrad id={gid} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor={tint?.[0] ?? colors.ringA} />
            <Stop offset="0.5" stopColor={tint?.[1] ?? colors.ringB} />
            <Stop offset="1" stopColor={tint?.[0] ?? colors.ringC} />
          </SvgGrad>
        </Defs>
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={tint ? `${tint[0]}2E` : colors.ringTrack}
          strokeWidth={6}
          fill="none"
        />
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={`url(#${gid})`}
          strokeWidth={6}
          fill="none"
          strokeLinecap="round"
          strokeDasharray={`${c * frac} ${c}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />
      </Svg>
      {children}
    </View>
  );
}

// Wave bars from real values only (FIN-3 ageing buckets).
export function WaveBars({
  values,
  labels,
  tint,
}: {
  tint?: string;
  values: number[];
  labels: string[];
}) {
  const { colors } = useTheme();
  const styles = useStyles();
  const max = Math.max(...values, 1);
  return (
    <View style={styles.waves} testID="report-wave-bars">
      {values.map((v, i) => (
        <View key={labels[i]} style={styles.waveCol}>
          <Svg width={22} height={64}>
            <Rect
              x={2}
              y={64 - Math.max(3, (v / max) * 60)}
              width={18}
              height={Math.max(3, (v / max) * 60)}
              rx={9}
              fill={tint ?? colors.ringA}
              opacity={0.35 + 0.65 * (v / max)}
            />
          </Svg>
          <Text style={styles.waveLabel} numberOfLines={1}>
            {labels[i]}
          </Text>
        </View>
      ))}
    </View>
  );
}

// The heartbeat line: beating while the server answers, flat grey when offline.
export function Heartbeat({ alive }: { alive: boolean }) {
  const { colors } = useTheme();
  const calm = useCalm();
  const x = useSharedValue(0);
  useEffect(() => {
    if (alive && !calm)
      x.value = withRepeat(withTiming(1, { duration: 1600 }), -1, false);
  }, [alive, calm, x]);
  const a = useAnimatedStyle(() => ({
    opacity: alive ? 0.55 + 0.45 * Math.abs(Math.sin(x.value * Math.PI)) : 1,
  }));
  return (
    <Animated.View
      style={a}
      testID={alive ? "heartbeat-alive" : "heartbeat-flat"}
    >
      <Svg width={96} height={28}>
        <Polyline
          points={alive ? "0,14 30,14 38,4 46,24 54,14 96,14" : "0,14 96,14"}
          stroke={alive ? colors.live : colors.muted}
          strokeWidth={2}
          fill="none"
        />
      </Svg>
    </Animated.View>
  );
}

// The breathing live dot (amber = cached / offline).
export function LiveDot({ stale }: { stale: boolean }) {
  const { colors } = useTheme();
  const calm = useCalm();
  const b = useSharedValue(1);
  useEffect(() => {
    if (!calm)
      b.value = withRepeat(
        withSequence(
          withTiming(1.8, { duration: 900 }),
          withTiming(1, { duration: 900 }),
        ),
        -1,
      );
  }, [calm, b]);
  const halo = useAnimatedStyle(() => ({
    transform: [{ scale: b.value }],
    opacity: 1.9 - b.value,
  }));
  const c = stale ? colors.amber : colors.live;
  return (
    <View
      style={{
        width: 12,
        height: 12,
        alignItems: "center",
        justifyContent: "center",
      }}
      testID={stale ? "live-dot-stale" : "live-dot"}
    >
      <Animated.View
        style={[
          {
            position: "absolute",
            width: 12,
            height: 12,
            borderRadius: 6,
            backgroundColor: c,
          },
          halo,
        ]}
      />
      <View
        style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: c }}
      />
    </View>
  );
}

// Skeleton shimmer tile.
export function Skeleton({ style }: { style?: StyleProp<ViewStyle> }) {
  const styles = useStyles();
  const calm = useCalm();
  const o = useSharedValue(0.45);
  useEffect(() => {
    o.value = calm
      ? 0.6
      : withRepeat(withTiming(1, { duration: 700 }), -1, true);
  }, [calm, o]);
  const a = useAnimatedStyle(() => ({ opacity: o.value }));
  // AP-UI7 (REQ-1840): a glass skeleton row (rim + top light) with a soft shimmer band; still under reduce motion
  const sweep = useAnimatedStyle(() => ({ transform: [{ translateX: calm ? -400 : -200 + 600 * (o.value - 0.45) / 0.55 }] }));
  return (
    <Animated.View style={[styles.skeleton, styles.skelGlass, style, a]} testID="skeleton">
      <Animated.View style={[styles.skelSweep, sweep]}>
        <LinearGradient
          colors={["rgba(255,255,255,0)", "rgba(255,255,255,0.28)", "rgba(255,255,255,0)"]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={StyleSheet.absoluteFill}
        />
      </Animated.View>
    </Animated.View>
  );
}

// The segmented control with a sliding glass pill.
export function Segmented({
  items,
  value,
  onChange,
  testID,
  tint,
}: {
  tint?: string; // the section accent on the sliding pill (AP-UI3)
  items: { id: string; label: string }[];
  value: string;
  onChange: (id: string) => void;
  testID: string;
}) {
  const styles = useStyles();
  const calm = useCalm();
  const day = useDay(); // AP-UI7b (REQ-1846): Day = a soft grey track and a raised white glass drop
  const [w, setW] = useState(0);
  const i = Math.max(
    0,
    items.findIndex((t) => t.id === value),
  );
  const seg = w / Math.max(1, items.length);
  const base = StyleSheet.flatten(styles.segText)?.fontSize ?? 12;
  // AP-UI6 (REQ-1827): the active item is a thick clear glass drop that glides with a liquid stretch
  const stretch = useSharedValue(1);
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    if (!calm) stretch.value = withSequence(withTiming(1.22, { duration: 120 }), withSpring(1, SPRING));
  }, [i, calm, stretch]);
  const pill = useAnimatedStyle(
    () => ({
      width: seg - 6,
      transform: [{ translateX: calm ? i * seg : withSpring(i * seg, SPRING) }, { scaleX: stretch.value }, { scaleY: 2 - stretch.value }],
    }),
    [i, seg, calm],
  );
  return (
    <View
      style={[styles.seg, day && DAY_TRACK]}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
      testID={testID}
    >
      <LiquidSkin radius={22} strength={day ? 0.4 : 0.7} />
      {w > 0 && (
        <Animated.View
          style={[
            styles.segPill,
            day && DAY_GLASS,
            tint && { borderWidth: 1.5, borderColor: tint, shadowColor: tint },
            pill,
          ]}
        >
          <LensDrop radius={19} />
        </Animated.View>
      )}
      {items.map((t) => (
        <Pressable
          key={t.id}
          onPress={() => {
            if (t.id !== value) tick(); // AP-UI7 (REQ-1845): the lens drop moved → one light tick
            onChange(t.id);
          }}
          style={styles.segItem}
          testID={`${testID}-${t.id}`}
        >
          <Text
            style={[
              styles.segText,
              t.id === value && styles.segOn,
              seg > 0 && { fontSize: fitSize(base, seg - 8, t.label) },
              t.id === value && styles.segLens, // the drop magnifies the label under it
            ]}
            numberOfLines={1}
          >
            {t.label}
          </Text>
        </Pressable>
      ))}
    </View>
  );
}

// Shrinks a label to fit its segment (bold text is ~0.6 em per letter), never below 9.
const fitSize = (base: number, room: number, label: string) =>
  Math.max(9, Math.min(base, room / (label.length * 0.6)));

// A removable chip (×).
export function ChipX({
  label,
  onRemove,
  testID,
}: {
  label: string;
  onRemove?: () => void;
  testID: string;
}) {
  const styles = useStyles();
  const { colors } = useTheme();
  const day = useDay();
  const tip = useNameTip(`Remove ${label}`, "right");
  return (
    <View style={[styles.chipX, day && DAY_GLASS]} testID={testID}>
      <LiquidSkin radius={17} strength={0.6} />
      <Text style={styles.chipXText} numberOfLines={1}>
        {label}
      </Text>
      {onRemove && (
        <Pressable
          onPress={onRemove}
          onLongPress={tip.onLongPress}
          delayLongPress={tip.delayLongPress}
          hitSlop={10}
          style={[styles.chipXBtn, day && DAY_TRACK]}
          accessibilityRole="button"
          accessibilityLabel={`Remove ${label}`}
          testID={`${testID}-remove`}
        >
          <Icon name="close" size={12} color={colors.onSurface} />
          {tip.tip}
        </Pressable>
      )}
    </View>
  );
}

// The ± stepper with a glowing value (Cash-day's day).
export function Stepper({
  value,
  onMinus,
  onPlus,
  plusDisabled,
  testID,
  minusName = "Less",
  plusName = "More",
}: {
  value: string;
  onMinus: () => void;
  onPlus: () => void;
  plusDisabled?: boolean;
  testID: string;
  minusName?: string; // AP-UI7b (REQ-1847): the − / + buttons say their names on a long press
  plusName?: string;
}) {
  const styles = useStyles();
  const day = useDay();
  const minusTip = useNameTip(minusName, "left");
  const plusTip = useNameTip(plusName, "right");
  return (
    <View style={[styles.stepper, day && [DAY_GLASS, styles.stepperDay]]} testID={testID}>
      <Spring
        onPress={onMinus}
        style={[styles.stepBtn, day && DAY_TRACK]}
        label={minusName}
        tip={minusTip}
        testID={`${testID}-minus`}
      >
        <Text style={styles.stepSign}>−</Text>
      </Spring>
      <Text style={styles.stepValue} testID={`${testID}-value`}>
        {value}
      </Text>
      <Spring
        onPress={onPlus}
        style={[styles.stepBtn, day && DAY_TRACK, plusDisabled && styles.dim]}
        disabled={plusDisabled}
        label={plusName}
        tip={plusTip}
        testID={`${testID}-plus`}
      >
        <Text style={styles.stepSign}>+</Text>
      </Spring>
    </View>
  );
}

// The step track: one dot per loaded page, the last one glowing; "+" while more remain.
export function StepTrack({
  pages,
  more,
  testID,
}: {
  pages: number;
  more: boolean;
  testID: string;
}) {
  const styles = useStyles();
  return (
    <View style={styles.track} testID={testID}>
      {Array.from({ length: pages }, (_, i) => (
        <View key={i} style={styles.trackStep}>
          {i > 0 && <View style={styles.trackLine} />}
          <View style={[styles.trackDot, i === pages - 1 && styles.trackOn]}>
            <Text style={styles.trackNum}>{i + 1}</Text>
          </View>
        </View>
      ))}
      {more && <Text style={styles.trackMore}> ··· more</Text>}
    </View>
  );
}

// Glass toasts (module store; one host in the layout).
type ToastT = { id: number; text: string; icon: string };
let toasts: ToastT[] = [];
const subs = new Set<() => void>();
const emit = () => subs.forEach((f) => f());
export function toast(text: string, icon = "check") {
  const t = { id: Date.now() + Math.random(), text, icon };
  toasts = [...toasts, t].slice(-3); // AP-UI7b (JRN-1220): two quick toasts stack (≤ 3); each leaves on its own time
  emit();
  setTimeout(() => dismiss(t.id), 2600);
}
const dismiss = (id: number) => {
  toasts = toasts.filter((t) => t.id !== id);
  emit();
};
export function ToastHost() {
  const list = useSyncExternalStore(
    (f) => (subs.add(f), () => void subs.delete(f)),
    () => toasts,
    () => toasts,
  );
  const styles = useStyles();
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  return (
    <View
      style={[styles.toastHost, { bottom: insets.bottom + 124 }]}
      pointerEvents="box-none"
    >
      {list.slice(-3).map((t) => ( // AP-UI7 (REQ-1842): glass toasts stack, each keeps its own timing
        <Animated.View
          key={t.id}
          entering={FadeInDown.duration(220)}
          exiting={FadeOutDown.duration(180)}
          style={styles.toast}
          testID="toast"
        >
          <View style={styles.toastIcon}>
            {t.icon === "wait" ? (
              <RingDots color="#FFFFFF" size={16} />
            ) : (
              <Icon name={t.icon} size={14} color="#FFFFFF" />
            )}
          </View>
          <Text style={styles.toastText}>{t.text}</Text>
          <ToastClose onPress={() => dismiss(t.id)} color={colors.muted} />
          <ToastLine />
        </Animated.View>
      ))}
    </View>
  );
}
// The toast's ✕ is icon-only: a long press says its name (REQ-1847); a tap closes it as before.
function ToastClose({ onPress, color }: { onPress: () => void; color: string }) {
  const tip = useNameTip("Close message", "right", true);
  return (
    <Pressable
      onPress={onPress}
      onLongPress={tip.onLongPress}
      delayLongPress={tip.delayLongPress}
      hitSlop={10}
      accessibilityRole="button"
      accessibilityLabel="Close message"
      testID="toast-close"
    >
      <Icon name="close" size={14} color={color} />
      {tip.tip}
    </Pressable>
  );
}
function ToastLine() {
  const styles = useStyles();
  const w = useSharedValue(1);
  useEffect(() => {
    w.value = withTiming(0, { duration: 2600 });
  }, [w]);
  const a = useAnimatedStyle(() => ({ transform: [{ scaleX: w.value }] }));
  return <Animated.View style={[styles.toastLine, a]} />;
}

// Open sheets hide the floating bar (never a ghosted bar through a sheet).
let openSheets = 0;
const sheetSubs = new Set<() => void>();
const bump = (d: number) => {
  openSheets += d;
  sheetSubs.forEach((f) => f());
};
export const useSheetOpen = () =>
  useSyncExternalStore(
    (f) => (sheetSubs.add(f), () => void sheetSubs.delete(f)),
    () => openSheets > 0,
    () => openSheets > 0,
  );
export function useHideBar() {
  useEffect(() => {
    bump(1);
    return () => bump(-1);
  }, []);
}

// A card's place on screen: the sheet morphs out of it and folds back into it.
export type Origin = { x: number; y: number; w: number; h: number };
const SHEET_SPRING = { damping: 20, stiffness: 190, mass: 0.9 };

// A bottom sheet. With `from` it unfolds out of the tapped card (scales + moves from the card's rect);
// without, it springs up. Drag down (or tap outside / back) folds it away. Reduced motion: a fade.
export function Sheet({
  onClose,
  children,
  testID,
  from,
}: {
  onClose: () => void;
  children: ReactNode;
  testID: string;
  from?: Origin | null;
}) {
  const styles = useStyles();
  const { scheme } = useTheme();
  const calm = useCalm();
  const insets = useSafeAreaInsets();
  const { width: W, height: H } = useWindowDimensions();
  const [h, setH] = useState(0);
  const p = useSharedValue(0);
  const drag = useSharedValue(0);
  useHideBar();
  useEffect(() => {
    if (!h) return;
    p.value = calm
      ? withTiming(1, { duration: 200 })
      : withSpring(1, SHEET_SPRING);
  }, [h, calm, p]);
  const close = () => {
    drag.value = withTiming(0, { duration: 200 });
    p.value = withTiming(
      0,
      { duration: calm ? 150 : 260, easing: Easing.in(Easing.cubic) },
      (done) => {
        if (done) runOnJS(onClose)();
      },
    );
  };
  const pan = Gesture.Pan()
    .onUpdate((e) => {
      drag.value = Math.max(0, e.translationY);
    })
    .onEnd((e) => {
      if (e.translationY > 110 || e.velocityY > 900) runOnJS(close)();
      else drag.value = withSpring(0, SPRING);
    });
  const o = from && !calm ? from : null;
  const a = useAnimatedStyle(() => {
    if (!h) return { opacity: 0 };
    const t = p.value;
    if (calm) return { opacity: t, transform: [{ translateY: drag.value }] };
    if (!o)
      return {
        opacity: 1,
        transform: [{ translateY: (1 - t) * h + drag.value }],
      };
    const top0 = H - h; // the sheet's resting top
    const top = o.y + (top0 - o.y) * t; // the top edge moves from the card (a downward unfold)
    const ht = o.h + (h - o.h) * t;
    const left = o.x * (1 - t);
    const wt = o.w + (W - o.w) * t;
    return {
      opacity: 1,
      transform: [
        { translateX: left + wt / 2 - W / 2 },
        { translateY: top + ht / 2 - (top0 + h / 2) + drag.value },
        { scaleX: wt / W },
        { scaleY: ht / h },
      ],
    };
  });
  const inner = useAnimatedStyle(() => ({
    opacity: o ? interpolate(p.value, [0.55, 1], [0, 1], "clamp") : 1,
  }));
  const scrim = useAnimatedStyle(() => ({ opacity: p.value }));
  return (
    <Modal
      transparent
      visible
      animationType="none"
      onRequestClose={close}
      statusBarTranslucent
    >
      <GestureHandlerRootView style={{ flex: 1 }}>
        <View style={styles.sheetWrap} testID={`${testID}-scrim`}>
          <Animated.View style={[styles.sheetScrim, scrim]} />
          <Pressable
            style={{ flex: 1 }}
            onPress={close}
            accessibilityRole="button"
            accessibilityLabel="Close"
            testID={`${testID}-backdrop`}
          />
          <Animated.View
            style={[styles.sheet, { paddingBottom: insets.bottom + 16 }, a]}
            onLayout={(e) => !h && setH(e.nativeEvent.layout.height)}
            testID={testID}
          >
            <BlurView intensity={40} tint={scheme} style={styles.sheetBlur} />
            <LiquidSkin radius={28} />
            <Animated.View style={inner}>
              <GestureDetector gesture={pan}>
                <View style={styles.grabZone} testID={`${testID}-grab`}>
                  <View style={styles.grab} />
                </View>
              </GestureDetector>
              {children}
            </Animated.View>
          </Animated.View>
        </View>
      </GestureHandlerRootView>
    </Modal>
  );
}

// An accent bubble (AP-UI3): a glossy gradient disc in the section colours with a white icon and a soft highlight.
export function AccentBubble({
  icon,
  tint,
  size = 50,
}: {
  icon: string;
  tint: [string, string];
  size?: number;
}) {
  const styles = useStyles();
  return (
    <View
      style={[
        styles.bubble,
        {
          width: size,
          height: size,
          borderRadius: size / 2,
          shadowColor: tint[0],
        },
      ]}
    >
      <LinearGradient
        colors={tint}
        start={{ x: 0.2, y: 0 }}
        end={{ x: 0.8, y: 1 }}
        style={[StyleSheet.absoluteFill, { borderRadius: size / 2 }]}
      />
      <LinearGradient
        colors={["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"]}
        start={{ x: 0.3, y: 0 }}
        end={{ x: 0.5, y: 0.6 }}
        style={[StyleSheet.absoluteFill, { borderRadius: size / 2 }]}
      />
      <View style={styles.discInner}>
        <Icon name={icon} size={size * 0.44} color="#FFFFFF" />
      </View>
    </View>
  );
}

// A frosted glass disc (orb faces, icon bubbles): a soft radial highlight top-left, a thin rim, content centred.
let discIds = 0;
export function GlassDisc({
  size,
  children,
  testID,
}: PropsWithChildren<{ size: number; testID?: string }>) {
  const { colors } = useTheme();
  const styles = useStyles();
  const [id] = useState(() => `disc${++discIds}`);
  return (
    <View
      style={[
        styles.disc,
        { width: size, height: size, borderRadius: size / 2 },
      ]}
      testID={testID}
    >
      <Svg width={size} height={size} style={{ position: "absolute" }}>
        <Defs>
          {/* AP-UI6: a clear glass bubble — a near-clear core, a bright refracting edge */}
          <RadialGradient id={id} cx="50%" cy="46%" r="54%">
            <Stop offset="0" stopColor={colors.discHi} stopOpacity={0.5} />
            <Stop offset="0.62" stopColor={colors.discBase} stopOpacity={0.62} />
            <Stop offset="1" stopColor={colors.discEdge} stopOpacity={0.95} />
          </RadialGradient>
          <SvgGrad id={`${id}i`} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#7FE7FF" />
            <Stop offset="0.36" stopColor="#FF9AD5" />
            <Stop offset="0.68" stopColor="#B79CFF" />
            <Stop offset="1" stopColor="#FFD58A" />
          </SvgGrad>
        </Defs>
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={size / 2 - 1}
          fill={`url(#${id})`}
          stroke={colors.discRim}
          strokeWidth={1.2}
        />
        {/* AP-UI5 lens: the iridescent rim, a crescent and a specular point */}
        <Circle cx={size / 2} cy={size / 2} r={size / 2 - 1.6} fill="none" stroke={`url(#${id}i)`} strokeWidth={1.3} strokeOpacity={0.85} />
        <Path
          d={`M${size * 0.16} ${size * 0.44} A${size * 0.34} ${size * 0.34} 0 0 1 ${size * 0.44} ${size * 0.16}`}
          stroke="#FFFFFF"
          strokeOpacity={0.9}
          strokeWidth={2}
          strokeLinecap="round"
          fill="none"
        />
        <Circle cx={size * 0.7} cy={size * 0.74} r={1.3} fill="#FFFFFF" fillOpacity={0.75} />
      </Svg>
      <View style={[styles.discInner, { transform: [{ scale: 1.1 }] }]}>{children}</View>
    </View>
  );
}

// Pulse dots (v2): three dots breathing in turn, for small waits. Still dots under reduced motion.
export function PulseDots({
  color,
  size = 6,
  testID = "pulse-dots",
}: {
  color: string;
  size?: number;
  testID?: string;
}) {
  return (
    <View
      style={{ flexDirection: "row", gap: size * 0.8, alignItems: "center" }}
      testID={testID}
    >
      {[0, 1, 2].map((i) => (
        <PulseDot key={i} i={i} color={color} size={size} />
      ))}
    </View>
  );
}
function PulseDot({
  i,
  color,
  size,
}: {
  i: number;
  color: string;
  size: number;
}) {
  const calm = useCalm();
  const v = useSharedValue(0.35);
  useEffect(() => {
    if (calm) return;
    v.value = withDelay(
      i * 160,
      withRepeat(
        withSequence(
          withTiming(1, { duration: 320 }),
          withTiming(0.35, { duration: 320 }),
        ),
        -1,
      ),
    );
  }, [calm, i, v]);
  const a = useAnimatedStyle(() => ({
    opacity: calm ? 0.7 : v.value,
    transform: [{ scale: calm ? 1 : 0.7 + v.value * 0.4 }],
  }));
  return (
    <Animated.View
      style={[
        {
          width: size,
          height: size,
          borderRadius: size / 2,
          backgroundColor: color,
        },
        a,
      ]}
    />
  );
}

// Ring dots (v2): eight dots on a turning ring, for a wait inside a button or a toast.
export function RingDots({
  color,
  size = 18,
}: {
  color: string;
  size?: number;
}) {
  const calm = useCalm();
  const r = useSharedValue(0);
  useEffect(() => {
    if (!calm)
      r.value = withRepeat(
        withTiming(1, { duration: 900, easing: Easing.linear }),
        -1,
        false,
      );
  }, [calm, r]);
  const a = useAnimatedStyle(() => ({
    transform: [{ rotate: `${r.value * 360}deg` }],
  }));
  const d = Math.max(2, size / 6);
  return (
    <Animated.View
      style={[{ width: size, height: size }, a]}
      testID="ring-dots"
    >
      {Array.from({ length: 8 }, (_, k) => {
        const ang = (k / 8) * 2 * Math.PI;
        return (
          <View
            key={k}
            style={{
              position: "absolute",
              width: d,
              height: d,
              borderRadius: d / 2,
              backgroundColor: color,
              opacity: 0.25 + (k / 8) * 0.75,
              left: size / 2 + Math.cos(ang) * (size / 2 - d / 2) - d / 2,
              top: size / 2 + Math.sin(ang) * (size / 2 - d / 2) - d / 2,
            }}
          />
        );
      })}
    </Animated.View>
  );
}

// The "Done ✓" pill (v4): a gradient pill that pops in; used for a finished step.
export function DonePill({
  label = "Done",
  testID = "done-pill",
}: {
  label?: string;
  testID?: string;
}) {
  const { colors } = useTheme();
  const styles = useStyles();
  const calm = useCalm();
  const s = useSharedValue(calm ? 1 : 0.6);
  useEffect(() => {
    if (!calm) s.value = withSpring(1, SPRING);
  }, [calm, s]);
  const a = useAnimatedStyle(() => ({
    transform: [{ scale: s.value }],
    opacity: calm ? 1 : Math.min(1, s.value * 1.6 - 0.6),
  }));
  return (
    <Animated.View style={[styles.done, a]} testID={testID}>
      <LinearGradient
        colors={[colors.pillA, colors.pillB]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.doneFill}
      />
      <Text style={styles.doneText}>{`${label} ✓`}</Text>
    </Animated.View>
  );
}

// A glossy toggle. AP-UI5: the Liquid Switch look (src/ui/liquid); the same on/onChange contract.
export function Toggle({
  on,
  onChange,
  testID,
  label,
}: {
  on: boolean;
  onChange: (v: boolean) => void;
  testID: string;
  label?: string;
}) {
  return <LiquidSwitch on={on} onChange={onChange} testID={testID} label={label} />;
}

const useStyles = makeStyles((c) => ({
  glowWrap: {
    borderRadius: 26,
    shadowColor: c.glow,
    shadowOpacity: 0.55,
    shadowRadius: 16,
    shadowOffset: { width: 0, height: 6 },
    elevation: 6,
  },
  glow: {
    minHeight: 48,
    borderRadius: 26,
    paddingHorizontal: 22,
    flexDirection: "row",
    gap: 8,
    alignItems: "center",
    justifyContent: "center",
  },
  glowText: { color: "#FFFFFF", fontSize: 15, fontWeight: "700" },
  waves: {
    flexDirection: "row",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingTop: 12,
  },
  waveCol: { alignItems: "center", gap: 4, flex: 1 },
  waveLabel: { color: c.onSurfaceTertiary, fontSize: 10, fontWeight: "600" },
  skeleton: { borderRadius: 12, backgroundColor: c.surfaceTertiary },
  seg: {
    flexDirection: "row",
    borderRadius: 22,
    padding: 3,
    backgroundColor: c.glass,
    borderWidth: 1,
    borderColor: c.glassBorder,
    marginHorizontal: 16,
    marginBottom: 12,
  },
  segPill: {
    position: "absolute",
    top: 3,
    bottom: 3,
    left: 3,
    borderRadius: 19,
    backgroundColor: c.surfaceSecondary,
    shadowColor: c.glow,
    shadowOpacity: 0.35,
    shadowRadius: 8,
    elevation: 2,
  },
  segItem: {
    flex: 1,
    minHeight: 44, // AP-Q3: tap targets ≥ 44
    alignItems: "center",
    justifyContent: "center",
  },
  segText: { color: c.onSurfaceTertiary, fontSize: 12, fontWeight: "600" },
  segOn: { color: c.onSurface, fontWeight: "800" },
  segLens: { transform: [{ scale: 1.1 }] },
  chipX: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    minHeight: 34,
    paddingLeft: 12,
    paddingRight: 6,
    borderRadius: 17,
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  chipXText: {
    color: c.onSurface,
    fontSize: 12,
    fontWeight: "600",
    maxWidth: 180,
  },
  chipXBtn: {
    width: 24,
    height: 24,
    borderRadius: 12,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.surfaceTertiary,
  },
  stepper: {
    flexDirection: "row",
    alignItems: "center",
    gap: 14,
    alignSelf: "center",
    paddingVertical: 8,
  },
  stepperDay: { borderRadius: 30, paddingHorizontal: 8 },
  stepBtn: {
    width: 44,
    height: 44,
    borderRadius: 22,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  stepSign: { color: c.onSurface, fontSize: 22, fontWeight: "700" },
  stepValue: {
    color: c.onSurface,
    fontSize: 18,
    fontWeight: "800",
    textShadowColor: c.glow,
    textShadowRadius: 12,
    minWidth: 130,
    textAlign: "center",
  },
  dim: { opacity: 0.4 },
  track: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 16,
    paddingVertical: 8,
    flexWrap: "wrap",
  },
  trackStep: { flexDirection: "row", alignItems: "center" },
  trackLine: { width: 18, height: 2, backgroundColor: c.borderStrong },
  trackDot: {
    width: 24,
    height: 24,
    borderRadius: 12,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.borderStrong,
  },
  trackOn: {
    backgroundColor: c.pillA,
    borderColor: c.glow,
    shadowColor: c.glow,
    shadowOpacity: 0.6,
    shadowRadius: 8,
  },
  trackNum: { color: c.onSurface, fontSize: 10, fontWeight: "800" },
  trackMore: { color: c.muted, fontSize: 12 },
  toastHost: {
    position: "absolute",
    left: 16,
    right: 16,
    bottom: 116,
    gap: 8,
    alignItems: "center",
  },
  skelGlass: { overflow: "hidden", borderWidth: StyleSheet.hairlineWidth * 2, borderColor: "rgba(255,255,255,0.45)", borderTopColor: "rgba(255,255,255,0.8)" },
  skelSweep: { position: "absolute", top: 0, bottom: 0, width: 160 },
  toast: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
    paddingHorizontal: 14,
    paddingVertical: 12,
    borderRadius: 18,
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
    maxWidth: 420,
    width: "100%",
    overflow: "hidden",
    shadowColor: c.glassShadow,
    shadowOpacity: 0.2,
    shadowRadius: 14,
    elevation: 5,
  },
  toastIcon: {
    width: 24,
    height: 24,
    borderRadius: 12,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.pillA,
  },
  toastText: { flex: 1, color: c.onGlass, fontSize: 13, fontWeight: "600" },
  toastLine: {
    position: "absolute",
    left: 0,
    right: 0,
    bottom: 0,
    height: 3,
    backgroundColor: c.glow,
    transformOrigin: "left",
  },
  sheetWrap: { flex: 1, justifyContent: "flex-end" },
  sheetScrim: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: c.scrim,
  },
  sheetBlur: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  bubble: {
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1.5,
    borderColor: "rgba(255,255,255,0.7)",
    shadowOpacity: 0.45,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 6 },
    elevation: 5,
  },
  disc: {
    alignItems: "center",
    justifyContent: "center",
    shadowColor: c.glassShadow,
    shadowOpacity: 0.22,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
    elevation: 4,
  },
  discInner: {
    zIndex: 1,
    alignItems: "center",
    justifyContent: "center",
    alignSelf: "stretch",
  },
  done: {
    alignSelf: "center",
    minHeight: 44,
    paddingHorizontal: 26,
    borderRadius: 22,
    overflow: "hidden",
    alignItems: "center",
    justifyContent: "center",
    shadowColor: c.glow,
    shadowOpacity: 0.55,
    shadowRadius: 16,
    elevation: 8,
  },
  doneFill: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0 },
  doneText: { color: "#FFFFFF", fontSize: 16, fontWeight: "800" },
  sheet: {
    backgroundColor: c.glassSolid,
    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    maxHeight: "86%",
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  grabZone: { alignItems: "center", paddingVertical: 12 },
  grab: {
    width: 44,
    height: 5,
    borderRadius: 3,
    backgroundColor: c.borderStrong,
  },
  toggle: {
    width: 52,
    height: 30,
    borderRadius: 15,
    padding: 3,
    backgroundColor: c.surfaceTertiary,
    borderWidth: 1,
    borderColor: c.borderStrong,
  },
  toggleOn: { backgroundColor: c.pillA, borderColor: c.glow },
  knob: {
    width: 22,
    height: 22,
    borderRadius: 11,
    backgroundColor: "#FFFFFF",
    shadowColor: "#000",
    shadowOpacity: 0.25,
    shadowRadius: 4,
    elevation: 2,
  },
}));

// The 6-box passcode (link form only, never the cover): an invisible input under six glass boxes.
export function PinBoxes({
  value,
  onChange,
  testID,
}: {
  value: string;
  onChange: (v: string) => void;
  testID: string;
}) {
  const styles = useKit2();
  const [focus, setFocus] = useState(false);
  return (
    <View style={styles.pinRow}>
      {Array.from({ length: 6 }, (_, i) => (
        <View
          key={i}
          style={[
            styles.pinBox,
            focus && i === Math.min(value.length, 5) && styles.pinOn,
          ]}
        >
          <Text style={styles.pinDot}>{value[i] ? "•" : ""}</Text>
        </View>
      ))}
      <TextInput
        value={value}
        onChangeText={(t) => onChange(t.replace(/\D/g, "").slice(0, 6))}
        onFocus={() => setFocus(true)}
        onBlur={() => setFocus(false)}
        keyboardType="number-pad"
        secureTextEntry
        maxLength={6}
        caretHidden
        style={styles.pinInput}
        testID={testID}
      />
    </View>
  );
}

// The scan ring (v3 fingerprint / v2 Face ID) while the owner approves.
export function ScanRing() {
  const { colors } = useTheme();
  const calm = useCalm();
  const r = useSharedValue(0);
  useEffect(() => {
    if (!calm)
      r.value = withRepeat(withTiming(1, { duration: 1400 }), -1, false);
  }, [calm, r]);
  const spin = useAnimatedStyle(() => ({
    transform: [{ rotate: `${r.value * 360}deg` }],
  }));
  const pulse = useAnimatedStyle(() => ({
    opacity: calm ? 1 : 0.4 + 0.6 * Math.abs(Math.sin(r.value * Math.PI)),
  }));
  return (
    <View
      style={{
        width: 120,
        height: 120,
        alignSelf: "center",
        alignItems: "center",
        justifyContent: "center",
      }}
      testID="scan-ring"
    >
      <Animated.View
        style={[styles2.scanHalo, { shadowColor: colors.glow }, pulse]}
      />
      <Animated.View style={[{ position: "absolute" }, spin]}>
        <Svg width={120} height={120}>
          <Defs>
            <SvgGrad id="scanArc" x1="0" y1="0" x2="1" y2="1">
              <Stop offset="0" stopColor={colors.ringA} />
              <Stop offset="0.5" stopColor={colors.ringB} />
              <Stop offset="1" stopColor={colors.ringC} />
            </SvgGrad>
          </Defs>
          <Circle
            cx={60}
            cy={60}
            r={52}
            stroke={colors.border}
            strokeWidth={4}
            fill="none"
          />
          <Circle
            cx={60}
            cy={60}
            r={52}
            stroke="url(#scanArc)"
            strokeWidth={5}
            fill="none"
            strokeLinecap="round"
            strokeDasharray="110 220"
          />
        </Svg>
      </Animated.View>
      <GlassDisc size={84}>
        <Animated.View style={pulse}>
          <Svg
            width={50}
            height={50}
            viewBox="0 0 24 24"
            fill="none"
            stroke={colors.heading}
            strokeWidth={1.6}
            strokeLinecap="round"
          >
            <Path d="M12 4a7 7 0 0 0-7 7v2M19 11a7 7 0 0 0-3-5.7M8 20c1-2 1.5-4 1.5-7a2.5 2.5 0 0 1 5 0c0 3-.5 5-1.5 8M12 12.5c0 3-.6 5.5-2 8M17 14c0 2-.3 3.6-.8 5" />
          </Svg>
        </Animated.View>
      </GlassDisc>
    </View>
  );
}

const useKit2 = makeStyles((c) => ({
  pinRow: {
    flexDirection: "row",
    gap: 8,
    justifyContent: "space-between",
    marginVertical: 4,
  },
  pinBox: {
    flex: 1,
    height: 56,
    maxWidth: 54,
    borderRadius: 16,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: c.glassShadow,
    shadowOpacity: 0.14,
    shadowRadius: 10,
    shadowOffset: { width: 0, height: 4 },
    elevation: 2,
  },
  pinOn: {
    borderWidth: 1.5,
    borderColor: "#3B82F6", // v3: the active box glows blue
    shadowColor: "#3B82F6",
    shadowOpacity: 0.65,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 0 },
    elevation: 6,
  },
  pinDot: { color: c.onSurface, fontSize: 26, fontWeight: "800" },
  pinInput: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    opacity: 0.02,
    color: "transparent",
  },
}));

const styles2 = StyleSheet.create({
  scanHalo: {
    position: "absolute",
    width: 104,
    height: 104,
    borderRadius: 52,
    backgroundColor: "rgba(139,124,255,0.14)",
    shadowOpacity: 0.8,
    shadowRadius: 24,
    shadowOffset: { width: 0, height: 0 },
    elevation: 0,
  },
});
