// AP-UI5 Lens Tabs (Reference 2, REQ-1541): each tab is a round clear glass lens (a bright core, pink → violet →
// teal outer rings, a soft halo) that slightly magnifies its icon. The active lens breathes (1.6 s scale + glow);
// a press brightens and lifts it. Reduce motion: no breathing or lift, only the brightness fade (REQ-1543).
// Visual only: onPress is the bar's existing navigation.
import { type PropsWithChildren, type ReactNode, useEffect, useState } from "react";
import { Pressable, StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";
import Animated, {
  ReduceMotion,
  useAnimatedStyle,
  useSharedValue,
  withRepeat,
  withSequence,
  withTiming,
} from "react-native-reanimated";
import Svg, { Circle, Defs, Path, RadialGradient, Stop } from "react-native-svg";

import { useCalm } from "../../motion";
import { nextId, useLiquid } from "./tokens";

export const BREATHE_MS = 1600;
const SIZE = 40;

export function LensTab({
  active,
  accent,
  icon,
  onPress,
  testID,
  style,
  children,
}: PropsWithChildren<{
  active: boolean;
  accent?: string | null; // the section colour of the active tab
  icon: ReactNode;
  onPress: () => void;
  testID: string;
  style?: StyleProp<ViewStyle>;
}>) {
  const L = useLiquid();
  const calm = useCalm();
  const b = useSharedValue(0); // breathing
  const d = useSharedValue(0); // press
  const [id] = useState(() => nextId("tab"));
  useEffect(() => {
    b.value = 0;
    if (active && !calm)
      b.value = withRepeat(
        withSequence(
          withTiming(1, { duration: BREATHE_MS / 2 }),
          withTiming(0, { duration: BREATHE_MS / 2 }),
        ),
        -1,
      );
  }, [active, calm, b]);
  const press = (v: number) =>
    (d.value = withTiming(v, { duration: v ? 120 : 260, reduceMotion: ReduceMotion.Never }));
  const lens = useAnimatedStyle(() => ({
    transform: [
      { translateY: calm ? 0 : -d.value * 3 },
      { scale: calm ? 1 : 1 + b.value * 0.06 + d.value * 0.04 },
    ],
    shadowOpacity: Math.min(0.6, (active ? 0.35 + b.value * 0.25 : 0.12) + d.value * 0.25),
  }));
  const bright = useAnimatedStyle(() => ({ opacity: d.value * 0.45 + (active ? b.value * 0.25 : 0) }));
  const ring = active ? 1 : 0.45;
  const halo = accent ?? L.halo;
  return (
    <Pressable
      onPress={onPress}
      onPressIn={() => press(1)}
      onPressOut={() => press(0)}
      style={style}
      testID={testID}
      accessibilityRole="tab"
      accessibilityState={{ selected: active }}
    >
      <Animated.View style={[s.lens, { shadowColor: halo }, lens]}>
        <Svg width={SIZE} height={SIZE} style={StyleSheet.absoluteFill}>
          <Defs>
            <RadialGradient id={`${id}l`} cx="46%" cy="40%" r="58%">
              <Stop offset="0" stopColor={L.lensCore} />
              <Stop offset="0.6" stopColor={L.lensCore} stopOpacity={0.85} />
              <Stop offset="0.78" stopColor={L.lensRing[0]} stopOpacity={0.55 * ring} />
              <Stop offset="0.9" stopColor={L.lensRing[1]} stopOpacity={0.75 * ring} />
              <Stop offset="1" stopColor={L.lensRing[2]} stopOpacity={0.9 * ring} />
            </RadialGradient>
          </Defs>
          <Circle cx={20} cy={20} r={20} fill={`url(#${id}l)`} />
          {active && accent && <Circle cx={20} cy={20} r={18.6} fill="none" stroke={accent} strokeOpacity={0.7} strokeWidth={1.4} />}
          <Path d="M7 17 A14 14 0 0 1 18 6.5" stroke="#FFFFFF" strokeOpacity={0.95} strokeWidth={2.4} strokeLinecap="round" fill="none" />
          <Circle cx={29} cy={30} r={1.4} fill="#FFFFFF" fillOpacity={0.8} />
        </Svg>
        <Animated.View style={[s.bright, bright]} />
        <View style={s.icon}>{icon}</View>
      </Animated.View>
      {children}
    </Pressable>
  );
}

const s = StyleSheet.create({
  lens: {
    width: SIZE,
    height: SIZE,
    borderRadius: SIZE / 2,
    alignItems: "center",
    justifyContent: "center",
    shadowRadius: 5,
    shadowOffset: { width: 0, height: 0 }, // the halo stays around the lens, off the label under it
    elevation: 3,
  },
  bright: {
    position: "absolute",
    width: SIZE,
    height: SIZE,
    borderRadius: SIZE / 2,
    backgroundColor: "#FFFFFF",
  },
  icon: { transform: [{ scale: 1.12 }] }, // the lens magnifies the icon under it
});
