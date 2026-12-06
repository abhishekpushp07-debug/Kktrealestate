import { esc, pct } from "@/lib/pwcharts";

export const SECTION = {
  fin: {
    c1: "#17694a",
    c2: "#d9b45a",
    c2a: "rgba(217,180,90,.55)",
    c2s: "#f4eedc",
    t: ["#2fa865", "#d9b45a", "#0f5c3d"],
  },
  cus: {
    c1: "#143b8c",
    c2: "#c9d2de",
    c2a: "rgba(201,210,222,.6)",
    c2s: "#eef2fb",
    t: ["#2f6fe4", "#c9d2de", "#143b8c"],
  },
  inv: {
    c1: "#0c5256",
    c2: "#e9e4d8",
    c2a: "rgba(233,228,216,.6)",
    c2s: "#eef6f5",
    t: ["#0c7c78", "#e9e4d8", "#0c5256"],
  },
  prj: {
    c1: "#4a2370",
    c2: "#d8a48f",
    c2a: "rgba(216,164,143,.55)",
    c2s: "#f5eef8",
    t: ["#6b3fa0", "#d8a48f", "#3d1f5c"],
  },
  enq: {
    c1: "#7a4206",
    c2: "#d9bf8c",
    c2a: "rgba(217,191,140,.55)",
    c2s: "#f8f0e1",
    t: ["#b8681a", "#d9bf8c", "#6e3d08"],
  },
  sal: {
    c1: "#6d1f38",
    c2: "#c9a24a",
    c2a: "rgba(201,162,74,.5)",
    c2s: "#f8eef0",
    t: ["#a3304f", "#c9a24a", "#5c1a2e"],
  },
};

// A2: a report's section from its code; FIN keeps its /powerful/fin/... API path
export const secOf = (code) =>
  ({ CUS: "cus", INV: "inv", PRJ: "prj", ENQ: "enq", SAL: "sal" })[String(code).slice(0, 3)] ||
  "fin";
export const SEC_NAME = {
  fin: "Financials",
  cus: "Customers",
  inv: "Inventories",
  prj: "Projects",
  enq: "Inquiries",
  sal: "Sales & Bookings",
};

export const secVars = (s) => ({
  "--c1": s.c1,
  "--c2": s.c2,
  "--c2a": s.c2a,
  "--c2s": s.c2s,
  "--t1": s.t[0],
  "--t2": s.t[1],
  "--t3": s.t[2],
});

// stored jewel per project / tower (from /powerful/meta); meaning colours never change with the jewel
export function makeJewels(meta) {
  const pal = Object.fromEntries((meta?.palette || []).map((j) => [j.name, j]));
  const tw = Object.fromEntries((meta?.towers || []).map((t) => [t.id, pal[t.jewel]]));
  const pj = Object.fromEntries((meta?.projects || []).map((p) => [p.id, pal[p.jewel]]));
  return {
    tower: (id) => tw[id] || null,
    project: (id) => pj[id] || null,
    meaning: meta?.meaning || {},
  };
}

export const jewelVars = (j) =>
  j
    ? {
        "--g1": j.g1,
        "--g2": j.g2,
        "--ring": j.ring,
        "--t1": j.triad[0],
        "--t2": j.triad[1],
        "--t3": j.triad[2],
        "--tint": j.tint,
        "--c1": j.acc,
        "--c2": j.ring,
        "--c2s": j.tint,
      }
    : {};

export const jdotHtml = (j) =>
  j
    ? `<i class="pw-jdot" style="background:linear-gradient(135deg,${j.g1},${j.g2})" title="${esc(j.name)}"></i>`
    : "";

export const GLYPH = { pos: "✓ ", neg: "⚑ " };
export { pct };
