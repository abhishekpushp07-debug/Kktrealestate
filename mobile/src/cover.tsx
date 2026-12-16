import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import {
  type ComponentRef,
  type Ref,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  PanResponder,
  Platform,
  Pressable,
  Text,
  TextInput,
  useWindowDimensions,
  View,
} from "react-native";
import Animated, {
  Easing,
  ReduceMotion,
  useAnimatedStyle,
  withRepeat,
  useSharedValue,
  withTiming,
} from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Svg, { Defs, Ellipse, RadialGradient, Stop } from "react-native-svg";

import {
  DEITIES,
  PIN_IDLE_CLEAR_MS,
  PIN_PAUSE_MS,
  todaysDeity,
} from "./config";
import { useCalm } from "./motion";
import { makeStyles, useTheme } from "./theme";

// README §2. Nothing but the picture and its Devanagari name; "Link this phone" only when not linked.
type Props =
  | { mode: "shield" }
  | { mode: "unlinked"; onLink: () => void }
  | { mode: "linked"; onPin: (pin: string) => void };

const SWIPE_PX = 40;
const ARC_MS = 320; // AP-UI: ≤ 350 ms

export function Cover(props: Props) {
  const [index, setIndex] = useState(todaysDeity);
  const [prev, setPrev] = useState<number | null>(null);
  const [dir, setDir] = useState(1);
  const { width, height } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const styles = useStyles();
  const calm = useCalm();
  const input = useRef<ComponentRef<typeof TextInput>>(null);
  const p = useSharedValue(1); // 0 → 1 over one transition
  const drag = useSharedValue(0); // the finger, for a little parallax while it moves
  const clear = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  useEffect(() => () => clearTimeout(clear.current), []);
  const go = (d: number) => {
    setDir(d);
    setIndex((i) => {
      setPrev(i);
      return (i + (d > 0 ? 1 : DEITIES.length - 1)) % DEITIES.length;
    });
    p.value = 0;
    // under reduced motion the style below is a pure cross-fade, which still runs (ReduceMotion.Never)
    p.value = withTiming(1, {
      duration: ARC_MS,
      easing: Easing.out(Easing.cubic),
      reduceMotion: ReduceMotion.Never,
    });
    clearTimeout(clear.current);
    clear.current = setTimeout(() => setPrev(null), ARC_MS + 30);
  };
  const goRef = useRef(go);
  goRef.current = go;
  const pan = useMemo(
    () =>
      PanResponder.create({
        onStartShouldSetPanResponder: () => true,
        onPanResponderMove: (_, g) => {
          drag.value = g.dx;
        },
        onPanResponderRelease: (_, g) => {
          drag.value = withTiming(0, { duration: 200 });
          if (Math.abs(g.dx) > SWIPE_PX && Math.abs(g.dx) > Math.abs(g.dy))
            goRef.current(g.dx < 0 ? 1 : -1);
          input.current?.focus(); // tapping anywhere brings the keyboard up (linked cover only)
        },
      }),
    [drag],
  );
  // AP-UI: the next picture arrives on a gentle arc (slide + slight tilt + depth); reduced motion = a fade.
  const inStyle = useAnimatedStyle(() => {
    if (calm) return { opacity: p.value };
    const q = 1 - p.value;
    return {
      opacity: 0.4 + 0.6 * p.value,
      transform: [
        { perspective: 900 },
        { translateX: dir * width * 0.3 * q + drag.value * 0.18 },
        { rotateY: `${-dir * 14 * q}deg` },
        { rotateZ: `${dir * 4 * q + drag.value * 0.006}deg` },
        { scale: 0.92 + 0.08 * p.value },
      ],
    };
  });
  const outStyle = useAnimatedStyle(() =>
    calm
      ? { opacity: 1 - p.value }
      : {
          opacity: 1 - p.value,
          transform: [
            { translateX: -dir * width * 0.12 * p.value },
            { scale: 1 - 0.06 * p.value },
          ],
        },
  );
  const titleStyle = useAnimatedStyle(() => ({
    opacity:
      p.value * (calm ? 1 : Math.max(0.35, 1 - Math.abs(drag.value) / width)),
  }));
  // AP-UI2: a soft glow breathing behind the name (still when motion is reduced).
  const breath = useSharedValue(0);
  useEffect(() => {
    if (!calm)
      breath.value = withRepeat(withTiming(1, { duration: 3200 }), -1, true);
  }, [calm, breath]);
  const glowStyle = useAnimatedStyle(() => ({
    opacity: 0.55 + 0.45 * breath.value,
    transform: [{ scale: 0.94 + 0.08 * breath.value }],
  }));
  const deity = DEITIES[index];
  const fill = { width, height };
  return (
    <View
      style={styles.root}
      testID="cover-surface"
      {...(props.mode === "shield" ? {} : pan.panHandlers)}
    >
      {/* each picture keeps its own layer (keyed), so the arc never shows a half-swapped picture */}
      {prev !== null && (
        <Animated.View
          key={`out-${prev}`}
          style={[styles.picture, fill, outStyle]}
        >
          <Image source={DEITIES[prev].image} style={fill} contentFit="cover" />
        </Animated.View>
      )}
      <Animated.View
        key={`in-${index}`}
        style={[styles.picture, fill, inStyle]}
      >
        <Image
          source={deity.image}
          style={fill}
          contentFit="cover"
          testID="cover-picture"
        />
      </Animated.View>
      {[1, DEITIES.length - 1].map((k) => (
        // the neighbours load ahead (1 px, invisible) so the next swipe has its picture ready
        <Image
          key={`pre-${k}`}
          source={DEITIES[(index + k) % DEITIES.length].image}
          style={styles.preload}
        />
      ))}
      <LinearGradient
        colors={[colors.coverShade, colors.coverShadeClear]}
        style={styles.topShade}
      />
      <Animated.View
        style={[styles.glow, { top: insets.top + 6 }, glowStyle]}
        pointerEvents="none"
      >
        <Svg width={260} height={130}>
          <Defs>
            <RadialGradient id="coverGlow" cx="50%" cy="50%" r="50%">
              <Stop offset="0" stopColor="#FFD58A" stopOpacity={0.55} />
              <Stop offset="1" stopColor="#FFD58A" stopOpacity={0} />
            </RadialGradient>
          </Defs>
          <Ellipse cx={130} cy={65} rx={130} ry={65} fill="url(#coverGlow)" />
        </Svg>
      </Animated.View>
      <View
        style={[
          styles.dots,
          { bottom: insets.bottom + (props.mode === "unlinked" ? 72 : 28) },
        ]}
        pointerEvents="none"
        testID="cover-dots"
      >
        {DEITIES.map((d, i) => (
          <View
            key={d.name}
            style={[styles.dot, i === index && styles.dotOn]}
          />
        ))}
      </View>
      <Animated.Text
        style={[styles.title, { top: insets.top + 44 }, titleStyle]}
        testID="cover-title"
      >
        {deity.name}
      </Animated.Text>
      {props.mode === "linked" && <HiddenPin ref={input} onPin={props.onPin} />}
      {props.mode === "unlinked" && (
        <>
          <LinearGradient
            colors={[colors.coverShadeClear, colors.coverShade]}
            style={styles.bottomShade}
          />
          <Pressable
            testID="link-this-phone-button"
            onPress={props.onLink}
            hitSlop={8}
            style={({ pressed }) => [
              styles.link,
              { bottom: insets.bottom + 20 },
              pressed && styles.pressed,
            ]}
          >
            <Text style={styles.linkText}>Link this phone</Text>
          </Pressable>
        </>
      )}
    </View>
  );
}

