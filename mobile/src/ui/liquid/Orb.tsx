// AP-UI6 "Aurora Liquid Orbs" (REQ-1825…1829): the liquid orb, the jelly pill and the lens-drop skin. Original
// SVG art (no image asset): a clear sphere with a thick refracting rim, a crescent specular, glowing liquid with
// two phase-shifted waves, rising bubbles and a soft colour glow under it. Moving parts are transforms/opacity on
// the UI thread driven by ONE shared clock that runs only while a live orb is mounted on a focused screen.
import * as Haptics from "expo-haptics";
import { useIsFocused } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { memo, type ReactNode, useEffect, useMemo, useState } from "react";
import { Platform, StyleSheet, Text, View } from "react-native";
import Animated, {
  cancelAnimation,
  Easing,
  FadeIn,
  FadeOut,
  makeMutable,
  ReduceMotion,
  useAnimatedStyle,
  withRepeat,
  withTiming,
} from "react-native-reanimated";
import Svg, { Circle, Defs, Ellipse, LinearGradient as Grad, Path, RadialGradient, Rect, Stop } from "react-native-svg";

import { useCalm } from "../../motion";
import { nextId } from "./tokens";

// AP-UI7 (REQ-1845): one light haptic tick (lens drop change, Home folder open). No-op on the web.
export const tick = () => {
  if (Platform.OS !== "web") void Haptics.selectionAsync().catch(() => undefined);
};

// AP-UI7 (REQ-1847/1848): an icon-only button says its name in a small glass pill on a long press (≈ 1.5 s, then
// it fades). A tap is untouched (onPress stays as it was).
// at: which edge the pill lines up with ("left" for a button on the left, "right" on the right edge, "center");
// above: the pill sits over the button (a button near the bottom). The pill box is wider than the button, so the
// name never wraps or gets cut.
export function useNameTip(name: string, at: "left" | "right" | "center" = "left", above = false) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (!on) return;
    const t = setTimeout(() => setOn(false), 1500);
    return () => clearTimeout(t);
  }, [on]);
  const tip = on ? (
    <Animated.View
      entering={FadeIn.duration(150)}
      exiting={FadeOut.duration(250)}
      style={[st.tipBox, above ? st.tipAbove : st.tipBelow, at === "left" ? st.tipLeft : at === "right" ? st.tipRight : st.tipCenter]}
      pointerEvents="none"
    >
      <View style={st.tip} testID="name-tip">
        <Text style={st.tipText}>{name}</Text>
      </View>
    </Animated.View>
  ) : null;
  return { onLongPress: () => setOn(true), delayLongPress: 450, tip };
}

// [deep, bright, glow] per Home folder and per report segment (REQ-1825/1826)
export const ORB: Record<string, [string, string, string]> = {
  money: ["#A16207", "#FFD166", "#FFC94D"], // gold
  cash: ["#C2410C", "#FDBA74", "#FB923C"], // amber
  sales: ["#15803D", "#5EF08F", "#34D399"], // green
  stock: ["#1D4ED8", "#6CB8FF", "#38BDF8"], // blue
  books: ["#6D28D9", "#B79CFF", "#8B5CF6"], // violet
  universal: ["#BE185D", "#F9A8D4", "#EC4899"], // magenta
  other: ["#0F766E", "#6EF0DA", "#2DD4BF"], // teal
  deal: ["#A16207", "#FFD166", "#FFC94D"],
  billing: ["#1D4ED8", "#6CB8FF", "#38BDF8"],
  received: ["#15803D", "#5EF08F", "#34D399"],
  due: ["#BE123C", "#FF8FA3", "#F43F5E"],
  counts: ["#0F766E", "#6EF0DA", "#2DD4BF"],
  progress: ["#6D28D9", "#B79CFF", "#8B5CF6"],
};
export const orbOf = (id: string) => ORB[id.toLowerCase()] ?? ORB.other;

