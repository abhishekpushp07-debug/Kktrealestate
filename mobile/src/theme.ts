// Design tokens for this app: Light and Dark (AP-UI), plus the in-app System / Light / Dark pick.
//
// The keys match the "color" block of /app/design_guidelines.json. Fill the
// values from that file (or from the user's brand colors). Keep every key; do
// not add a second theme or colors file; do not write color literals in
// components.
//
// How the names work: a plain key is a background, and its `on` partner is the
// text or icon color that sits on top of it. Always use them as a pair.
//   <View style={{ backgroundColor: colors.brandPrimary }}>
//     <Text style={{ color: colors.onBrandPrimary }}>Continue</Text>
//   </View>
//
// Styling a screen or component: build the sheet with makeStyles so colors
// and layout live together and follow the active scheme:
//   const useStyles = makeStyles((colors) => ({
//     card: { backgroundColor: colors.surfaceSecondary, padding: 16 },
//     title: { color: colors.onSurfaceSecondary, fontSize: 16 },
//   }));
//   function Screen() {
//     const styles = useStyles();
//     return <View style={styles.card}><Text style={styles.title}>Hi</Text></View>;
//   }
// For color props that are not styles (icon color, placeholderTextColor,
// ActivityIndicator) read useTheme().colors inside the component.
// Never call StyleSheet.create with color values at module level; it cannot
// follow the scheme.
//
// To support dark mode later: add `dark` to `themes` with every key filled.
// Nothing else changes; the device setting takes over automatically.
// Feel free to add as many new colors as you need to support the design guidelines.

import { useMemo, useSyncExternalStore } from "react";
import { Appearance, StyleSheet, useColorScheme } from "react-native";

import { storage } from "./utils/storage";

export type ColorScheme = "light" | "dark";

const light = {
  // AP-UI4 Glass (the default): a navy page; every front element is the reference's bright pastel frosted
  // glass (iridescent lavender/pink/mint/sky/peach, a white top highlight, a thin white rim) with deep-indigo text.
  // AP-UI6: the page is the pearl-lilac day aurora, so the text straight on it is deep indigo (≥ 7:1)
  surface: "#EEE8FA", // screen canvas: pearl lilac
  onSurface: "#1E1B4B",
  onBg: "#1E1B4B",
  onBgMuted: "#45427A",
  surfaceSecondary: "#FBFAFF", // solid list rows
  onSurfaceSecondary: "#1E2547",
  surfaceTertiary: "#EEEAF8", // inputs, chips, sub-rows
  onSurfaceTertiary: "#434A6B",
  surfaceInverse: "#1E1B4B", // the deep indigo header bar
  onSurfaceInverse: "#FFFFFF",
  onSurfaceInverseMuted: "#C7C9EE",
  muted: "#3F4373",

  // Brand
  brand: "#1E1B4B",
  onBrand: "#FFFFFF",
  brandPrimary: "#2B2770",
  onBrandPrimary: "#FFFFFF",
  brandSecondary: "#B8860B", // the ERP gold
  onBrandSecondary: "#FFFFFF",
  brandTertiary: "#FFF3D1",
  onBrandTertiary: "#6B4A00",

  // Status
  success: "#04694A",
  successSoft: "#DDF5EA",
  errorSoft: "#FDE3E1",
  onSuccess: "#FFFFFF",
  warning: "#9A4A07",
  onWarning: "#FFFFFF",
  error: "#B42318",
  onError: "#FFFFFF",
  info: "#1D4ED8",
  onInfo: "#FFFFFF",
  offline: "#5B6170", // the grey offline band (README §7)
  onOffline: "#FFFFFF",

  // Glass (AP-UI): panes over the pastel gradient; figures always sit on a pane.
  glass: "rgba(255,255,255,0.82)",
  glassSolid: "rgba(255,255,255,0.62)", // AP-UI6: crystal-clear glass, the aurora shows through (indigo text ≥ 7:1)
  glassBorder: "rgba(255,255,255,0.95)",
  glassShadow: "#5B4B9A",
  onGlass: "#1E1B4B", // deep indigo on glass
  onGlassMuted: "#383C70",
  irisA: "#E2D4FF", // the iridescent overlay of panes: lavender → pink → mint
  irisB: "#FFDAEC",
  irisC: "#D2F7EA",
  irisAlpha: "0.9",
  peek: "#FFFFFF", // the cards peeking out of a folder
  meshBase: "#EEE8FA", // AP-UI6: under the day aurora
  meshBase2: "#0E1540",
  meshA: "#4338CA",
  meshB: "#1D4ED8",
  meshC: "#0F766E",
  meshD: "#6D28D9",
  meshAlpha: "0.4",
  bgA: "#E7DEFF", // lavender
  bgB: "#FFE3F0", // pink
  bgC: "#D8F5E9", // mint

  // The devotional cover (the same in both themes)
  cover: "#120A05",
  onCover: "#FFF6E0",
  coverShade: "rgba(0,0,0,0.55)",
  coverShadeClear: "rgba(0,0,0,0)",
  scrim: "rgba(5,8,25,0.55)",

  // AP-UI2 accents
  pillA: "#DB2777", // v1 pink → violet glow pill (white text ≥ 4.5:1 on both ends)
  pillB: "#7C3AED",
  glow: "#8B7CFF",
  ringA: "#A78BFA", // lavender → pink → cyan (the reference's orb rings)
  ringB: "#F472B6",
  ringC: "#22D3EE",
  ringTrack: "rgba(233,223,255,0.35)",
  discHi: "#FFFFFF", // the frosted glass discs (orb faces, icon bubbles)
  discBase: "#F5F3FF",
  discEdge: "#E6E0FA",
  discRim: "rgba(244,114,182,0.45)",
  onDisc: "#1E2A8A",
  live: "#0E9F6E",
  amber: "#B7791F",
  orb: "#1B1F3B",
  onOrb: "#FFFFFF",
  heading: "#2E2A7A",
  barGlass: "rgba(255,255,255,0.88)",
  // Lines
  border: "#E3DEF2",
  borderStrong: "#C9C2E3",
  divider: "#E9E5F5",
  segBand: "rgba(30,27,75,0.06)", // AP-UI6: a recessed glass band (report segments)
  segBandRim: "rgba(255,255,255,0.85)",
};

