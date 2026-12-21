// AP-UI7b: the Apple-light Day controls (REQ-1846), the glass ✕ that empties a search, the glossy glass
// checkbox and the menu press band (JRN-1227), and the ✓ morph mark (REQ-1843). Night keeps its AP-UI6 look:
// only the ✕, the band and the ✓ (behaviour, not skin) show there too. No new package: svg + reanimated + gradient.
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useState } from "react";
import { Pressable, type StyleProp, StyleSheet, Text, TextInput, type TextStyle, View, type ViewStyle } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withSpring, withTiming, ZoomIn } from "react-native-reanimated";
import Svg, { Path } from "react-native-svg";

import { useCalm } from "../../motion";
import { useTheme } from "../../theme";
import { useNameTip } from "./Orb";

// Day = the "glass" variant (Night and Pearl keep their own look).
export const useDay = () => useTheme().variant === "glass";

// White liquid glass with a soft shadow (the r3 Apple-light reference, drawn in our own tokens).
export const DAY_GLASS: ViewStyle = {
  backgroundColor: "#FFFFFF",
  borderColor: "#FFFFFF",
  borderWidth: 1,
  shadowColor: "#2B2F6B",
  shadowOpacity: 0.16,
  shadowRadius: 14,
  shadowOffset: { width: 0, height: 5 },
  elevation: 3,
};
export const DAY_TRACK: ViewStyle = { backgroundColor: "rgba(226,229,240,0.92)", borderColor: "rgba(255,255,255,0.95)" };
export const DAY_INK = "#1E1B4B";

// The pressed menu item sits on a soft glass band (JRN-1227). Same items, same order: style only.
export function useBand(): ViewStyle {
  const day = useDay();
  return { backgroundColor: day ? "rgba(61,91,245,0.12)" : "rgba(183,156,255,0.2)", borderRadius: 14 };
}

const SEARCH = "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4.2-4.2";
const CROSS = "M7 7l10 10M17 7L7 17";
const CHECK = "M5 12.5l4.5 4.5L19 7.5";

// The glass ✕: empties the field (the same as deleting the text by hand). Icon-only → it says its name.
export function GlassX({ onPress, testID, name = "Clear search", light }: { onPress: () => void; testID: string; name?: string; light?: boolean }) {
  const day = useDay() || !!light; // light: the field is white in every theme
  const tip = useNameTip(name, "right", true);
  return (
    <Pressable
      onPress={onPress}
      onLongPress={tip.onLongPress}
      delayLongPress={tip.delayLongPress}
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel={name}
      testID={testID}
      style={({ pressed }) => [st.x, day ? DAY_GLASS : st.xNight, pressed && { transform: [{ scale: 0.92 }] }]}
    >
      <Svg width={14} height={14} viewBox="0 0 24 24" fill="none" stroke={day ? DAY_INK : "#F1F3FD"} strokeWidth={2.6} strokeLinecap="round">
        <Path d={CROSS} />
      </Svg>
      {tip.tip}
    </Pressable>
  );
}

// A search field: the caller's own input (Night) or a white glass pill with a lens icon (Day); a glass ✕ once
// there is text. Same value, same handler, same placeholder, same testID.
export function GlassSearch(p: {
  value: string;
  onChangeText: (t: string) => void;
  placeholder: string;
  placeholderTextColor?: string;
  style?: StyleProp<TextStyle>;
  wrapStyle?: StyleProp<ViewStyle>;
  autoCorrect?: boolean;
  testID: string;
  clearTestID?: string;
  whiteField?: boolean; // the caller's field is white in every theme (its ✕ is the light glass one)
}) {
  const day = useDay();
  return (
    <View style={[st.wrap, p.wrapStyle]}>
      <TextInput
        value={p.value}
        onChangeText={p.onChangeText}
        placeholder={p.placeholder}
        placeholderTextColor={day ? "#5B6280" : p.placeholderTextColor}
        autoCorrect={p.autoCorrect}
        style={[p.style, day && [DAY_GLASS, st.dayInput], p.value !== "" && st.roomForX]}
        testID={p.testID}
      />
      {day && (
        <View style={st.lens} pointerEvents="none">
          <Svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke="#5B6280" strokeWidth={2.4} strokeLinecap="round">
            <Path d={SEARCH} />
          </Svg>
        </View>
      )}
      {p.value !== "" && (
        <View style={st.xBox}>
          <GlassX onPress={() => p.onChangeText("")} testID={p.clearTestID ?? `${p.testID}-clear`} light={p.whiteField} />
        </View>
      )}
    </View>
  );
}

