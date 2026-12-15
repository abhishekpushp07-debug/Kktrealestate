// AP-UI motion and glass. Motion is 150–350 ms with reanimated; under the OS "reduce motion" only fades remain.
import { LinearGradient } from "expo-linear-gradient";
import { type PropsWithChildren, useEffect, useState } from "react";
import Svg, { Circle, Defs, RadialGradient, Stop } from "react-native-svg";
import {
  Pressable,
  StyleSheet,
  useWindowDimensions,
  View,
  type StyleProp,
  type ViewStyle,
} from "react-native";
import Animated, {
  Easing,
  FadeIn,
  FadeOut,
  ReduceMotion,
  type SharedValue,
  SlideInRight,
  SlideOutRight,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withRepeat,
  withTiming,
} from "react-native-reanimated";

import { makeStyles, useAppCalm, useTheme } from "./theme";
import { LiquidSkin } from "./ui/liquid/Skin";

// true while the OS asks for reduced motion, or "Reduce motion in app" is on in Settings (AP-UI2): fades only.
export const useCalm = (): boolean => {
  const os = useReducedMotion();
  return useAppCalm() || os;
};

// A slide for a folder or a level; a plain fade when motion is reduced (the fade still runs: ReduceMotion.Never).
export const slideIn = (calm: boolean, delay = 0) =>
  calm
    ? FadeIn.duration(200)
    : SlideInRight.duration(280).delay(delay).easing(Easing.out(Easing.cubic));
export const slideOut = (calm: boolean) =>
  calm ? FadeOut.duration(150) : SlideOutRight.duration(220);

// A glass pane, simulated (no live blur behind tiles/lists, per the lightness rules): a translucent fill,
// a 1 px highlight border and a soft shadow. Real blur is only on the bar, the sheets and the header.
export function Glass({
  style,
  children,
  testID,
  blend,
}: PropsWithChildren<{
  style?: StyleProp<ViewStyle>;
  testID?: string;
  blend?: readonly string[]; // a section's pastel blend (AP-UI4); the iridescent default otherwise
}>) {
  const styles = useStyles();
  const radius = StyleSheet.flatten(style)?.borderRadius;
  return (
    <View style={[styles.pane, style]} testID={testID}>
      <GlassSheen
        blend={blend}
        radius={typeof radius === "number" ? radius : 22}
      />
      {children}
    </View>
  );
}

// AP-UI4: the reference's glass material on a pane (Glass theme only): an iridescent pastel blend and a white
// glossy top highlight. Night keeps the plain smoky pane. Purely decorative, behind the content.
// AP-UI5: plus the Liquid Satin Glass skin (rim, bevel, crescent, refraction, caustic) in every theme.
export function GlassSheen({
  blend,
  radius = 22,
  accent,
}: {
  blend?: readonly string[];
  radius?: number;
  accent?: string; // the section accent for the caustic glow
}) {
  const { colors, scheme } = useTheme();
  const skin = <LiquidSkin radius={radius} accent={accent} />;
  if (scheme === "dark") return skin;
  const c = (blend ?? [colors.irisA, colors.irisB, colors.irisC]) as [
    string,
    string,
    ...string[],
  ];
  return (
    <>
      <LinearGradient
        colors={c}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={[StyleSheet.absoluteFill, { opacity: Number(colors.irisAlpha) }]}
        pointerEvents="none"
      />
      <LinearGradient
        colors={["rgba(255,255,255,0.85)", "rgba(255,255,255,0)"]}
        start={{ x: 0.5, y: 0 }}
        end={{ x: 0.5, y: 1 }}
        style={sheen.top}
        pointerEvents="none"
      />
      {skin}
    </>
  );
}
const sheen = StyleSheet.create({
  top: { position: "absolute", top: 0, left: 0, right: 0, height: "45%" },
});