const WAVE_MS = 2600;
const clock = makeMutable(0);
let live = 0;
// One clock for every orb: starts with the first live orb, stops with the last (orbs on a hidden screen don't count).
function useOrbClock(on: boolean) {
  useEffect(() => {
    if (!on) return;
    if (live++ === 0)
      clock.value = withRepeat(withTiming(1, { duration: WAVE_MS, easing: Easing.linear, reduceMotion: ReduceMotion.Never }), -1, false);
    return () => {
      if (--live === 0) cancelAnimation(clock);
    };
  }, [on]);
}

function wavePath(w: number, per: number, a: number, h: number) {
  let d = "";
  for (let x = 0; x <= w + 0.1; x += Math.max(2, per / 12)) d += `${x ? "L" : "M"}${x.toFixed(1)} ${(a + a * Math.sin((2 * Math.PI * x) / per)).toFixed(2)} `;
  return { line: d, fill: `${d}L${w} ${h} L0 ${h} Z` };
}

const BUB = [
  { x: 0.34, s: 0.07, o: 0 },
  { x: 0.58, s: 0.05, o: 0.4 },
  { x: 0.7, s: 0.06, o: 0.72 },
];

export const LiquidOrb = memo(function LiquidOrb({
  size,
  tint,
  icon,
  level = 0.55, // decorative unless the screen shows a server % (REQ-1829)
  animate = false,
  testID,
}: {
  size: number;
  tint: [string, string, string];
  icon?: ReactNode;
  level?: number;
  animate?: boolean;
  testID?: string;
}) {
  const calm = useCalm();
  const focused = useIsFocused();
  const on = animate && !calm && focused;
  useOrbClock(on);
  const [id] = useState(() => nextId("orb"));
  const [deep, bright, glow] = tint;
  const a = size * 0.045;
  const per = size * 0.75;
  const wv = useMemo(() => wavePath(size + per, per, a, size), [size, per, a]);
  const top = (1 - Math.max(0.05, Math.min(1, level))) * size - a;
  const front = useAnimatedStyle(() => ({ transform: [{ translateX: on ? -per * clock.value : -per * 0.3 }] }));
  const back = useAnimatedStyle(() => ({ transform: [{ translateX: on ? -per + per * clock.value : -per * 0.7 }] }));
  return (
    <View style={{ width: size, height: size * 1.14 }} testID={testID} pointerEvents="none">
      <Svg width={size} height={size * 0.36} style={[st.abs, { top: size * 0.84 }]}>
        <Defs>
          <RadialGradient id={`${id}g`} cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor={glow} stopOpacity={0.55} />
            <Stop offset="1" stopColor={glow} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Ellipse cx={size / 2} cy={size * 0.16} rx={size * 0.5} ry={size * 0.16} fill={`url(#${id}g)`} />
      </Svg>
      <View style={[st.ball, { width: size, height: size, borderRadius: size / 2 }]}>
        <View style={[st.abs, { left: 0, top, width: size + per, height: size + a * 2 }]}>
          <Animated.View style={[st.abs, back]}>
            <Svg width={size + per} height={size + 2 * a}>
              <Path d={wv.fill} fill={bright} fillOpacity={0.45} />
            </Svg>
          </Animated.View>
          <Animated.View style={[st.abs, front]}>
            <Svg width={size + per} height={size + 2 * a}>
              <Defs>
                <Grad id={`${id}l`} x1="0" y1="0" x2="0" y2="1">
                  <Stop offset="0" stopColor={bright} stopOpacity={0.98} />
                  <Stop offset="0.55" stopColor={glow} stopOpacity={0.92} />
                  <Stop offset="1" stopColor={deep} stopOpacity={1} />
                </Grad>
              </Defs>
              <Path d={wv.fill} fill={`url(#${id}l)`} />
              <Path d={wv.line} stroke="#FFFFFF" strokeOpacity={0.85} strokeWidth={Math.max(1, size * 0.025)} fill="none" />
            </Svg>
          </Animated.View>
        </View>
        {/* the liquid glows from within: a bright core low in the sphere */}
        <Svg width={size} height={size} style={st.abs}>
          <Defs>
            <RadialGradient id={`${id}k`} cx="50%" cy="78%" r="48%">
              <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0.55} />
              <Stop offset="0.45" stopColor={bright} stopOpacity={0.35} />
              <Stop offset="1" stopColor={bright} stopOpacity={0} />
            </RadialGradient>
          </Defs>
          <Circle cx={size / 2} cy={size * 0.74} r={size * 0.42} fill={`url(#${id}k)`} />
        </Svg>
        {on && BUB.map((b, i) => <Bubble key={i} b={b} size={size} top={top + a} />)}
        {!on && <View style={[st.dot, { left: size * 0.6, top: top + size * 0.2, width: size * 0.06, height: size * 0.06 }]} />}
        {icon && <View style={[st.icon, { top: Math.max(size * 0.36, top + a * 2), height: size * 0.42 }]}>{icon}</View>}
      </View>
      <Svg width={size} height={size} style={st.abs}>
        <Defs>
          <RadialGradient id={`${id}r`} cx="50%" cy="50%" r="50%">
            <Stop offset="0.62" stopColor="#FFFFFF" stopOpacity={0} />
            <Stop offset="0.9" stopColor="#FFFFFF" stopOpacity={0.16} />
            <Stop offset="1" stopColor="#FFFFFF" stopOpacity={0.55} />
          </RadialGradient>
          <Grad id={`${id}i`} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#7FE7FF" />
            <Stop offset="0.35" stopColor="#FF9AD5" />
            <Stop offset="0.68" stopColor="#B79CFF" />
            <Stop offset="1" stopColor="#FFD58A" />
          </Grad>
        </Defs>
        <Circle cx={size / 2} cy={size / 2} r={size / 2 - 0.5} fill={`url(#${id}r)`} />
        <Circle cx={size / 2} cy={size / 2} r={size / 2 - 0.9} fill="none" stroke={`url(#${id}i)`} strokeWidth={1.1} strokeOpacity={0.9} />
        <Path
          d={`M${size * 0.17} ${size * 0.42} A${size * 0.34} ${size * 0.34} 0 0 1 ${size * 0.42} ${size * 0.16}`}
          stroke="#FFFFFF"
          strokeOpacity={0.95}
          strokeWidth={Math.max(1.6, size * 0.055)}
          strokeLinecap="round"
          fill="none"
        />
        <Circle cx={size * 0.3} cy={size * 0.24} r={Math.max(1, size * 0.025)} fill="#FFFFFF" />
        <Path
          d={`M${size * 0.3} ${size * 0.86} A${size * 0.4} ${size * 0.4} 0 0 0 ${size * 0.8} ${size * 0.7}`}
          stroke={bright}
          strokeOpacity={0.7}
          strokeWidth={Math.max(1, size * 0.03)}
          strokeLinecap="round"
          fill="none"
        />
      </Svg>
    </View>
  );
});

