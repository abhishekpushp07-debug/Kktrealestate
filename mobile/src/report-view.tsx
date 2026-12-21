import { type ComponentProps, useEffect, useState } from "react";
import { LinearGradient } from "expo-linear-gradient";
import {
  Pressable,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from "react-native";

import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGrad, Path, Stop } from "react-native-svg";
import { Fit } from "./fit";
import { LiquidOrb, orbOf } from "./ui/liquid/Orb";
import { Glass, useCalm } from "./motion";
import { type Figure, type Json, listTitle, rowParts } from "./reports";
import { makeStyles } from "./theme";
import { LiquidSkin } from "./ui/liquid/Skin";

// AP-UI7 (REQ-1841): figures never count through other numbers; the totals block fades and rises in once
// (280 ms, one animated view for all of them, so a report opens as fast as before).
function CountUpFit(p: ComponentProps<typeof Fit>) {
  return <Fit {...p} />;
}

// AP-UI7 (REQ-1839): the Quiet Luxury headline card's silk: three slow light ribbons in the report's section
// colour over the right third, and ONE slow light sweep when the card appears (none under reduce motion).
function Silk({ tint }: { tint: [string, string] }) {
  const calm = useCalm();
  const [w, setW] = useState(0);
  const x = useSharedValue(0);
  useEffect(() => {
    if (!calm && w) x.value = withTiming(1, { duration: 2600, easing: Easing.inOut(Easing.quad) });
  }, [calm, w, x]);
  const sweep = useAnimatedStyle(() => ({ opacity: calm ? 0 : Math.sin(Math.PI * x.value) * 0.9, transform: [{ translateX: -120 + (w + 120) * x.value }, { rotate: "18deg" }] }));
  const r = (k: number) => `M${w * 0.6} ${150 - k * 22} C${w * 0.72} ${80 - k * 30}, ${w * 0.82} ${130 - k * 18}, ${w + 10} ${30 - k * 14}`;
  return (
    <View style={StyleSheet.absoluteFill} pointerEvents="none" onLayout={(e) => setW(e.nativeEvent.layout.width)}>
      {w > 0 && (
        <Svg width={w} height={160} style={StyleSheet.absoluteFill}>
          <Defs>
            <SvgGrad id="silk" x1="0" y1="0" x2="1" y2="0">
              <Stop offset="0" stopColor={tint[0]} stopOpacity={0} />
              <Stop offset="0.5" stopColor={tint[0]} stopOpacity={0.55} />
              <Stop offset="1" stopColor={tint[1]} stopOpacity={0.9} />
            </SvgGrad>
          </Defs>
          {[0, 1, 2].map((k) => (
            <Path key={k} d={r(k)} stroke="url(#silk)" strokeWidth={10 - k * 3} strokeOpacity={0.5 - k * 0.12} strokeLinecap="round" fill="none" />
          ))}
          {[0, 1, 2].map((k) => (
            <Path key={`h${k}`} d={r(k)} stroke="#FFFFFF" strokeWidth={1} strokeOpacity={0.45} fill="none" />
          ))}
        </Svg>
      )}
      <Animated.View style={[styles_.sweep, sweep]}>
        <LinearGradient colors={["rgba(255,255,255,0)", "rgba(255,255,255,0.35)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} />
      </Animated.View>
    </View>
  );
}
const styles_ = StyleSheet.create({ sweep: { position: "absolute", top: -40, bottom: -40, width: 70 } });

// AP-UI3: which head figure is the report's headline (the same one its Home card shows, cards.ts HEADLINES).
export const HERO: Record<string, string> = {
  "fin-1": "due",
  "fin-2": "collected",
  "fin-3": "overdue",
  "cash-day": "closing_cash_paise",
  "sal-1": "this_month",
  "cus-1": "customers",
  "inv-1": "available",
  "prj-1": "sold_pct",
  "uni-book": "total_deal_value",
};
const TILE = 20; // the figure size in a half tile
const CHAR_EM = 0.6;

// The headline totals (REQ-1412). AP-UI3: the headline is a full-width hero tile in the section accent; the
// other figures sit two a row (REQ-1456). A figure that cannot fit half width even at its smallest step or in its
// short form takes the full width (REQ-1457), so nothing is ever cut off.
export function Tiles({
  figures,
  hero,
  tint,
  blend,
}: {
  figures: Figure[];
  hero?: string;
  tint: [string, string];
  blend?: readonly string[]; // AP-UI4 Glass: the section's pastel blend, no solid accent bars
}) {
  const styles = useStyles();
  const calm = useCalm();
  const { width } = useWindowDimensions();
  // AP-UI7 (REQ-1841): one shared value fades + rises the whole totals block once (no layout-animation machinery)
  const up = useSharedValue(calm ? 1 : 0);
  useEffect(() => {
    if (!calm) up.value = withTiming(1, { duration: 280, easing: Easing.out(Easing.cubic) });
  }, [calm, up]);
  const rise = useAnimatedStyle(() => ({ opacity: 0.35 + 0.65 * up.value, transform: [{ translateY: 8 * (1 - up.value) }] }));
  if (!figures.length) return null; // HISTORY has no head totals
  const hi = Math.max(
    0,
    figures.findIndex((f) => f.key === hero),
  );
  const head = figures[hi];
  const rest = figures.filter((_, i) => i !== hi);
  const full = Math.min(width, 760) - 32;
  const half = (full - 10) / 2;
  const room = half - 30; // the tile's text box (padding + border)
  // AP-RC (JRN-1195): half width only when the full figure fits at full size; else the tile takes the full width
  const em = (t: string) => [...t].reduce((n, ch) => n + (/[,.\s]/.test(ch) ? 0.3 : CHAR_EM), 0);
  const fits = (f: Figure) => em(f.text) * TILE <= room;
  return (
    <Animated.View style={[styles.tiles, rise]} testID="report-totals">
      <Glass
        style={styles.hero}
        blend={blend}
        testID={`report-total-${head.key}`}
      >
        {!blend && (
          <LinearGradient
            colors={[`${tint[0]}38`, `${tint[1]}10`]}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 1 }}
            style={StyleSheet.absoluteFill}
          />
        )}
        {!blend && (
          <LinearGradient
            colors={tint}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 0 }}
            style={styles.glow}
          />
        )}
        <Silk tint={tint} />
        <Text style={styles.heroLabel}>
          {head.label}
        </Text>
        <CountUpFit
          text={head.text}
          short={null}
          size={34}
          style={{ ...styles.tileValue, ...styles.heroValue }}
          testID={`report-total-${head.key}-value`}
        />
        {!!head.sub && <Text style={styles.tileSub}>{head.sub}</Text>}
      </Glass>
      {rest.map((f) => (
        <Glass
          key={f.key}
          style={[styles.tile, { width: fits(f) ? half : full }]}
          blend={blend}
          testID={`report-total-${f.key}`}
        >
          {!blend && (
            <LinearGradient
              colors={tint}
              start={{ x: 0, y: 0 }}
              end={{ x: 1, y: 0 }}
              style={styles.glowThin}
            />
          )}
          <View style={styles.tileHead}>
            <Text style={styles.tileLabel}>
              {f.label}
            </Text>
            {/* AP-UI6: the tile's small orb, in its segment's colour (static) */}
            <LiquidOrb size={22} tint={orbOf(segOf(f.key))} />
          </View>
          <CountUpFit
            text={f.text}
            short={null}
            size={TILE}
            style={styles.tileValue}
            testID={`report-total-${f.key}-value`}
          />
          {!!f.sub && <Text style={styles.tileSub}>{f.sub}</Text>}
        </Glass>
      ))}
    </Animated.View>
  );
}

