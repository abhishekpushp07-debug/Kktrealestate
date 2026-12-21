// AP-UI5 Liquid Switch (Reference 2): a recessed capsule track with an iridescent rim and an inner glow, and a
// dense glossy lens knob that glides with a liquid stretch (≈0.65 s, ease-in-out, UI thread) while its
// iridescence shifts lilac → sky with its position. The theme kind cross-fades sun → eclipse ring → moon
// (REQ-1501). Reduce motion: the knob jumps and only fades in (REQ-1503/1543). Visual only: onChange is the
// caller's existing action.
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useRef, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import Animated, {
  Easing,
  interpolate,
  ReduceMotion,
  useAnimatedStyle,
  useSharedValue,
  withTiming,
} from "react-native-reanimated";
import Svg, {
  Circle,
  Defs,
  Path,
  RadialGradient,
  Stop,
} from "react-native-svg";

import { useCalm } from "../../motion";
import { useNameTip } from "./Orb";
import { LiquidSkin } from "./Skin";
import { nextId, useLiquid } from "./tokens";

export const GLIDE_MS = 650;

export function LiquidSwitch({
  on,
  onChange,
  testID,
  kind = "toggle",
  width = 56,
  height = 32,
  label,
}: {
  on: boolean;
  onChange: (v: boolean) => void;
  testID: string;
  kind?: "toggle" | "theme";
  width?: number;
  height?: number;
  label?: string;
}) {
  const L = useLiquid();
  const calm = useCalm();
  // AP-UI7b (REQ-1846): Day = a white-grey glass track, a blue-violet fill when on, a white lens knob
  const day = L.variant === "glass";
  // the theme switch has no words beside it: a long press says its name (REQ-1847); a tap flips as before
  const tip = useNameTip(label ?? "Theme", "right");
  const p = useSharedValue(on ? 1 : 0);
  const fade = useSharedValue(1);
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    if (calm) {
      p.value = on ? 1 : 0;
      fade.value = 0.25;
      fade.value = withTiming(1, {
        duration: 220,
        reduceMotion: ReduceMotion.Never,
      });
    } else
      p.value = withTiming(on ? 1 : 0, {
        duration: GLIDE_MS,
        easing: Easing.inOut(Easing.cubic),
      });
  }, [on, calm, p, fade]);
  const k = height - 6; // the knob
  const travel = width - height;
  const knob = useAnimatedStyle(() => {
    const stretch = Math.sin(Math.PI * p.value); // 0 at rest, 1 mid-glide
    return {
      opacity: fade.value,
      width: k + stretch * k * 0.45,
      transform: [
        { translateX: p.value * travel - stretch * k * 0.22 },
        { scaleY: 1 - stretch * 0.1 },
      ],
    };
  });
  const sky = useAnimatedStyle(() => ({ opacity: p.value }));
  const sun = useAnimatedStyle(() => ({
    opacity: interpolate(p.value, [0, 0.45], [1, 0], "clamp"),
  }));
  const ring = useAnimatedStyle(() => ({
    opacity: interpolate(p.value, [0.2, 0.5, 0.8], [0, 1, 0], "clamp"),
    transform: [
      {
        scale: interpolate(p.value, [0.2, 0.5, 0.8], [0.7, 1.05, 0.9], "clamp"),
      },
    ],
  }));
  const moon = useAnimatedStyle(() => ({
    opacity: interpolate(p.value, [0.55, 1], [0, 1], "clamp"),
  }));
  const onGlow = useAnimatedStyle(() => ({
    opacity: kind === "toggle" ? p.value : 0.35,
  }));
  const r = height / 2;
  return (
    <Pressable
      onPress={() => onChange(!on)}
      onLongPress={kind === "theme" ? tip.onLongPress : undefined}
      delayLongPress={tip.delayLongPress}
      testID={testID}
      accessibilityRole="switch"
      accessibilityLabel={label}
      accessibilityState={{ checked: on }}
      hitSlop={8}
      style={{ width, height, borderRadius: r }}
    >
      <View style={[s.track, { borderRadius: r }]}>
        <LinearGradient
          colors={L.track}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={StyleSheet.absoluteFill}
        />
        {/* the inner pale glow (stronger when a toggle is on) and the sunken top shadow */}
        <Animated.View style={[StyleSheet.absoluteFill, onGlow]}>
          <LinearGradient
            colors={day && kind === "toggle" ? ["#3D5BF5", "#6A3FE6"] : ["rgba(0,0,0,0)", `${L.trackGlow}66`]}
            start={{ x: 0.5, y: 0 }}
            end={{ x: 0.5, y: 1 }}
            style={StyleSheet.absoluteFill}
          />
        </Animated.View>
        <LinearGradient
          colors={[day ? "rgba(30,27,75,0.12)" : "rgba(0,0,0,0.38)", "rgba(0,0,0,0)"]}
          start={{ x: 0.5, y: 0 }}
          end={{ x: 0.5, y: 0.55 }}
          style={StyleSheet.absoluteFill}
        />
        {kind === "theme" && (
          <>
            <View style={[s.trackIcon, { left: (height - 14) / 2 }]}>
              <SunIcon size={14} color={day ? "rgba(67,74,107,0.6)" : "rgba(255,255,255,0.45)"} />
            </View>
            <View style={[s.trackIcon, { right: (height - 14) / 2 }]}>
              <MoonIcon size={14} color={day ? "rgba(67,74,107,0.6)" : "rgba(255,255,255,0.45)"} />
            </View>
          </>
        )}
        <LiquidSkin radius={r} strength={0.9} />
      </View>
      <Animated.View
        style={[
          s.knob,
          { height: k, borderRadius: k / 2, shadowColor: day ? "#2B2F6B" : L.halo },
          knob,
        ]}
      >
        <Lens tone="lilac" />
        <Animated.View style={[StyleSheet.absoluteFill, sky]}>
          <Lens tone="sky" />
        </Animated.View>
        {kind === "theme" && (
          <View style={s.knobIcon} pointerEvents="none">
            <Animated.View style={[s.abs, sun]}>
              <SunIcon size={k * 0.56} color="#3B2F25" />
            </Animated.View>
            <Animated.View style={[s.abs, ring]}>
              <Eclipse size={k * 0.6} />
            </Animated.View>
            <Animated.View style={[s.abs, moon]}>
              <MoonIcon size={k * 0.52} color="#2A2350" />
            </Animated.View>
          </View>
        )}
      </Animated.View>
      {tip.tip}
    </Pressable>
  );
}

