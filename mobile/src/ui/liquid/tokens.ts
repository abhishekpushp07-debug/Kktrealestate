// AP-UI5 "Liquid Satin Glass": the one material system (REQ-1499). Every surface reads its look from here:
// the iridescent rim (REQ-1540: cyan → pink → violet → gold), the bevel (light top-left, dark bottom-right),
// the crescent specular, the inner refraction (darker rim, clear centre) and the caustic glow in the section's
// accent. Pure tokens, no behaviour.
import { useTheme, type ThemeVariant } from "../../theme";

export type LiquidTokens = {
  rim: [string, string, string, string]; // the iridescent sweep
  rimAlpha: number;
  bevelHi: string;
  bevelHiAlpha: number;
  bevelLo: string;
  bevelLoAlpha: number;
  spec: string; // the crescent + specular points
  specAlpha: number;
  edge: string; // the refraction: the rim is darker/thicker, the centre clear
  edgeAlpha: number;
  caustic: string; // the default caustic when a surface has no section accent
  causticAlpha: number;
  lensCore: string; // the clear core of a round lens (tabs, knobs)
  lensRing: [string, string, string]; // pink → violet → teal outer rings
  halo: string;
  track: [string, string]; // the recessed capsule track (switches, sliders)
  trackGlow: string;
  void: string; // the black void behind glowing glass
};

const GLASS: LiquidTokens = {
  rim: ["#7FE7FF", "#FF9AD5", "#B79CFF", "#FFD58A"],
  rimAlpha: 0.95,
  bevelHi: "#FFFFFF",
  bevelHiAlpha: 0.95,
  bevelLo: "#1E1B4B",
  bevelLoAlpha: 0.28,
  spec: "#FFFFFF",
  specAlpha: 0.95,
  edge: "#2E2A7A",
  edgeAlpha: 0.14,
  caustic: "#B79CFF",
  causticAlpha: 0.5,
  lensCore: "#F4FBFF",
  lensRing: ["#FF99CC", "#AA88FF", "#88DDFF"],
  halo: "#AA88FF",
  track: ["#D9DCE8", "#EEF0F6"], // AP-UI7b (REQ-1846): Day switches sit in a soft white-grey glass track
  trackGlow: "#9FC8FF",
  void: "#05060E",
};

const NIGHT: LiquidTokens = {
  rim: ["#5FD4FF", "#FF7FC8", "#9C7CFF", "#F2C46B"],
  rimAlpha: 0.75,
  bevelHi: "#FFF3D6",
  bevelHiAlpha: 0.42,
  bevelLo: "#000000",
  bevelLoAlpha: 0.7,
  spec: "#FFF6E2",
  specAlpha: 0.8,
  edge: "#000000",
  edgeAlpha: 0.45,
  caustic: "#E2B94F", // gold rim lights
  causticAlpha: 0.55,
  lensCore: "#2A2633",
  lensRing: ["#FF7FC8", "#9C7CFF", "#5FD4FF"],
  halo: "#E2B94F",
  track: ["#121016", "#24202C"],
  trackGlow: "#E2B94F",
  void: "#030304",
};

const PEARL: LiquidTokens = {
  rim: ["#8FD3E8", "#F2A9C9", "#BFA6F0", "#E0B465"],
  rimAlpha: 0.9,
  bevelHi: "#FFFFFF",
  bevelHiAlpha: 1,
  bevelLo: "#6B5642",
  bevelLoAlpha: 0.3,
  spec: "#FFFFFF",
  specAlpha: 1,
  edge: "#7A6248",
  edgeAlpha: 0.12,
  caustic: "#D9A75A", // a bronze caustic
  causticAlpha: 0.45,
  lensCore: "#FFFDF8",
  lensRing: ["#F2A9C9", "#BFA6F0", "#8FD3E8"],
  halo: "#D9A75A",
  track: ["#D8CBB8", "#EDE3D3"],
  trackGlow: "#FFFFFF",
  void: "#3A2F25",
};

export const LIQUID: Record<ThemeVariant, LiquidTokens> = {
  glass: GLASS,
  night: NIGHT,
  pearl: PEARL,
};

export function useLiquid(): LiquidTokens & { variant: ThemeVariant } {
  const { variant } = useTheme();
  return { ...LIQUID[variant], variant };
}

// Unique SVG gradient ids (react-native-web shares one DOM id space).
let ids = 0;
export const nextId = (p: string) => `${p}${++ids}`;