function Bubble({ b, size, top }: { b: (typeof BUB)[number]; size: number; top: number }) {
  const s = useAnimatedStyle(() => {
    const f = (clock.value * 2 + b.o) % 1;
    return { opacity: (1 - f) * 0.9, transform: [{ translateY: (size - top) * (1 - f) }] };
  });
  return <Animated.View style={[st.dot, { left: size * b.x, top, width: size * b.s, height: size * b.s }, s]} />;
}

// Glossy jelly pill for status/alert chips (REQ: Overdue, Important, Due today, Locked…). White text ≥ 4.5:1 on
// every tone (the tones are the deep end of each colour).
const JELLY: Record<string, [string, string]> = {
  red: ["#E11D48", "#9F1239"],
  amber: ["#D97706", "#92400E"],
  green: ["#16A34A", "#166534"],
  blue: ["#1D4ED8", "#1E3A8A"],
  slate: ["#64748B", "#334155"],
};
export function JellyPill({ text, tone, testID }: { text: string; tone: keyof typeof JELLY; testID?: string }) {
  const [a, b] = JELLY[tone] ?? JELLY.slate;
  return (
    <View style={st.jelly} testID={testID}>
      <LinearGradient colors={[a, b]} style={StyleSheet.absoluteFill} />
      <LinearGradient colors={["rgba(255,255,255,0.32)", "rgba(255,255,255,0)"]} style={st.jellyHi} />
      <View style={st.jellyRim} />
      <Text style={st.jellyText}>{text}</Text>
    </View>
  );
}

