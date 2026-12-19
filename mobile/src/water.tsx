// AP-UL (REQ-1812/1813): the cover's 1.5-inch glass box and its water. Decorative only: no text, no icon, hidden
// from screen readers (the cover's label stays the deity name). Every moving part is a transform or an opacity on
// the UI thread (Reanimated); the shapes are static SVG / gradients, so a fill costs no React render per frame.
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { useMemo } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { type SharedValue, interpolate, useAnimatedStyle } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as Grad, Path, Stop } from "react-native-svg";

export const BOX_RADIUS = 28;
const A = 6; // wave amplitude, dp
const LENS = 1.06; // the picture seen through the water is magnified a little (refraction)
const POUR_X = 0.62; // where the stream falls, share of the width

export type Water = {
  level: SharedValue<number>; // 0 empty … 1 full
  stir: SharedValue<number>; // 0 still … 1 lively (waves, bubbles)
  pour: SharedValue<number>; // 0 … 1 the stream from the rim
  charge: SharedValue<number>; // 0 … 1 the 3-s hold (the rim's faint shimmer)
  clock: SharedValue<number>; // 0 → 1 every second while there is water
};
type Props = Water & {
  w: number;
  h: number;
  x: number; // the box's place on the screen, so the refracted copy lines up with the picture behind
  y: number;
  sw: number;
  sh: number;
  image: number;
  calm: boolean;
};

export function WaterBox(p: Props) {
  return (
    <View
      style={[styles.box, { width: p.w, height: p.h, left: p.x, top: p.y }]}
      pointerEvents="none"
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden
      aria-hidden
      testID="cover-box"
    >
      <LinearGradient colors={["rgba(255,255,255,0.08)", "rgba(255,255,255,0.025)"]} style={StyleSheet.absoluteFill} />
      <Body {...p} />
      {!p.calm && <Pour {...p} />}
      {!p.calm && <Beads {...p} />}
      <LinearGradient
        colors={["rgba(255,255,255,0.16)", "rgba(255,255,255,0)"]}
        style={[styles.gloss, { height: p.h * 0.38 }]}
      />
      {/* AP-UI6: the clear glass slab: a bottom edge catching light and a thin glass floor reflection */}
      <LinearGradient colors={["rgba(127,231,255,0)", "rgba(127,231,255,0.16)"]} style={[styles.floor, { height: p.h * 0.22 }]} />
      <View style={styles.floorLine} />
      <Rim {...p} />
    </View>
  );
}

// The water: a wave surface on top of a clear body that holds the magnified picture, rising as `level` grows.
function Body(p: Props) {
  const { w, h, level, clock, stir, calm } = p;
  const per = w / 2; // one wave period; the wave strip is w + per wide and slides one period per second
  const curve = useMemo(() => wave(w + per, per), [w, per]);
  // the surface's mean line sits at (1 - level) × h; empty = below the box, so not even a crest shows
  const group = useAnimatedStyle(() => ({ transform: [{ translateY: (1 - level.value) * (h + 2 * A + 4) - A }] }));
  const counter = useAnimatedStyle(() => ({ transform: [{ translateY: -((1 - level.value) * (h + 2 * A + 4) - A) }] }));
  const front = useAnimatedStyle(() => ({
    transform: [{ translateX: calm ? -per / 3 : -per * clock.value }, { scaleY: calm ? 0.3 : 0.3 + 0.7 * stir.value }],
  }));
  const back = useAnimatedStyle(() => ({
    transform: [{ translateX: calm ? -per / 2 : -per + per * clock.value }, { scaleY: calm ? 0.25 : 0.25 + 0.9 * stir.value }],
  }));
  const c = { x: w / 2, y: h / 2 };
  const lens = { left: c.x + LENS * (-p.x - c.x), top: c.y + LENS * (-p.y - c.y) - 2 * A - 2, width: p.sw * LENS, height: p.sh * LENS };
  return (
    <Animated.View style={[styles.group, { height: h + 2 * A + 8 }, group]} testID="cover-water">
      <Animated.View style={[styles.wave, { width: w + per, transformOrigin: [(w + per) / 2, A, 0] }, back]}>
        <Svg width={w + per} height={2 * A + 4}>
          <Path d={curve.fill} fill="rgba(225,242,255,0.22)" />
        </Svg>
      </Animated.View>
      <View style={[styles.body, { top: 2 * A + 2, height: h + 6 }]}>
        <Animated.View style={[styles.lens, lens, counter]}>
          <Image source={p.image} style={styles.fill} contentFit="cover" />
        </Animated.View>
        <LinearGradient
          colors={["rgba(215,240,255,0.34)", "rgba(150,205,255,0.24)", "rgba(80,140,225,0.36)"]}
          style={StyleSheet.absoluteFill}
        />
        <LinearGradient colors={["rgba(255,255,255,0.30)", "rgba(255,255,255,0)"]} style={styles.under} />
        <LinearGradient
          colors={["rgba(255,255,255,0)", "rgba(255,255,255,0.18)", "rgba(255,255,255,0)"]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={[styles.streak, { left: w * 0.08, width: w * 0.22 }]}
        />
        {!calm && <Bubbles {...p} />}
      </View>
      <Animated.View style={[styles.wave, { width: w + per, transformOrigin: [(w + per) / 2, A, 0] }, front]}>
        <Svg width={w + per} height={2 * A + 4}>
          <Defs>
            <Grad id="meniscus" x1="0" y1="0" x2="0" y2="1">
              <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0.5} />
              <Stop offset="1" stopColor="#D7F0FF" stopOpacity={0.36} />
            </Grad>
          </Defs>
          <Path d={curve.fill} fill="url(#meniscus)" />
          {/* AP-UI6: r2's glowing waterline: a soft cyan glow under a bright white line */}
          <Path d={curve.line} stroke="#7FE7FF" strokeOpacity={0.45} strokeWidth={5} fill="none" />
          <Path d={curve.line} stroke="#FFFFFF" strokeOpacity={0.95} strokeWidth={1.6} fill="none" />
        </Svg>
      </Animated.View>
    </Animated.View>
  );
}