export type ThemeColors = { [K in keyof typeof light]: string };

// AP-UI Dark: deep navy / indigo, smoky glass, light text, the ERP gold.
const dark: ThemeColors = {
  surface: "#0A0E22",
  onSurface: "#EEF0FF",
  onBg: "#EEF0FF",
  onBgMuted: "#E4E7FA", // AP-UI6: ≥ 4.5:1 over the aurora
  irisA: "rgba(0,0,0,0)", // Night keeps the smoky glass: no iridescence
  irisB: "rgba(0,0,0,0)",
  irisC: "rgba(0,0,0,0)",
  irisAlpha: "0",
  surfaceSecondary: "#151A36",
  onSurfaceSecondary: "#E3E6FA",
  surfaceTertiary: "#1D2347",
  onSurfaceTertiary: "#E2E5F7",
  surfaceInverse: "#12163A",
  onSurfaceInverse: "#FFFFFF",
  onSurfaceInverseMuted: "#B3B8DF",
  muted: "#F1F3FD",
  brand: "#E2B94F",
  onBrand: "#0A0E22",
  brandPrimary: "#E2B94F",
  onBrandPrimary: "#14110A",
  brandSecondary: "#E2B94F",
  onBrandSecondary: "#14110A",
  brandTertiary: "#3B300F",
  onBrandTertiary: "#F6D88A",
  success: "#5DD6A4",
  successSoft: "rgba(3,32,24,0.82)", // AP-UI6: a dark jelly under the green words
  errorSoft: "rgba(48,8,10,0.82)",
  onSuccess: "#062A1C",
  warning: "#F3B062",
  onWarning: "#2A1603",
  error: "#FF8A80",
  onError: "#2A0703",
  info: "#93B4FF",
  onInfo: "#0A1430",
  offline: "#3A4058",
  onOffline: "#FFFFFF",
  glass: "rgba(24,29,64,0.55)",
  glassSolid: "rgba(12,16,44,0.74)", // AP-UI6: clearer navy glass over the aurora; light text stays ≥ 4.5:1
  glassBorder: "rgba(255,255,255,0.14)",
  glassShadow: "#000000",
  onGlass: "#F4F6FF",
  onGlassMuted: "#DDE1F5",
  peek: "#1F2650",
  meshBase: "#040407", // AP-UI5: the black-bronze void behind the silk
  meshBase2: "#0A1030",
  meshA: "#14B8A6",
  meshB: "#D946EF",
  meshC: "#7C3AED",
  meshD: "#0EA5E9",
  meshAlpha: "0.34",
  bgA: "#0B1026", // navy
  bgB: "#1D1655", // indigo
  bgC: "#0C2A3A", // deep teal
  cover: "#120A05",
  onCover: "#FFF6E0",
  coverShade: "rgba(0,0,0,0.55)",
  coverShadeClear: "rgba(0,0,0,0)",
  scrim: "rgba(0,0,0,0.6)",
  pillA: "#2563EB",
  pillB: "#4F46E5",
  glow: "#38BDF8",
  ringA: "#38BDF8", // cyan → gold
  ringB: "#8CCBC0",
  ringC: "#E2B94F",
  ringTrack: "rgba(56,189,248,0.16)",
  discHi: "#3B4870",
  discBase: "#18203D",
  discEdge: "#0E1328",
  discRim: "rgba(125,211,252,0.45)",
  onDisc: "#F1F5FF",
  live: "#34D399",
  amber: "#F5B544",
  orb: "#05070F",
  onOrb: "#E2B94F",
  heading: "#EEF0FF",
  barGlass: "rgba(12,16,36,0.55)",
  border: "#262D55",
  borderStrong: "#3A4272",
  divider: "#222949",
  segBand: "rgba(0,0,0,0.22)",
  segBandRim: "rgba(255,255,255,0.12)",
};