export function Insights({ lines }: { lines: string[] }) {
  const styles = useStyles();
  if (!lines.length) return null;
  return (
    <View style={styles.insights} testID="report-insights">
      <LiquidSkin radius={14} strength={0.7} />
      {lines.map((l) => (
        <Text key={l} style={styles.insight}>
          • {l}
        </Text>
      ))}
    </View>
  );
}

// A head list (bands, modes, months…): folded until tapped.
export function Fold({
  rid,
  path,
  rows,
  word,
}: {
  rid: string;
  path: string;
  rows: Json[];
  word: string;
}) {
  const styles = useStyles();
  const [open, setOpen] = useState(false);
  return (
    <View style={styles.fold}>
      <LiquidSkin radius={14} strength={0.7} />
      <Pressable
        onPress={() => setOpen((o) => !o)}
        style={styles.foldHead}
        testID={`report-fold-${path}`}
      >
        <Text style={styles.foldTitle}>{listTitle(path)}</Text>
        <Text
          style={styles.foldCount}
        >{`${rows.length} ${open ? "▲" : "▼"}`}</Text>
      </Pressable>
      {open &&
        rows.map((r, i) => (
          <Row
            key={i}
            rid={rid}
            row={r}
            word={word}
            depth={1}
            testID={`fold-${path}-${i}`}
          />
        ))}
    </View>
  );
}

