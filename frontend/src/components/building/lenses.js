// Phase A3-2: Building view lenses. Pure functions; every colour carries a glyph or label too.
export const STATUS_META = {
  Available: ["#1f9d6b", "●"],
  Hold: ["#d99a1e", "◐"],
  Booked: ["#2f6fd6", "■"],
  Sold: ["#7a4cc2", "★"],
  Blocked: ["#7b8794", "✕"],
  "Not for sale": ["#475467", "⊘"],
};
export const STATUS_ORDER = Object.keys(STATUS_META);
const PALETTE = [
  "#0f766e",
  "#b45309",
  "#7c3aed",
  "#be123c",
  "#0369a1",
  "#4d7c0f",
  "#a16207",
  "#334155",
];
const TEAL = ["#cfeee9", "#8fd6cb", "#3fb3a3", "#16877b", "#0b5650"];
const DAY_BANDS = [
  [30, "< 30 days"],
  [90, "30–90 days"],
  [180, "90–180 days"],
  [365, "180–365 days"],
  [Infinity, "> 1 year"],
];
const UNSOLD = new Set(["Available", "Hold", "Blocked", "Not for sale"]);

export const LENSES = [
  ["status", "Status"],
  ["type", "Type"],
  ["price", "₹ / sq ft"],
  ["days", "Days unsold"],
  ["facing", "Facing"],
];

const rate = (f) =>
  f.price_paise && f.super_builtup_sqft ? f.price_paise / 100 / f.super_builtup_sqft : null;
const days = (f) =>
  f.created_at ? Math.floor((Date.now() - new Date(f.created_at).getTime()) / 864e5) : null;

function keyed(flats, pick) {
  const keys = [...new Set(flats.map(pick).filter(Boolean))].sort();
  const color = Object.fromEntries(keys.map((k, i) => [k, PALETTE[i % PALETTE.length]]));
  return { keys, color };
}

// Returns { of(flat) -> {key, color}, legend: [{key, label, color}] }
export function buildLens(lens, flats) {
  if (lens === "type" || lens === "facing") {
    const pick = (f) => (lens === "type" ? f.flat_type_code : f.facing) || "—";
    const { keys, color } = keyed(flats, pick);
    color["—"] = color["—"] || "#94a3b8";
    return {
      of: (f) => ({ key: pick(f), color: color[pick(f)] }),
      legend: keys.map((k) => ({ key: k, label: k, color: color[k] })),
    };
  }
  if (lens === "price") {
    const rs = flats
      .map(rate)
      .filter((x) => x)
      .sort((a, b) => a - b);
    const cuts = [0.2, 0.4, 0.6, 0.8].map((q) => rs[Math.floor(q * (rs.length - 1))] || 0);
    const band = (r) => (r == null ? -1 : cuts.filter((c) => r > c).length);
    const fmt = (x) => `₹${Math.round(x).toLocaleString("en-IN")}`;
    const lab = (i) =>
      i === 0
        ? `≤ ${fmt(cuts[0])}`
        : i === 4
          ? `> ${fmt(cuts[3])}`
          : `${fmt(cuts[i - 1])}–${fmt(cuts[i])}`;
    return {
      of: (f) => {
        const b = band(rate(f));
        return { key: String(b), color: b < 0 ? "#cbd5e1" : TEAL[b] };
      },
      legend: [
        ...(rs.length ? TEAL.map((c, i) => ({ key: String(i), label: lab(i), color: c })) : []),
        { key: "-1", label: "Not priced", color: "#cbd5e1" },
      ],
    };
  }
  if (lens === "days") {
    const band = (f) => {
      if (!UNSOLD.has(f.status)) return "sold";
      const d = days(f);
      return d == null ? "unknown" : String(DAY_BANDS.findIndex(([m]) => d < m));
    };
    const heat = ["#d1fae5", "#fde68a", "#fdba74", "#f87171", "#b91c1c"];
    return {
      of: (f) => {
        const b = band(f);
        return { key: b, color: b === "sold" ? "#e2e8f0" : heat[+b] || "#cbd5e1" };
      },
      legend: [
        ...DAY_BANDS.map(([, l], i) => ({ key: String(i), label: l, color: heat[i] })),
        { key: "sold", label: "Booked / Sold", color: "#e2e8f0" },
      ],
    };
  }
  return {
    of: (f) => ({ key: f.status, color: STATUS_META[f.status]?.[0] || "#94a3b8" }),
    legend: STATUS_ORDER.map((s) => ({ key: s, label: s, color: STATUS_META[s][0] })),
  };
}
