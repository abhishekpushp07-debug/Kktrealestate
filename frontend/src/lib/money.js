/* global BigInt */
/** 3T REQ-715: rate × area in whole rupees, exactly as the server (Decimal(str(rate)) × Decimal(str(area)), half-up). */
const dec = (x) => {
  const m = /^(-?)(\d*)(?:\.(\d*))?$/.exec(String(x).trim());
  if (!m || (!m[2] && !m[3])) return null;
  const frac = m[3] || "";
  return { n: BigInt(`${m[1]}${m[2] || "0"}${frac}`), scale: frac.length };
};

export const mulRound = (a, b) => {
  const x = dec(a);
  const y = dec(b);
  if (!x || !y) return Math.round(Number(a) * Number(b));
  const p = x.n * y.n;
  const d = BigInt(10) ** BigInt(x.scale + y.scale);
  const neg = p < BigInt(0);
  const ap = neg ? -p : p;
  let q = ap / d;
  if ((ap % d) * BigInt(2) >= d) q += BigInt(1);
  return Number(neg ? -q : q);
};

/** Same as the server's price_model.round_rule: the project's rounding, half-up (ties away from zero). */
export const roundRule = (v, rule) => {
  const step = rule === "nearest_100" ? 100 : rule === "nearest_1000" ? 1000 : 0;
  if (!step || v == null) return v;
  const q = Math.floor((Math.abs(v) + step / 2) / step) * step;
  return v < 0 ? -q : q;
};

export const ROUND_LABEL = { nearest_100: "nearest ₹100", nearest_1000: "nearest ₹1,000" };

export const lumpSum = (rate, area) =>
  rate === "" || rate == null || !Number(area) ? null : mulRound(rate, area);