// AP-RC (REQ-1821): the result card's segments, by each figure's own key (the reports share these field names), in
// this order; inside a segment the server's order. A key no rule knows goes to "Other", so no figure is ever left out.
const ORDER = ["Deal", "Billing", "Received", "Due", "Counts", "Progress", "Other"];
// tested in this order (a "…_due" or "…_received" key belongs there even when it also names the deal part)
const SEGMENTS: [string, RegExp][] = [
  ["Billing", /(^|_)billed(_pct)?$|^bills_raised$|^notbilled$|^not_yet_billed$/],
  ["Received", /(^|_)received(_pct)?$|^account_self$|^home_loan$|^loan$|^amount$|^collected_pct$|^[A-Z][A-Z_]+$/],
  ["Due", /(^|_)dues?$|^overdue|^d90$|^oldest_age$|^days_overdue$|^band_|^waived$|^advance|^net$|^refunds_owed$/],
  ["Deal", /^deal|agreement|^p5$|^total_p5$|^account$|^value$|^list_value$|^discount$|^price$|^rate$|^avg_rate$|^value_sold$|^unsold_value$/],
  ["Counts", /^(n|units|flats|sold|sold_regular|sold_family|hold|remaining|total|available|booked|blocked|not for sale|customers|bookings|sold_pct|floor_no|area|area_sqft)$|^pct\./i],
  ["Progress", /^(construction_pct|done|n_stages|progress_pct|days_to_sign|changes_total)$/],
];
export const segOf = (key: string) => SEGMENTS.find(([, re]) => re.test(key))?.[0] ?? "Other";
export function segmentsOf(figures: Figure[]): { name: string; figs: Figure[] }[] {
  const out = ORDER.map((name) => ({ name, figs: [] as Figure[] }));
  for (const f of figures) {
    const hit = SEGMENTS.find(([, re]) => re.test(f.key));
    out[ORDER.indexOf(hit ? hit[0] : "Other")].figs.push(f);
  }
  return out.filter((g) => g.figs.length);
}

// One list row: its title, the other words, every figure, and its sub-rows (two levels deep at most).
export function Row(p: {
  rid: string;
  row: Json;
  word: string;
  depth?: number;
  onPress?: () => void;
  testID: string;
}) {
  const styles = useStyles();
  const depth = p.depth ?? 0;
  const { title, words, figures, subs } = rowParts(p.rid, p.row, p.word);
  return (
    <Pressable
      onPress={p.onPress}
      disabled={!p.onPress}
      testID={p.testID}
      style={({ pressed }) => [
        depth ? styles.sub : styles.row,
        pressed && styles.pressed,
      ]}
    >
      {!depth && <LiquidSkin radius={14} strength={0.7} />}
      <View style={styles.rowHead}>
        {!!title && (
          <Text style={depth ? styles.subTitle : styles.title}>{title}</Text>
        )}
        {p.onPress && <Text style={styles.chev}>›</Text>}
      </View>
      {!!words.length && <Text style={styles.words}>{words.join(" · ")}</Text>}
      {segmentsOf(figures).map((g, gi) => (
        // AP-RC: one glass card, sections inside it: a hairline + caption, then one field per line (REQ-1822/1823)
        // AP-UI6 (REQ-1826): each segment is a recessed glass band with its own small liquid orb by the caption
        <View key={g.name} style={[styles.seg, gi > 0 && styles.segRule]} testID={`${p.testID}-seg-${g.name.toLowerCase()}`}>
          <View style={styles.segHead}>
            <LiquidOrb size={22} tint={orbOf(g.name)} />
            <Text style={styles.segName}>{g.name}</Text>
          </View>
          {g.figs.map((f) => (
            <View key={f.key} style={styles.line}>
              <Text style={styles.lineLabel}>{f.label}</Text>
              <Text style={styles.lineValue} accessibilityLabel={f.text} testID={`${p.testID}-${f.key}`}>
                {f.text}
              </Text>
            </View>
          ))}
        </View>
      ))}
      {depth < 2 &&
        subs.map((s) => (
          <View key={s.key} style={styles.subs}>
            <Text style={styles.subsTitle}>{listTitle(s.key)}</Text>
            {s.rows.slice(0, 50).map((r, i) => (
              <Row
                key={i}
                rid={p.rid}
                row={r}
                word={p.word}
                depth={depth + 1}
                testID={`${p.testID}-${s.key}-${i}`}
              />
            ))}
          </View>
        ))}
    </Pressable>
  );
}