function wave(width: number, per: number) {
  let line = "";
  for (let x = 0; x <= width + 0.1; x += 6) {
    const y = A + A * Math.sin((2 * Math.PI * x) / per);
    line += `${x === 0 ? "M" : "L"}${x.toFixed(1)} ${y.toFixed(2)} `;
  }
  return { line, fill: `${line}L${width} ${2 * A + 4} L0 ${2 * A + 4} Z` };
}

// A few bubbles rising through the water while it moves.
const BUBBLES = [
  { x: 0.18, s: 5, k: 1, o: 0.1 },
  { x: 0.36, s: 3, k: 2, o: 0.55 },
  { x: 0.52, s: 4, k: 1, o: 0.8 },
  { x: 0.74, s: 3, k: 2, o: 0.3 },
  { x: 0.88, s: 5, k: 1, o: 0.65 },
];
function Bubbles(p: Props) {
  return BUBBLES.map((b, i) => <Bubble key={i} b={b} {...p} />);
}
function Bubble({ b, h, w, clock, stir, level }: Props & { b: (typeof BUBBLES)[number] }) {
  const st = useAnimatedStyle(() => {
    const f = (clock.value * b.k + b.o) % 1;
    return { opacity: stir.value * (1 - f) * 0.9, transform: [{ translateY: h * level.value * (1 - f) }] };
  });
  return <Animated.View style={[styles.bubble, { left: w * b.x, width: b.s, height: b.s, borderRadius: b.s }, st]} />;
}

// The stream falling from the rim to the surface, and the droplets splashing up where it lands.
const SPLASH = Array.from({ length: 8 }, (_, i) => ({ d: i % 2 ? 1 : -1, vx: 10 + ((i * 7) % 18), vy: 22 + ((i * 11) % 22), s: 3 + (i % 3), o: i / 8 }));
function Pour(p: Props) {
  const { w, h, level, pour } = p;
  const stream = useAnimatedStyle(() => ({
    opacity: pour.value * (level.value < 0.985 ? 1 : 0),
    transform: [{ scaleY: Math.max(0.001, (1 - level.value) * Math.min(1, pour.value * 1.4)) }],
  }));
  return (
    <>
      <Animated.View style={[styles.stream, { left: w * POUR_X - 3, height: h, transformOrigin: [3, 0, 0] }, stream]}>
        <LinearGradient colors={["rgba(255,255,255,0.95)", "rgba(200,235,255,0.75)", "rgba(160,215,255,0.55)"]} style={styles.fill} />
      </Animated.View>
      {SPLASH.map((d, i) => <Drop key={i} d={d} {...p} />)}
    </>
  );
}
function Drop({ d, w, h, clock, pour, level }: Props & { d: (typeof SPLASH)[number] }) {
  const st = useAnimatedStyle(() => {
    const f = (clock.value * 2 + d.o) % 1;
    const live = pour.value * (level.value < 0.985 ? 1 : 0);
    return {
      opacity: live * (1 - f) * (f > 0.03 ? 1 : 0),
      transform: [
        { translateX: w * POUR_X + d.d * d.vx * f * 1.3 },
        { translateY: (1 - level.value) * h - d.vy * f + 52 * f * f - 4 },
      ],
    };
  });
  return <Animated.View style={[styles.drop, { width: d.s, height: d.s, borderRadius: d.s }, st]} />;
}