// The invisible focused input: no box, no dots, no keypad of our own. 6+ digits go after a 1.5-s pause, 10 at once.
function HiddenPin({
  onPin,
  ref,
}: {
  onPin: (pin: string) => void;
  ref: Ref<ComponentRef<typeof TextInput>>;
}) {
  const [value, setValue] = useState("");
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const styles = useStyles();
  useEffect(() => () => clearTimeout(timer.current), []);
  const send = (digits: string) => {
    setValue("");
    onPin(digits);
  };
  const onChangeText = (raw: string) => {
    const digits = raw.replace(/\D/g, "").slice(0, 10);
    clearTimeout(timer.current);
    if (digits.length === 10) return send(digits);
    setValue(digits);
    const ready = digits.length >= 6;
    timer.current = setTimeout(
      () => (ready ? send(digits) : setValue("")),
      ready ? PIN_PAUSE_MS : PIN_IDLE_CLEAR_MS,
    );
  };
  return (
    <TextInput
      ref={ref}
      testID="cover-field"
      value={value}
      onChangeText={onChangeText}
      autoFocus
      caretHidden
      contextMenuHidden
      keyboardType="number-pad"
      secureTextEntry={Platform.OS !== "web"}
      autoComplete="off"
      autoCorrect={false}
      importantForAutofill="no"
      importantForAccessibility="no"
      maxLength={10}
      style={styles.hidden}
    />
  );
}

const useStyles = makeStyles((c) => ({
  root: { flex: 1, backgroundColor: c.cover, overflow: "hidden" },
  picture: { position: "absolute", top: 0, left: 0, pointerEvents: "none" },
  glow: { position: "absolute", alignSelf: "center" },
  dots: {
    position: "absolute",
    alignSelf: "center",
    flexDirection: "row",
    gap: 8,
  },
  dot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: c.onCover,
    opacity: 0.6,
    shadowColor: "#000000",
    shadowOpacity: 0.6,
    shadowRadius: 3,
    shadowOffset: { width: 0, height: 0 },
  },
  dotOn: { width: 18, opacity: 0.95 },
  preload: {
    position: "absolute",
    width: 1,
    height: 1,
    opacity: 0,
    pointerEvents: "none",
  },
  topShade: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: 220,
    pointerEvents: "none",
  },
  bottomShade: {
    position: "absolute",
    bottom: 0,
    left: 0,
    right: 0,
    height: 140,
    pointerEvents: "none",
  },
  title: {
    position: "absolute",
    left: 24,
    right: 24,
    textAlign: "center",
    color: c.onCover,
    fontSize: 34,
    lineHeight: 52,
    fontWeight: "600",
    letterSpacing: 1,
    textShadowColor: c.coverShade,
    textShadowOffset: { width: 0, height: 2 },
    textShadowRadius: 12,
    pointerEvents: "none",
    userSelect: "none",
  },
  link: {
    position: "absolute",
    alignSelf: "center",
    minHeight: 44,
    paddingHorizontal: 20,
    justifyContent: "center",
  },
  linkText: {
    color: c.onCover,
    fontSize: 13,
    opacity: 0.85,
    letterSpacing: 0.3,
  },
  pressed: { opacity: 0.6 },
  hidden: {
    position: "absolute",
    top: 0,
    left: 0,
    width: 1,
    height: 1,
    opacity: 0,
    color: c.coverShadeClear,
  },
}));