// AP-UI5 Pearl (from the light reference): champagne/pearl satin silk, clear lenses, dark bronze-grey text.
const pearl: ThemeColors = {
  ...light,
  surface: "#EFE6D8",
  onSurface: "#2F2620",
  onBg: "#2F2620", // ≥ 7:1 on the champagne page
  onBgMuted: "#4A3D32",
  surfaceSecondary: "#FFFDF8",
  onSurfaceSecondary: "#2F2620",
  surfaceTertiary: "#F3ECE1",
  onSurfaceTertiary: "#4A3E34",
  surfaceInverse: "#3A2F25",
  muted: "#4A3D32",
  brand: "#3A2F25",
  brandPrimary: "#5B4632",
  glass: "rgba(255,253,248,0.62)",
  glassSolid: "rgba(255,253,248,0.72)", // a clear lens over the pearl silk
  glassBorder: "rgba(255,255,255,0.95)",
  glassShadow: "#7A6248",
  onGlass: "#2F2620",
  onGlassMuted: "#54473B",
  irisA: "#FFF8EC",
  irisB: "#F6ECF2",
  irisC: "#EEF5F1",
  irisAlpha: "0.55",
  peek: "#FFFDF8",
  meshBase: "#EFE6D8",
  meshBase2: "#E4D6C1",
  meshA: "#FFFFFF",
  meshB: "#D9C3A0",
  meshC: "#F6EEE2",
  meshD: "#CDB48E",
  meshAlpha: "0.5",
  bgA: "#F6EFE4",
  bgB: "#EFE2D0",
  bgC: "#E6D8C4",
  pillA: "#8C5A2B", // bronze → plum (white text ≥ 4.5:1)
  pillB: "#6B3F6E",
  glow: "#B08A55",
  ringA: "#C9A46A",
  ringB: "#E0A9C0",
  ringC: "#8FB9C9",
  ringTrack: "rgba(122,98,72,0.18)",
  discHi: "#FFFFFF",
  discBase: "#FBF6EE",
  discEdge: "#E8DCCB",
  discRim: "rgba(201,164,106,0.55)",
  onDisc: "#3A2F25",
  orb: "#2A211B",
  onOrb: "#F3D9A4",
  heading: "#2F2620",
  barGlass: "rgba(255,252,246,0.86)",
  border: "#E2D6C4",
  borderStrong: "#CBB99F",
  divider: "#E9DFD0",
  segBand: "rgba(107,86,66,0.07)",
  segBandRim: "rgba(255,255,255,0.9)",
};

export const defaultScheme = "light" satisfies ColorScheme;

export const themes: { light: ThemeColors; dark?: ThemeColors } = {
  light,
  dark,
};

// In-app theme toggle, only after `dark` exists in `themes`. Call
// setColorScheme("dark"), setColorScheme("light"), or setColorScheme(null) to
// follow the device. Every useTheme() consumer re-renders. Persisting the
// choice and re-applying it on launch is the toggle's job.
export function setColorScheme(scheme: ColorScheme | null) {
  // RN 0.86 re-reads the device scheme only for the literal "unspecified";
  // null would pin useColorScheme() to null and the app to light.
  Appearance.setColorScheme?.(scheme ?? "unspecified");
}

// Keep native surfaces (alerts, pickers, navigation chrome) on the schemes this
// app ships: light only forces light; once `dark` exists the device decides.
// Optional call because react-native-web does not implement it.
setColorScheme?.(themes.dark ? null : defaultScheme);