// Press = scale 0.98 + dim (150 ms); reduced motion = dim only.
export function PressScale(
  p: PropsWithChildren<{
    onPress: () => void;
    style?: StyleProp<ViewStyle>;
    testID: string;
  }>,
) {
  const calm = useCalm();
  const down = useSharedValue(0);
  const a = useAnimatedStyle(() => ({
    opacity: 1 - down.value * 0.15,
    transform: [{ scale: calm ? 1 : 1 - down.value * 0.02 }],
  }));
  const to = (v: number) =>
    (down.value = withTiming(v, {
      duration: 150,
      reduceMotion: ReduceMotion.Never,
    })); // the dim is a fade
  return (
    <Pressable
      onPress={p.onPress}
      onPressIn={() => to(1)}
      onPressOut={() => to(0)}
      testID={p.testID}
      style={p.style}
    >
      <Animated.View style={a}>{p.children}</Animated.View>
    </Pressable>
  );
}

// The slow, soft "liquid" background of the inside screens (still when motion is reduced, or `still`).
// AP-UI3: a soft multi-blob mesh (light: lavender, pink, mint, peach; dark: navy with teal/magenta/violet
// aurora). Four radial blobs drift slowly (one 18 s loop, UI thread); still under reduced motion.
let meshIds = 0;
const BLOBS = [
  { key: "meshA", x: 0.05, y: 0.08, r: 0.85, dx: 60, dy: 40 },
  { key: "meshB", x: 0.95, y: 0.22, r: 0.75, dx: -50, dy: 60 },
  { key: "meshC", x: 0.15, y: 0.72, r: 0.8, dx: 50, dy: -50 },
  { key: "meshD", x: 0.9, y: 0.92, r: 0.75, dx: -40, dy: -40 },
] as const;
export function LiquidBackground({ still = false }: { still?: boolean }) {
  const { colors } = useTheme();
  const calm = useCalm() || still;
  const { width: W, height: H } = useWindowDimensions();
  const [id] = useState(() => `mesh${++meshIds}`);
  const t = useSharedValue(0);
  useEffect(() => {
    if (calm) return;
    t.value = withRepeat(
      withTiming(1, { duration: 18000, easing: Easing.inOut(Easing.sin) }),
      -1,
      true,
    );
  }, [calm, t]);
  return (
    <View
      style={[StyleSheet.absoluteFill, { overflow: "hidden" }]}
      pointerEvents="none"
    >
      <LinearGradient
        colors={[colors.meshBase, colors.meshBase2]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={StyleSheet.absoluteFill}
      />
      {BLOBS.map((b, i) => (
        <Blob
          key={b.key}
          t={t}
          dx={b.dx}
          dy={b.dy}
          size={Math.max(W, 320) * b.r * 1.3}
          left={W * b.x}
          top={H * b.y}
          color={colors[b.key]}
          alpha={Number(colors.meshAlpha)}
          gid={`${id}-${i}`}
        />
      ))}
    </View>
  );
}
function Blob(p: {
  t: SharedValue<number>;
  dx: number;
  dy: number;
  size: number;
  left: number;
  top: number;
  color: string;
  alpha: number;
  gid: string;
}) {
  const a = useAnimatedStyle(() => ({
    transform: [
      { translateX: p.t.value * p.dx },
      { translateY: p.t.value * p.dy },
    ],
  }));
  return (
    <Animated.View
      style={[
        {
          position: "absolute",
          left: p.left - p.size / 2,
          top: p.top - p.size / 2,
          width: p.size,
          height: p.size,
        },
        a,
      ]}
    >
      <Svg width={p.size} height={p.size}>
        <Defs>
          <RadialGradient id={p.gid} cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor={p.color} stopOpacity={p.alpha} />
            <Stop offset="1" stopColor={p.color} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Circle
          cx={p.size / 2}
          cy={p.size / 2}
          r={p.size / 2}
          fill={`url(#${p.gid})`}
        />
      </Svg>
    </Animated.View>
  );
}

const useStyles = makeStyles((c) => ({
  pane: {
    backgroundColor: c.glassSolid,
    borderRadius: 22,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: "#000000",
    shadowOpacity: 0.3,
    shadowRadius: 18,
    shadowOffset: { width: 0, height: 8 },
    elevation: 3,
  },
}));