// Sprinkles that land on the glass above the water and stay as small beads while there is water.
const BEADS = [
  { x: 0.12, y: 0.16, s: 5, t: 0.08 },
  { x: 0.3, y: 0.3, s: 3, t: 0.2 },
  { x: 0.47, y: 0.12, s: 4, t: 0.3 },
  { x: 0.8, y: 0.22, s: 6, t: 0.14 },
  { x: 0.9, y: 0.42, s: 3, t: 0.4 },
  { x: 0.68, y: 0.08, s: 3, t: 0.5 },
];
function Beads(p: Props) {
  return BEADS.map((b, i) => <Bead key={i} b={b} {...p} />);
}
function Bead({ b, w, h, level }: Props & { b: (typeof BEADS)[number] }) {
  const st = useAnimatedStyle(() => ({
    opacity: interpolate(level.value, [b.t, b.t + 0.12], [0, 0.95], "clamp") * (1 - level.value > b.y + 0.02 ? 1 : 0.25),
  }));
  return (
    <Animated.View style={[styles.bead, { left: w * b.x, top: h * b.y, width: b.s, height: b.s, borderRadius: b.s }, st]}>
      <View style={styles.beadHi} />
    </Animated.View>
  );
}

// The thin iridescent rim along the top edge, catching light: brighter while held, a faint shimmer runs along it.
function Rim(p: Props) {
  const { w, charge, level, calm } = p;
  const r = BOX_RADIUS;
  const d = `M0.8 ${r} A${r - 0.8} ${r - 0.8} 0 0 1 ${r} 0.8 L${w - r} 0.8 A${r - 0.8} ${r - 0.8} 0 0 1 ${w - 0.8} ${r}`;
  const glow = useAnimatedStyle(() => ({ opacity: 0.6 + 0.3 * charge.value + 0.1 * level.value }));
  const shine = useAnimatedStyle(() => ({
    opacity: calm ? 0 : charge.value > 0 && charge.value < 1 ? 0.55 : 0,
    transform: [{ translateX: -80 + (w + 80) * charge.value }],
  }));
  return (
    <>
      <Animated.View style={[styles.rim, glow]}>
        <Svg width={w} height={r + 2}>
          <Defs>
            <Grad id="rim" x1="0" y1="0" x2="1" y2="0">
              <Stop offset="0" stopColor="#FF9AD5" stopOpacity={0.5} />
              <Stop offset="0.3" stopColor="#B79CFF" stopOpacity={0.95} />
              <Stop offset="0.55" stopColor="#8FE9FF" stopOpacity={0.95} />
              <Stop offset="0.8" stopColor="#FFE2A0" stopOpacity={0.85} />
              <Stop offset="1" stopColor="#FF9AD5" stopOpacity={0.5} />
            </Grad>
          </Defs>
          <Path d={d} stroke="url(#rim)" strokeWidth={1.6} fill="none" />
        </Svg>
      </Animated.View>
      <Animated.View style={[styles.shine, shine]}>
        <LinearGradient colors={["rgba(255,255,255,0)", "rgba(255,255,255,0.95)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={styles.fill} />
      </Animated.View>
    </>
  );
}

const styles = StyleSheet.create({
  box: {
    position: "absolute",
    borderRadius: BOX_RADIUS,
    overflow: "hidden",
    borderWidth: StyleSheet.hairlineWidth * 2,
    borderColor: "rgba(255,255,255,0.22)",
  },
  fill: { width: "100%", height: "100%" },
  gloss: { position: "absolute", top: 0, left: 0, right: 0 },
  floor: { position: "absolute", bottom: 0, left: 0, right: 0 },
  floorLine: { position: "absolute", bottom: 1, left: 18, right: 18, height: 1, borderRadius: 1, backgroundColor: "rgba(255,255,255,0.55)" },
  group: { position: "absolute", top: 0, left: 0, right: 0 },
  wave: { position: "absolute", top: 0, left: 0, height: 2 * A + 4 },
  body: { position: "absolute", left: 0, right: 0, overflow: "hidden" },
  lens: { position: "absolute" },
  under: { position: "absolute", top: 0, left: 0, right: 0, height: 20 },
  streak: { position: "absolute", top: 0, bottom: 0 },
  bubble: { position: "absolute", top: 0, borderWidth: 1, borderColor: "rgba(255,255,255,0.8)", backgroundColor: "rgba(255,255,255,0.18)" },
  stream: { position: "absolute", top: 0, width: 6, borderRadius: 3, overflow: "hidden" },
  drop: { position: "absolute", top: 0, left: 0, backgroundColor: "rgba(235,248,255,0.95)", borderWidth: 0.5, borderColor: "rgba(140,200,255,0.9)" },
  bead: { position: "absolute", backgroundColor: "rgba(255,255,255,0.2)", borderWidth: 0.6, borderColor: "rgba(255,255,255,0.75)" },
  beadHi: { position: "absolute", top: "18%", left: "22%", width: "34%", height: "34%", borderRadius: 4, backgroundColor: "#FFFFFF" },
  rim: { position: "absolute", top: 0, left: 0 },
  shine: { position: "absolute", top: 0, left: 0, width: 80, height: 2 },
});