// AP-UI (REQ-1426): the person's pick in Settings (System / Light / Dark), remembered on the phone.
export type ThemePref = "system" | "light" | "dark" | "pearl";
// AP-UI5: the look actually on screen. Glass = "light", Night = "dark", Pearl = a light scheme with its own palette.
export type ThemeVariant = "glass" | "night" | "pearl";
const PREF_KEY = "theme_pref";
let pref: ThemePref = "light"; // AP-UI4: Glass is the default ("light" = Glass, "dark" = Night)
const listeners = new Set<() => void>();
const subscribe = (f: () => void) => {
  listeners.add(f);
  return () => {
    listeners.delete(f);
  };
};

// AP-UI5: the day look the theme switch returns to from Night (Glass unless Pearl was picked last).
let lastDay: "light" | "pearl" = "light";
export function flipNight(night: boolean) {
  setThemePref(night ? "dark" : lastDay);
}

export function setThemePref(p: ThemePref, save = true) {
  pref = p;
  if (p === "light" || p === "pearl") lastDay = p;
  setColorScheme(p === "system" ? null : p === "pearl" ? "light" : p); // native chrome follows; web has no Appearance setter
  listeners.forEach((f) => f());
  if (save) void storage.setItem(PREF_KEY, p);
}

export async function loadThemePref() {
  void textSizePref.load();
  void appCalmPref.load();
  const p = await storage.getItem<string>(PREF_KEY, "light");
  if (p === "light" || p === "dark" || p === "system" || p === "pearl")
    setThemePref(p, false);
}

export const useThemePref = (): ThemePref =>
  useSyncExternalStore(
    subscribe,
    () => pref,
    () => pref,
  );

export function useTheme(): {
  scheme: ColorScheme;
  colors: ThemeColors;
  variant: ThemeVariant;
} {
  const system = useColorScheme();
  const p = useThemePref();
  if (p === "pearl") return { scheme: "light", colors: pearl, variant: "pearl" };
  const scheme: ColorScheme =
    p !== "system" ? p : system === "dark" ? "dark" : "light";
  return {
    scheme,
    colors: themes[scheme] ?? themes.light,
    variant: scheme === "dark" ? "night" : "glass",
  };
}

// Themed StyleSheet: returns a hook that builds the sheet from the active
// scheme's colors and memoizes it until the scheme changes.
type NamedStyles = Parameters<typeof StyleSheet.create>[0];

export function makeStyles<T extends NamedStyles>(
  factory: (colors: ThemeColors) => T,
): () => Readonly<T> {
  return function useStyles(): Readonly<T> {
    const { colors } = useTheme();
    const k = TEXT_SCALES[useTextSize()];
    return useMemo(
      () => StyleSheet.create(scaleText(factory(colors), k)),
      [colors, k],
    );
  };
}

// AP-UI2: the in-app text size (Small / Normal / Large) scales every fontSize / lineHeight; figures still fit (Fit).
export type TextSize = "small" | "normal" | "large";
export const TEXT_SCALES: Record<TextSize, number> = {
  small: 0.9,
  normal: 1,
  large: 1.15,
};
function scaleText<T extends NamedStyles>(styles: T, k: number): T {
  if (k === 1) return styles;
  const out: Record<string, unknown> = {};
  for (const [name, st] of Object.entries(styles)) {
    const o = { ...(st as Record<string, unknown>) };
    for (const f of ["fontSize", "lineHeight"])
      if (typeof o[f] === "number")
        o[f] = Math.round((o[f] as number) * k * 10) / 10;
    out[name] = o;
  }
  return out as T;
}

// AP-UI2: two more remembered app settings, the same store pattern as the theme.
function makePref<V extends string>(
  key: string,
  initial: V,
  valid: readonly V[],
) {
  let value = initial;
  const subs = new Set<() => void>();
  const sub = (f: () => void) => {
    subs.add(f);
    return () => {
      subs.delete(f);
    };
  };
  return {
    set(v: V, save = true) {
      value = v;
      subs.forEach((f) => f());
      if (save) void storage.setItem(key, v);
    },
    async load() {
      const v = await storage.getItem<string>(key, initial);
      if (valid.includes(v as V)) this.set(v as V, false);
    },
    use: (): V =>
      useSyncExternalStore(
        sub,
        () => value,
        () => value,
      ),
  };
}
export const textSizePref = makePref<TextSize>("text_size", "normal", [
  "small",
  "normal",
  "large",
]);
export const appCalmPref = makePref<"on" | "off">("app_calm", "off", [
  "on",
  "off",
]);
export const useTextSize = textSizePref.use;
export const useAppCalm = () => appCalmPref.use() === "on";
