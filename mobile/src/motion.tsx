// AP-UI motion and glass. Motion is 150–350 ms with reanimated; under the OS "reduce motion" only fades remain.
import { LinearGradient } from "expo-linear-gradient";
import { type PropsWithChildren, useEffect } from "react";
import {
  Image,
  Platform,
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
import Svg, { Circle } from "react-native-svg";

// true while the OS asks for reduced motion, or "Reduce motion in app" is on in Settings (AP-UI2): fades only.
export const useCalm = (): boolean => {
  const os = useReducedMotion();
  return useAppCalm() || os;
};

// A slide for a folder or a level; a plain fade when motion is reduced (the fade still runs: ReduceMotion.Never).
export const slideIn = (calm: boolean, delay = 0) =>
  calm
    ? FadeIn.duration(200)
    : Platform.OS === "web" // AP-Q3: the web build has no layout-animation easing (it warned and used linear anyway)
      ? SlideInRight.duration(280).delay(delay)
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
        style={[
          StyleSheet.absoluteFill,
          { opacity: Number(colors.irisAlpha), borderRadius: radius },
        ]}
        pointerEvents="none"
      />
      <LinearGradient
        colors={["rgba(255,255,255,0.85)", "rgba(255,255,255,0)"]}
        start={{ x: 0.5, y: 0 }}
        end={{ x: 0.5, y: 1 }}
        style={[sheen.top, { borderTopLeftRadius: radius, borderTopRightRadius: radius }]}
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

// The slow, soft background of the inside screens (still when motion is reduced, or `still`).
// AP-UI5 (REQ-1502): the theme's satin-silk image (navy for Glass, black-bronze for Night, champagne for Pearl)
// with the tiling brushed micro-texture, a very slow silk drift (16 s) and one slow light sweep (14 s), both on
// the UI thread and both off under reduce motion (REQ-1503).
// AP-UI6: the aurora void (Night) and its pearl-lilac day sky (Glass); Pearl keeps its silk
const SILK = {
  glass: require("../assets/liquid/aurora_day.webp"),
  night: require("../assets/liquid/aurora_night.webp"),
  pearl: require("../assets/liquid/silk_pearl.webp"),
} as const;
const BRUSHED = require("../assets/liquid/brushed.png");
export const DRIFT_MS = 24000; // AP-UI6: the aurora drifts very slowly (≥ 20 s)
export const SWEEP_MS = 14000;
export function LiquidBackground({ still = false }: { still?: boolean }) {
  const { colors, variant } = useTheme();
  const calm = useCalm() || still;
  const { width: W, height: H } = useWindowDimensions();
  const t = useSharedValue(0);
  const sw = useSharedValue(0);
  useEffect(() => {
    t.value = 0;
    sw.value = 0;
    if (calm) return;
    t.value = withRepeat(
      withTiming(1, { duration: DRIFT_MS, easing: Easing.inOut(Easing.sin) }),
      -1,
      true,
    );
    sw.value = withRepeat(
      withTiming(1, { duration: SWEEP_MS, easing: Easing.inOut(Easing.quad) }),
      -1,
      false,
    );
  }, [calm, t, sw]);
  const drift = useAnimatedStyle(() => ({
    transform: [
      { translateX: (t.value - 0.5) * 24 },
      { translateY: (0.5 - t.value) * 18 },
      { scale: 1.12 },
    ],
  }));
  const sweep = useAnimatedStyle(() => ({
    opacity: calm ? 0 : 1,
    transform: [{ translateX: -W * 1.2 + sw.value * W * 2.4 }, { rotate: "18deg" }],
  }));
  return (
    <View
      style={[StyleSheet.absoluteFill, { overflow: "hidden", backgroundColor: colors.meshBase }]}
      pointerEvents="none"
    >
      <Animated.Image
        source={SILK[variant]}
        resizeMode="cover"
        style={[{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: variant === "night" ? 0.62 : 1 }, drift]} // AP-UI6: the night aurora dimmed so light text keeps ≥ 4.5:1
      />
      {variant === "pearl" && (
        <Image source={BRUSHED} resizeMode="repeat" style={[StyleSheet.absoluteFill, { opacity: 0.55 }]} />
      )}
      {variant === "night" && <StarDust w={W} h={H} />}
      <Animated.View
        style={[{ position: "absolute", top: -H * 0.2, width: W * 0.7, height: H * 1.4 }, sweep]}
      >
        <LinearGradient
          colors={["rgba(255,255,255,0)", variant === "pearl" ? "rgba(255,255,255,0.22)" : "rgba(255,255,255,0.07)", "rgba(255,255,255,0)"]}
          start={{ x: 0, y: 0.5 }}
          end={{ x: 1, y: 0.5 }}
          style={StyleSheet.absoluteFill}
        />
      </Animated.View>
    </View>
  );
}

// AP-UI6: a fine, static star dust over the night aurora (one SVG, drawn once).
const STARS = Array.from({ length: 70 }, (_, i) => [((i * 7919) % 997) / 997, ((i * 104729) % 991) / 991, 0.4 + ((i * 31) % 10) / 12, 0.18 + ((i * 17) % 10) / 22]);
function StarDust({ w, h }: { w: number; h: number }) {
  return (
    <Svg width={w} height={h} style={StyleSheet.absoluteFill}>
      {STARS.map(([x, y, r, o], i) => (
        <Circle key={i} cx={x * w} cy={y * h} r={r} fill="#FFFFFF" fillOpacity={o} />
      ))}
    </Svg>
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
