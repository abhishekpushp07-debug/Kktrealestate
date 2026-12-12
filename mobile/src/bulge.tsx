// AP-UI2 fix: the bulge pull-to-refresh (v2 Bulge Volume). Pulling down at the top stretches a glossy drop;
// letting go past the mark calls the screen's own refresh and hands over to the radar sweep on the centre orb.
// Android + web use this; iOS keeps the native RefreshControl as the fallback (its bounce owns the pull there).
import { LinearGradient } from "expo-linear-gradient";
import { useSyncExternalStore } from "react";
import { Platform, StyleSheet } from "react-native";
import { Gesture } from "react-native-gesture-handler";
import Animated, {
  interpolate,
  runOnJS,
  type SharedValue,
  useAnimatedScrollHandler,
  useAnimatedStyle,
  useSharedValue,
  withSpring,
  withTiming,
} from "react-native-reanimated";

import { useCalm } from "./motion";
import { useTheme } from "./theme";

export const BULGE = Platform.OS !== "ios"; // where the custom pull runs
const MARK = 70; // the pull (after resistance) that triggers a refresh

// A short "radar" signal for the centre orb (a refresh that is not the session's own).
let radarUntil = 0;
const subs = new Set<() => void>();
export function radar(ms = 1400) {
  radarUntil = Date.now() + ms;
  subs.forEach((f) => f());
  setTimeout(() => subs.forEach((f) => f()), ms + 20);
}
export const useRadar = () =>
  useSyncExternalStore(
    (f) => (subs.add(f), () => void subs.delete(f)),
    () => Date.now() < radarUntil,
    () => false,
  );

export function useBulge(onRefresh: () => void) {
  const y = useSharedValue(0);
  const pull = useSharedValue(0);
  const fire = () => {
    radar();
    onRefresh();
  };
  const onScroll = useAnimatedScrollHandler((e) => {
    y.value = e.contentOffset.y;
  });
  const native = Gesture.Native();
  const pan = Gesture.Pan()
    .enabled(BULGE)
    .activeOffsetY(8)
    .failOffsetX([-24, 24])
    .onUpdate((e) => {
      pull.value =
        y.value <= 0 && e.translationY > 0
          ? Math.min(150, e.translationY * 0.55)
          : 0;
    })
    .onEnd(() => {
      if (pull.value >= MARK) runOnJS(fire)();
      pull.value = withSpring(0, { damping: 14, stiffness: 160 });
    });
  return { pull, onScroll, gesture: Gesture.Simultaneous(pan, native) };
}

// The drop: a gradient teardrop that stretches with the pull; the content leans down a little with it.
export function BulgeDrop({
  pull,
  top,
}: {
  pull: SharedValue<number>;
  top: number;
}) {
  const { colors } = useTheme();
  const calm = useCalm();
  const a = useAnimatedStyle(() => {
    const p = pull.value;
    return {
      opacity: interpolate(p, [0, 16, MARK], [0, 0.7, 1], "clamp"),
      height: 26 + p * (calm ? 0 : 0.55),
      width: interpolate(p, [0, MARK, 150], [26, 34, 30], "clamp"),
      transform: [{ translateY: calm ? 0 : p * 0.35 }],
    };
  });
  const ready = useAnimatedStyle(() => ({
    opacity: withTiming(pull.value >= MARK ? 1 : 0, { duration: 150 }),
  }));
  return (
    <Animated.View
      style={[s.drop, { top }, a]}
      pointerEvents="none"
      testID="bulge-drop"
    >
      <LinearGradient
        colors={[colors.ringA, colors.pillA]}
        start={{ x: 0.5, y: 0 }}
        end={{ x: 0.5, y: 1 }}
        style={StyleSheet.absoluteFill}
      />
      <Animated.View style={[s.shine, ready]} />
    </Animated.View>
  );
}
export const useLean = (pull: SharedValue<number>) => {
  const calm = useCalm();
  return useAnimatedStyle(() => ({
    transform: [{ translateY: calm ? 0 : pull.value * 0.3 }],
  }));
};

const s = StyleSheet.create({
  drop: {
    position: "absolute",
    alignSelf: "center",
    zIndex: 5,
    overflow: "hidden",
    borderTopLeftRadius: 14,
    borderTopRightRadius: 14,
    borderBottomLeftRadius: 40,
    borderBottomRightRadius: 40,
  },
  shine: {
    position: "absolute",
    left: 6,
    right: 6,
    bottom: 6,
    height: 8,
    borderRadius: 4,
    backgroundColor: "rgba(255,255,255,0.8)",
  },
});