const useStyles = makeStyles((c) => ({
  tiles: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 10,
    paddingHorizontal: 16,
  },
  tile: { padding: 14, paddingTop: 16, gap: 6, minHeight: 92 }, // a glass tile, half or full width
  hero: { width: "100%", padding: 18, paddingTop: 20, gap: 6, minHeight: 132 },
  heroLabel: { color: c.onGlass, fontSize: 14, fontWeight: "800" },
  glow: { position: "absolute", top: 0, left: 0, right: 0, height: 4 },
  glowThin: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: 3,
    opacity: 0.85,
  },
  tileValue: { color: c.onGlass },
  heroValue: { fontWeight: "300", letterSpacing: 0.4, textAlign: "right" }, // AP-UI7: thin, elegant, on the right
  tileLabel: { color: c.onGlassMuted, fontSize: 14, lineHeight: 19, fontWeight: "600", flexShrink: 1 }, // AP-RC: wraps, never cut
  tileSub: { color: c.onGlassMuted, fontSize: 14, lineHeight: 19 },
  insights: {
    marginHorizontal: 16,
    marginTop: 12,
    padding: 14,
    borderRadius: 14,
    backgroundColor: c.brandTertiary,
    gap: 6,
  },
  insight: { color: c.onBrandTertiary, fontSize: 13, lineHeight: 19 },
  fold: {
    marginHorizontal: 16,
    marginTop: 10,
    borderRadius: 14,
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.border,
  },
  foldHead: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    minHeight: 48,
    paddingHorizontal: 14,
  },
  foldTitle: { color: c.onSurfaceSecondary, fontSize: 14, fontWeight: "600" },
  foldCount: { color: c.muted, fontSize: 13 },
  row: {
    marginHorizontal: 16,
    marginBottom: 10,
    padding: 14,
    borderRadius: 14,
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.border,
    gap: 6,
  },
  sub: {
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderTopWidth: 1,
    borderTopColor: c.divider,
    gap: 4,
  },
  pressed: { opacity: 0.8 },
  rowHead: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 8,
  },
  title: { color: c.onSurface, fontSize: 17, lineHeight: 23, fontWeight: "800", flex: 1 },
  subTitle: {
    color: c.onSurfaceSecondary,
    fontSize: 15,
    lineHeight: 21,
    fontWeight: "700",
    flex: 1,
  },
  chev: { color: c.muted, fontSize: 22 },
  words: { color: c.onSurfaceTertiary, fontSize: 14, lineHeight: 20 },
  // AP-RC: ≥ 12 dp between segments, ≥ 6 dp between lines; the card grows instead of shrinking anything
  seg: {
    gap: 6,
    marginTop: 10,
    padding: 10,
    borderRadius: 16,
    backgroundColor: c.segBand,
    borderWidth: StyleSheet.hairlineWidth,
    borderColor: c.segBandRim,
  },
  segRule: {},
  segHead: { flexDirection: "row", alignItems: "center", gap: 8, marginBottom: 2 },
  tileHead: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between", gap: 6 },
  segName: { color: c.muted, fontSize: 14, fontWeight: "700", letterSpacing: 0.3 },
  line: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-between",
    alignItems: "baseline",
    columnGap: 12,
    rowGap: 2,
  },
  lineLabel: { color: c.onSurfaceSecondary, fontSize: 14, lineHeight: 20, flexShrink: 1 },
  lineValue: {
    color: c.onSurface,
    fontSize: 16,
    lineHeight: 22,
    fontWeight: "700",
    fontVariant: ["tabular-nums"],
    textAlign: "right",
    marginLeft: "auto",
  },
  subs: { marginTop: 4, borderRadius: 10, backgroundColor: c.surfaceTertiary },
  subsTitle: {
    color: c.muted,
    fontSize: 14,
    fontWeight: "700",
    paddingHorizontal: 12,
    paddingTop: 8,
  },
}));