// The glossy lens body: a white core, lilac/sky edges, a darker refracting rim, a crescent top-left, a small
// secondary highlight bottom-right and a warm gold rim light on the right edge.
function Lens({ tone }: { tone: "lilac" | "sky" }) {
  const edge = tone === "lilac" ? "#CC99FF" : "#99CCFF";
  const [id] = useState(() => nextId(`lens${tone}`)); // unique: a hidden screen's SVG ids do not resolve on web
  return (
    <Svg
      width="100%"
      height="100%"
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      style={StyleSheet.absoluteFill}
    >
      <Defs>
        <RadialGradient id={id} cx="42%" cy="38%" r="65%">
          <Stop offset="0" stopColor="#FFFFFF" />
          <Stop offset="0.55" stopColor="#F3F0FF" />
          <Stop offset="0.86" stopColor={edge} />
          <Stop offset="1" stopColor="#6E5AA8" />
        </RadialGradient>
      </Defs>
      <Path
        d="M0 50 A50 50 0 0 1 100 50 A50 50 0 0 1 0 50"
        fill={`url(#${id})`}
      />
      <Path
        d="M12 42 A40 40 0 0 1 46 10"
        stroke="#FFFFFF"
        strokeWidth={7}
        strokeLinecap="round"
        fill="none"
        opacity={0.95}
      />
      <Path
        d="M80 78 A36 36 0 0 1 64 88"
        stroke="#FFFFFF"
        strokeWidth={4}
        strokeLinecap="round"
        fill="none"
        opacity={0.6}
      />
      <Path
        d="M94 34 A48 48 0 0 1 92 70"
        stroke="#F2C46B"
        strokeWidth={4}
        strokeLinecap="round"
        fill="none"
        opacity={0.75}
      />
    </Svg>
  );
}

function SunIcon({ size, color }: { size: number; color: string }) {
  const rays = [0, 45, 90, 135, 180, 225, 270, 315];
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24">
      <Circle cx={12} cy={12} r={4.6} fill={color} />
      {rays.map((a) => {
        const t = (a * Math.PI) / 180;
        return (
          <Path
            key={a}
            d={`M${12 + Math.cos(t) * 7.6} ${12 + Math.sin(t) * 7.6} L${12 + Math.cos(t) * 10.4} ${12 + Math.sin(t) * 10.4}`}
            stroke={color}
            strokeWidth={2}
            strokeLinecap="round"
          />
        );
      })}
    </Svg>
  );
}

function MoonIcon({ size, color }: { size: number; color: string }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24">
      <Path
        d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5Z"
        fill="none"
        stroke={color}
        strokeWidth={2}
        strokeLinejoin="round"
      />
    </Svg>
  );
}

// The eclipse moment: a dark disc with a thin glowing gold corona.
function Eclipse({ size }: { size: number }) {
  const [id] = useState(() => nextId("eclipse"));
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24">
      <Defs>
        <RadialGradient id={id} cx="50%" cy="50%" r="50%">
          <Stop offset="0.62" stopColor="#F2C46B" stopOpacity={0} />
          <Stop offset="0.74" stopColor="#FFE3A3" stopOpacity={1} />
          <Stop offset="1" stopColor="#F2C46B" stopOpacity={0} />
        </RadialGradient>
      </Defs>
      <Circle cx={12} cy={12} r={12} fill={`url(#${id})`} />
      <Circle cx={12} cy={12} r={7.4} fill="#16121E" />
    </Svg>
  );
}

const s = StyleSheet.create({
  track: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    overflow: "hidden",
  },
  trackIcon: {
    position: "absolute",
    top: 0,
    bottom: 0,
    justifyContent: "center",
  },
  knob: {
    position: "absolute",
    top: 3,
    left: 3,
    overflow: "hidden",
    shadowOpacity: 0.55,
    shadowRadius: 8,
    shadowOffset: { width: 0, height: 3 },
    elevation: 4,
  },
  knobIcon: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    alignItems: "center",
    justifyContent: "center",
  },
  abs: { position: "absolute" },
});
