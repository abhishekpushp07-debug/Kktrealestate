// AP-UI5 Elastic Slider look (Reference 2), only on the slider that already exists (the 3-notch text size): a
// glowing thread (pink → cyan → pale gold) that sags under the glass sphere; when the value changes the sag
// springs to the new notch with a small overshoot. Reduce motion: it moves at once (no spring).
// Visual only: the notches keep their own taps.
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, {
  useAnimatedProps,
  useSharedValue,
  withSpring,
} from "react-native-reanimated";
import Svg, { Defs, LinearGradient, Path, Stop } from "react-native-svg";

import { useCalm } from "../../motion";
import { nextId } from "./tokens";

const APath = Animated.createAnimatedComponent(Path);
export const THREAD_SPRING = { damping: 9, stiffness: 160, mass: 0.8 }; // a soft overshoot

export function ElasticThread({
  index,
  count,
  inset = 32, // the centre of the first/last notch from the edges
  top = 11,
}: {
  index: number;
  count: number;
  inset?: number;
  top?: number;
}) {
  const calm = useCalm();
  const [w, setW] = useState(0);
  const [id] = useState(() => nextId("thread"));
  const x = useSharedValue(-1);
  const target = w ? inset + ((w - inset * 2) * index) / Math.max(1, count - 1) : 0;
  useEffect(() => {
    if (!w) return;
    x.value = calm || x.value < 0 ? target : withSpring(target, THREAD_SPRING);
  }, [target, w, calm, x]);
  const sag = 5;
  const props = useAnimatedProps(() => {
    const cx = x.value < 0 ? 0 : x.value;
    const y = top + sag;
    return {
      d: `M${inset} ${top} Q${(inset + cx) / 2} ${top + 1} ${cx} ${y} Q${(cx + w - inset) / 2} ${top + 1} ${w - inset} ${top}`,
    };
  });
  return (
    <View
      pointerEvents="none"
      style={StyleSheet.absoluteFill}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
    >
      {w > 0 && (
        <Svg width={w} height={top + sag + 10}>
          <Defs>
            <LinearGradient id={id} x1="0" y1="0" x2="1" y2="0">
              <Stop offset="0" stopColor="#FF8FC8" />
              <Stop offset="0.55" stopColor="#7FE7FF" />
              <Stop offset="1" stopColor="#FFE0A0" />
            </LinearGradient>
          </Defs>
          <APath animatedProps={props} stroke={`url(#${id})`} strokeOpacity={0.35} strokeWidth={7} fill="none" strokeLinecap="round" />
          <APath animatedProps={props} stroke={`url(#${id})`} strokeWidth={2.4} fill="none" strokeLinecap="round" />
        </Svg>
      )}
    </View>
  );
}
