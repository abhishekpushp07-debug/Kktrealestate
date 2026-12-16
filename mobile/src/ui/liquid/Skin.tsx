// AP-UI5: the liquid skin drawn on every glass surface, behind its content (highlights never sit on digits):
// inner refraction, a caustic glow in the section accent, the bevel, the crescent specular + specular points,
// and the thin iridescent rim (REQ-1540). One SVG, sized once on layout; nothing animates here.
import { memo, useState } from "react";
import { StyleSheet, View } from "react-native";
import Svg, {
  Circle,
  Defs,
  LinearGradient,
  Path,
  RadialGradient,
  Rect,
  Stop,
} from "react-native-svg";

import { nextId, useLiquid } from "./tokens";

// A-UI5-r1: memoized; its props are plain values, so a parent re-render does not redraw the SVG.
export const LiquidSkin = memo(function LiquidSkin({
  radius = 22,
  accent,
  strength = 1,
  rim = true,
}: {
  radius?: number;
  accent?: string; // the section accent for the caustic (REQ-1500)
  strength?: number; // 0..1, quieter on small chips
  rim?: boolean;
}) {
  const L = useLiquid();
  const [s, setS] = useState({ w: 0, h: 0 });
  const [id] = useState(() => nextId("lq"));
  const { w, h } = s;
  const r = Math.max(0, Math.min(radius, w / 2, h / 2));
  const tl = `M0.9 ${h * 0.55} L0.9 ${r} A${r - 0.9} ${r - 0.9} 0 0 1 ${r} 0.9 L${w * 0.55} 0.9`;
  const br = `M${w - 0.9} ${h * 0.6} L${w - 0.9} ${h - r} A${r - 0.9} ${r - 0.9} 0 0 1 ${w - r} ${h - 0.9} L${w * 0.62} ${h - 0.9}`;
  return (
    <View
      pointerEvents="none"
      style={StyleSheet.absoluteFill}
      onLayout={(e) => {
        const { width, height } = e.nativeEvent.layout;
        if (Math.abs(width - w) > 0.5 || Math.abs(height - h) > 0.5)
          setS({ w: width, h: height });
      }}
    >
      {w > 0 && (
        <Svg width={w} height={h}>
          <Defs>
            <RadialGradient id={`${id}r`} cx="50%" cy="42%" r="70%">
              <Stop offset="0.55" stopColor={L.edge} stopOpacity={0} />
              <Stop
                offset="1"
                stopColor={L.edge}
                stopOpacity={L.edgeAlpha * strength}
              />
            </RadialGradient>
            <LinearGradient id={`${id}c`} x1="1" y1="1" x2="0.35" y2="0.35">
              <Stop
                offset="0"
                stopColor={accent ?? L.caustic}
                stopOpacity={L.causticAlpha * 0.55 * strength}
              />
              <Stop
                offset="1"
                stopColor={accent ?? L.caustic}
                stopOpacity={0}
              />
            </LinearGradient>
            <LinearGradient id={`${id}b`} x1="0" y1="0" x2="1" y2="1">
              <Stop
                offset="0"
                stopColor={L.bevelHi}
                stopOpacity={L.bevelHiAlpha}
              />
              <Stop offset="0.45" stopColor={L.bevelHi} stopOpacity={0} />
              <Stop offset="0.6" stopColor={L.bevelLo} stopOpacity={0} />
              <Stop
                offset="1"
                stopColor={L.bevelLo}
                stopOpacity={L.bevelLoAlpha}
              />
            </LinearGradient>
            <LinearGradient id={`${id}i`} x1="0" y1="0" x2="1" y2="1">
              <Stop offset="0" stopColor={L.rim[0]} />
              <Stop offset="0.36" stopColor={L.rim[1]} />
              <Stop offset="0.68" stopColor={L.rim[2]} />
              <Stop offset="1" stopColor={L.rim[3]} />
            </LinearGradient>
            <LinearGradient
              id={`${id}s`}
              gradientUnits="userSpaceOnUse"
              x1={0}
              y1={h * 0.55}
              x2={w * 0.55}
              y2={0}
            >
              <Stop offset="0" stopColor={L.spec} stopOpacity={0} />
              <Stop
                offset="0.45"
                stopColor={L.spec}
                stopOpacity={L.specAlpha * strength}
              />
              <Stop offset="1" stopColor={L.spec} stopOpacity={0} />
            </LinearGradient>
          </Defs>
          <Rect width={w} height={h} rx={r} fill={`url(#${id}r)`} />
          <Rect width={w} height={h} rx={r} fill={`url(#${id}c)`} />
          <Rect
            x={0.5}
            y={0.5}
            width={w - 1}
            height={h - 1}
            rx={r - 0.5}
            fill="none"
            stroke={`url(#${id}b)`}
            strokeWidth={1}
          />
          {rim && (
            <Rect
              x={1.2}
              y={1.2}
              width={w - 2.4}
              height={h - 2.4}
              rx={Math.max(0, r - 1.2)}
              fill="none"
              stroke={`url(#${id}i)`}
              strokeWidth={1.1}
              strokeOpacity={L.rimAlpha * strength}
            />
          )}
          <Path
            d={tl}
            fill="none"
            stroke={`url(#${id}s)`}
            strokeWidth={2.4}
            strokeLinecap="round"
          />
          <Path
            d={br}
            fill="none"
            stroke={L.spec}
            strokeOpacity={0.35 * strength}
            strokeWidth={1.2}
            strokeLinecap="round"
          />
          <Circle
            cx={r * 0.42 + 1.5}
            cy={r * 0.42 + 1.5}
            r={3.2}
            fill={L.spec}
            fillOpacity={0.16 * strength}
          />
          <Circle
            cx={r * 0.42 + 1.5}
            cy={r * 0.42 + 1.5}
            r={1.1}
            fill={L.spec}
            fillOpacity={L.specAlpha * 0.85 * strength}
          />
        </Svg>
      )}
    </View>
  );
});