// The lens drop: a thick clear glass drop (clear core, bright refracting edge, iridescent rim, crescent) drawn on
// the sliding pill of every segmented control (REQ-1827).
export const LensDrop = memo(function LensDrop({ radius = 19 }: { radius?: number }) {
  const [s, setS] = useState({ w: 0, h: 0 });
  const [id] = useState(() => nextId("drop"));
  const r = Math.min(radius, s.h / 2);
  return (
    <View style={StyleSheet.absoluteFill} pointerEvents="none" onLayout={(e) => setS({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}>
      {s.w > 0 && (
        <Svg width={s.w} height={s.h}>
          <Defs>
            <RadialGradient id={`${id}c`} cx="50%" cy="45%" r="62%">
              <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0.16} />
              <Stop offset="0.7" stopColor="#FFFFFF" stopOpacity={0.24} />
              <Stop offset="1" stopColor="#FFFFFF" stopOpacity={0.62} />
            </RadialGradient>
            <Grad id={`${id}i`} x1="0" y1="0" x2="1" y2="1">
              <Stop offset="0" stopColor="#7FE7FF" />
              <Stop offset="0.35" stopColor="#FF9AD5" />
              <Stop offset="0.68" stopColor="#B79CFF" />
              <Stop offset="1" stopColor="#FFD58A" />
            </Grad>
          </Defs>
          <Rect width={s.w} height={s.h} rx={r} fill={`url(#${id}c)`} />
          <Rect x={0.8} y={0.8} width={s.w - 1.6} height={s.h - 1.6} rx={r - 0.8} fill="none" stroke={`url(#${id}i)`} strokeWidth={1.4} />
          <Path d={`M${r * 0.55} ${s.h * 0.34} Q${r * 0.7} ${s.h * 0.14} ${r * 1.6} ${s.h * 0.13}`} stroke="#FFFFFF" strokeOpacity={0.95} strokeWidth={2} strokeLinecap="round" fill="none" />
          <Path d={`M${s.w - r * 1.4} ${s.h * 0.86} Q${s.w - r * 0.6} ${s.h * 0.84} ${s.w - r * 0.5} ${s.h * 0.62}`} stroke="#FFFFFF" strokeOpacity={0.5} strokeWidth={1.2} strokeLinecap="round" fill="none" />
        </Svg>
      )}
    </View>
  );
});

const st = StyleSheet.create({
  abs: { position: "absolute", left: 0, top: 0 },
  ball: { overflow: "hidden", backgroundColor: "rgba(255,255,255,0.07)" },
  dot: { position: "absolute", borderRadius: 99, backgroundColor: "rgba(255,255,255,0.35)", borderWidth: 0.8, borderColor: "rgba(255,255,255,0.9)" },
  icon: { position: "absolute", left: 0, right: 0, alignItems: "center", justifyContent: "center" },
  tipBox: { position: "absolute", width: 240, zIndex: 50 },
  tipBelow: { top: "100%", marginTop: 6 },
  tipAbove: { bottom: "100%", marginBottom: 8 },
  tipLeft: { left: 0, alignItems: "flex-start" },
  tipRight: { right: 0, alignItems: "flex-end" },
  tipCenter: { left: "50%", marginLeft: -120, alignItems: "center" },
  tip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999, backgroundColor: "rgba(18,20,40,0.92)", borderWidth: 1, borderColor: "rgba(255,255,255,0.35)" },
  tipText: { color: "#FFFFFF", fontSize: 13, fontWeight: "700" },
  jelly: { borderRadius: 999, overflow: "hidden", paddingHorizontal: 12, paddingVertical: 4, minHeight: 26, justifyContent: "center", alignSelf: "flex-start" },
  jellyHi: { position: "absolute", left: 4, right: 4, top: 1, height: "52%", borderRadius: 999 },
  jellyRim: { position: "absolute", left: 0, right: 0, top: 0, bottom: 0, borderRadius: 999, borderWidth: 1, borderColor: "rgba(255,255,255,0.35)" },
  jellyText: { color: "#FFFFFF", fontSize: 13, fontWeight: "800", textShadowColor: "rgba(0,0,0,0.35)", textShadowRadius: 2, textShadowOffset: { width: 0, height: 1 } },
});