// The glossy glass checkbox: a clear glass square; when on, a deep blue-violet gloss fills it and the white
// check springs in. Still under reduce motion.
export function GlassCheck({ on, testID }: { on: boolean; testID?: string }) {
  const calm = useCalm();
  const day = useDay();
  const s = useSharedValue(on ? 1 : 0);
  useEffect(() => {
    s.value = calm ? (on ? 1 : 0) : on ? withSpring(1, { damping: 9, stiffness: 260 }) : withTiming(0, { duration: 120 });
  }, [on, calm, s]);
  const fill = useAnimatedStyle(() => ({ opacity: Math.min(1, s.value) }));
  const mark = useAnimatedStyle(() => ({ transform: [{ scale: 0.4 + 0.6 * s.value }], opacity: Math.min(1, s.value) }));
  return (
    <View style={[st.box, day ? DAY_GLASS : st.boxNight]} testID={testID} accessibilityState={{ checked: on }}>
      <Animated.View style={[StyleSheet.absoluteFill, fill]}>
        <LinearGradient colors={["#5B7CFF", "#3D5BF5", "#5A35D6"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={[StyleSheet.absoluteFill, st.r7]} />
        <LinearGradient colors={["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"]} start={{ x: 0.5, y: 0 }} end={{ x: 0.5, y: 0.6 }} style={[st.gloss, st.r7]} />
      </Animated.View>
      <Animated.View style={mark}>
        <Svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round">
          <Path d={CHECK} />
        </Svg>
      </Animated.View>
    </View>
  );
}

// The ✓ morph mark: the label gives way to "✓ Done" for a moment (REQ-1843).
export function DoneMark({ color, testID }: { color: string; testID: string }) {
  const calm = useCalm();
  return (
    <Animated.View entering={calm ? undefined : ZoomIn.springify().damping(12)} style={st.done} testID={testID}>
      <Svg width={18} height={18} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round">
        <Path d={CHECK} />
      </Svg>
      <Text style={[st.doneText, { color }]}>Done</Text>
    </Animated.View>
  );
}

// A success is already known in code → show the ✓ for ~0.7 s, then run the same next step as before.
export function useDoneFlash(ms = 700) {
  const [done, setDone] = useState<string | null>(null);
  const flash = (key: string) =>
    new Promise<void>((resolve) => {
      setDone(key);
      setTimeout(() => {
        setDone(null);
        resolve();
      }, ms);
    });
  return { done, flash };
}

const st = StyleSheet.create({
  wrap: { position: "relative", zIndex: 2 },
  dayInput: { borderRadius: 24, paddingLeft: 40, color: DAY_INK },
  roomForX: { paddingRight: 52 },
  lens: { position: "absolute", left: 14, top: 0, bottom: 0, justifyContent: "center" },
  xBox: { position: "absolute", right: 8, top: 0, bottom: 0, justifyContent: "center" },
  x: { width: 32, height: 32, borderRadius: 16, alignItems: "center", justifyContent: "center" },
  xNight: { backgroundColor: "rgba(255,255,255,0.16)", borderWidth: 1, borderColor: "rgba(255,255,255,0.3)" },
  box: { width: 24, height: 24, borderRadius: 7, alignItems: "center", justifyContent: "center", overflow: "hidden" },
  boxNight: { backgroundColor: "rgba(255,255,255,0.1)", borderWidth: 1.5, borderColor: "rgba(255,255,255,0.45)" },
  r7: { borderRadius: 7 },
  gloss: { position: "absolute", left: 1, right: 1, top: 1, height: "55%" },
  done: { flexDirection: "row", alignItems: "center", gap: 6 },
  doneText: { fontSize: 15, fontWeight: "700" },
});
