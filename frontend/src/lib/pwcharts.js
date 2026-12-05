/* Phase A1: Powerful reports SVG chart kit (ported from the approved gallery v3). Returns escaped SVG strings. */
const RS = (p) => p / 100;
const isNarrow = () => typeof window !== "undefined" && window.innerWidth < 600;
export function inr(p, d = 2) {
  const r = RS(p),
    a = Math.abs(r),
    s = r < 0 ? "−" : "";
  if (a >= 1e7) return `${s}₹${(a / 1e7).toFixed(d)} Cr`;
  if (a >= 1e5) return `${s}₹${(a / 1e5).toFixed(d)} L`;
  return `${s}₹${a.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
}
export function exact(p) {
  const r = RS(p);
  return (
    (r < 0 ? "−₹" : "₹") +
    Math.abs(r).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  );
}
export const pct = (a, b, d = 1) => (b ? ((a * 100) / b).toFixed(d) : "0.0") + " %";
export const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"]/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
  );
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
export const mlabel = (m) => `${MON[+m.slice(5) - 1]} ${m.slice(2, 4)}`;

function axisMax(v) {
  if (v <= 0) return 1;
  const e = Math.pow(10, Math.floor(Math.log10(v))),
    n = v / e;
  return ([1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].find((x) => n <= x) || 10) * e;
}
function yGrid(W, H, L, T, B, max, fmt) {
  let g = "";
  for (let i = 0; i <= 4; i++) {
    const y = T + ((H - T - B) * (4 - i)) / 4;
    g += `<line x1="${L}" x2="${W - 8}" y1="${y}" y2="${y}" stroke="#ece5d6" stroke-width="1"/>`;
    g += `<text x="${L - 6}" y="${y + 4}" font-size="11" text-anchor="end" fill="#7a8396">${fmt((max * i) / 4)}</text>`;
  }
  return g;
}

export function stackedBars(cats, series, o = {}) {
  const W = o.w || (isNarrow() ? 420 : 720),
    H = o.h || 300,
    L = 64,
    T = 14,
    B = 34,
    fmt = o.fmt || ((v) => inr(v, 0));
  const tots = cats.map((_, i) => series.reduce((a, s) => a + (s.values[i] || 0), 0));
  const max = axisMax(Math.max(...tots));
  const bw = ((W - L - 8) / cats.length) * 0.62,
    step = (W - L - 8) / cats.length;
  let g = yGrid(W, H, L, T, B, max, fmt);
  cats.forEach((c, i) => {
    let y = H - B;
    const x = L + step * i + (step - bw) / 2;
    series.forEach((s) => {
      const h = ((s.values[i] || 0) / max) * (H - T - B);
      if (h > 0)
        g +=
          `<rect x="${x}" y="${y - h}" width="${bw}" height="${h}" fill="${s.color}" rx="2">` +
          `<title>${esc(s.label)} ${esc(c)}: ${inr(s.values[i])}</title></rect>`;
      y -= h;
    });
    if (o.top)
      g += `<text x="${x + bw / 2}" y="${y - 4}" font-size="10" text-anchor="middle" fill="#4a5468">${fmt(tots[i])}</text>`;
    g += `<text x="${x + bw / 2}" y="${H - B + 16}" font-size="11" text-anchor="middle" fill="#4a5468">${esc(c)}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function hStacked(rows, series, o = {}) {
  const W = isNarrow() ? 420 : o.w || 520,
    rh = 34,
    L = o.L || 130,
    H = rows.length * rh + 10;
  const tots = rows.map((_, i) => series.reduce((a, s) => a + (s.values[i] || 0), 0));
  const max = Math.max(...tots) || 1;
  let g = "";
  rows.forEach((r, i) => {
    let x = L;
    const y = 6 + i * rh;
    g += `<text x="${L - 8}" y="${y + 17}" font-size="12" text-anchor="end" fill="#1b2233">${esc(r)}</text>`;
    series.forEach((s) => {
      const w = ((s.values[i] || 0) / max) * (W - L - 70);
      if (w > 0)
        g += `<rect x="${x}" y="${y + 4}" width="${w}" height="20" fill="${s.color}"><title>${esc(s.label)}: ${inr(s.values[i])}</title></rect>`;
      x += w;
    });
    g += `<text x="${x + 6}" y="${y + 18}" font-size="11" fill="#4a5468">${inr(tots[i], 1)}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function hbars(list, color, o = {}) {
  const W = isNarrow() ? 420 : o.w || 520,
    rh = o.rh || 26,
    L = o.L || 150,
    H = list.length * rh + 6,
    fmt = o.fmt || ((v) => inr(v, 1));
  const max = Math.max(...list.map((x) => x[1])) || 1;
  let g = "";
  list.forEach(([l, v], i) => {
    const y = 3 + i * rh,
      w = (v / max) * (W - L - 80);
    g += `<text x="${L - 8}" y="${y + rh / 2 + 4}" font-size="12" text-anchor="end" fill="#1b2233">${esc(l)}</text>`;
    g += `<rect x="${L}" y="${y + 4}" width="${Math.max(w, 1)}" height="${rh - 9}" rx="4" fill="${color}"/>`;
    g += `<text x="${L + w + 6}" y="${y + rh / 2 + 4}" font-size="11" fill="#4a5468">${fmt(v)}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function donut(parts, center, sub, fmt = (v) => inr(v, 1)) {
  const W = 260,
    R = 92,
    r = 58,
    cx = 130,
    cy = 110,
    tot = parts.reduce((a, p) => a + p.value, 0) || 1;
  let a0 = -Math.PI / 2,
    g = "";
  parts.forEach((p) => {
    const a1 = a0 + (p.value / tot) * Math.PI * 2,
      big = a1 - a0 > Math.PI ? 1 : 0;
    const P = (a, rr) => `${cx + rr * Math.cos(a)},${cy + rr * Math.sin(a)}`;
    if (p.value > 0)
      g +=
        `<path d="M${P(a0, R)} A${R},${R} 0 ${big} 1 ${P(a1 - 0.0001, R)} L${P(a1 - 0.0001, r)} A${r},${r} 0 ${big} 0 ${P(a0, r)} Z" fill="${p.color}">` +
        `<title>${esc(p.label)}: ${fmt(p.value)}</title></path>`;
    a0 = a1;
  });
  g +=
    `<text x="${cx}" y="${cy - 2}" font-size="19" font-weight="700" text-anchor="middle" fill="#1b2233"` +
    ` font-family="Cormorant Garamond, serif">${esc(center)}</text>`;
  g += `<text x="${cx}" y="${cy + 16}" font-size="11" text-anchor="middle" fill="#7a8396">${esc(sub)}</text>`;
  const leg = parts
    .map(
      (p) =>
        `<span><i style="background:${p.color}"></i>${esc(p.label)} · ${fmt(p.value)} (${pct(p.value, tot)})</span>`,
    )
    .join("");
  return `<svg viewBox="0 0 ${W} 220" role="img" style="max-width:300px;margin:auto">${g}</svg><div class="legend">${leg}</div>`;
}

export function waterfall(steps, o = {}) {
  const W = o.w || (isNarrow() ? 430 : 760),
    H = o.h || 330,
    L = 70,
    T = 24,
    B = 54;
  const max = axisMax(Math.max(...steps.map((s) => s.value)));
  const step = (W - L - 8) / steps.length,
    bw = step * 0.6;
  let g = yGrid(W, H, L, T, B, max, (v) => inr(v, 0)),
    lvl = 0,
    prevTop = null;
  const Y = (v) => H - B - (v / max) * (H - T - B);
  steps.forEach((s, i) => {
    const x = L + step * i + (step - bw) / 2;
    let y0, y1, col;
    if (s.kind === "total" || s.kind === "sub") {
      y0 = 0;
      y1 = s.value;
      lvl = s.value;
      col = s.color;
    } else if (s.kind === "plus") {
      y0 = lvl;
      y1 = lvl + s.value;
      lvl = y1;
      col = s.color;
    } else {
      y0 = lvl - s.value;
      y1 = lvl;
      lvl = y0;
      col = s.color;
    }
    g +=
      `<rect x="${x}" y="${Y(y1)}" width="${bw}" height="${Math.max(Y(y0) - Y(y1), 1.5)}" rx="3" fill="${col}">` +
      `<title>${esc(s.label)}: ${exact(s.value)}</title></rect>`;
    if (prevTop !== null)
      g += `<line x1="${x - (step - bw)}" x2="${x}" y1="${Y(prevTop)}" y2="${Y(prevTop)}" stroke="#9aa2b2" stroke-dasharray="3 3"/>`;
    prevTop = s.kind === "minus" ? y0 : y1;
    g +=
      `<text x="${x + bw / 2}" y="${Y(y1) - 6}" font-size="${isNarrow() ? 10.5 : 12}" font-weight="700" text-anchor="middle"` +
      ` fill="#1b2233">${s.kind === "minus" ? "−" : s.kind === "plus" ? "+" : ""}${inr(s.value, isNarrow() ? 1 : 2)}</text>`;
    s.label
      .split("|")
      .forEach(
        (ln, k) =>
          (g += `<text x="${x + bw / 2}" y="${H - B + 17 + k * 14}" font-size="11.5" text-anchor="middle" fill="#4a5468">${esc(ln)}</text>`),
      );
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function funnel(steps, c1, c2, lost, o = {}) {
  const W = isNarrow() ? 520 : 760,
    rh = 46,
    H = steps.length * rh + 12,
    top = steps[0].n || 1;
  let g = "";
  steps.forEach((s, i) => {
    const w = 140 + (s.n / top) * (W - 340),
      x = (W - 120 - w) / 2,
      y = 6 + i * rh;
    const op = o.solid ? 1 : 1 - i * 0.11; // solid keeps white labels ≥ 4.5:1 on every step
    g += `<rect x="${x}" y="${y}" width="${w}" height="${rh - 8}" rx="8" fill="${i % 2 ? c2 : c1}" opacity="${op}"/>`;
    g += `<text x="${x + w / 2}" y="${y + 24}" font-size="13.5" font-weight="700" text-anchor="middle" fill="#fff">${esc(s.s)} · ${s.n}</text>`;
    g += `<text x="${W - 110}" y="${y + 18}" font-size="12" fill="#1b2233" font-weight="700">${pct(s.n, top, 0)}</text>`;
    if (i)
      g += `<text x="${W - 110}" y="${y + 33}" font-size="10.5" fill="#7a8396">${pct(s.n, steps[i - 1].n, 0)} of step before</text>`;
  });
  g += `<text x="12" y="${H - 6}" font-size="12" fill="#c0392b" font-weight="700">Lost · ${lost}</text>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function line(cats, series, o = {}) {
  const W = isNarrow() ? 400 : o.w || 520,
    H = o.h || 220,
    L = 60,
    T = 14,
    B = 30,
    fmt = o.fmt || ((v) => inr(v, 0));
  const max = axisMax(Math.max(...series.flatMap((s) => s.values)));
  const X = (i) => L + ((W - L - 20) * i) / Math.max(cats.length - 1, 1),
    Y = (v) => H - B - (v / max) * (H - T - B);
  let g = yGrid(W, H, L, T, B, max, fmt);
  series.forEach((s) => {
    g += `<polyline fill="none" stroke="${s.color}" stroke-width="2.5" points="${s.values.map((v, i) => `${X(i)},${Y(v)}`).join(" ")}"/>`;
    s.values.forEach(
      (v, i) =>
        (g += `<circle cx="${X(i)}" cy="${Y(v)}" r="3.5" fill="${s.color}"><title>${esc(s.label)} ${esc(cats[i])}: ${fmt(v)}</title></circle>`),
    );
  });
  cats.forEach(
    (c, i) =>
      (g += `<text x="${X(i)}" y="${H - 8}" font-size="10.5" text-anchor="middle" fill="#4a5468">${esc(c)}</text>`),
  );
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}

export function grouped(cats, series, o = {}) {
  const W = isNarrow() ? 400 : o.w || 520,
    H = o.h || 220,
    L = 50,
    T = 18,
    B = 30,
    fmt = o.fmt || ((v) => v);
  const max = axisMax(Math.max(...series.flatMap((s) => s.values)));
  const step = (W - L - 8) / cats.length,
    bw = (step * 0.7) / series.length;
  let g = yGrid(W, H, L, T, B, max, fmt);
  cats.forEach((c, i) => {
    series.forEach((s, k) => {
      const v = s.values[i] || 0,
        h = (v / max) * (H - T - B),
        x = L + step * i + step * 0.15 + bw * k;
      g += `<rect x="${x}" y="${H - B - h}" width="${bw - 2}" height="${h}" rx="3" fill="${s.color}"/>`;
      g += `<text x="${x + bw / 2 - 1}" y="${H - B - h - 4}" font-size="10.5" text-anchor="middle" fill="#4a5468">${fmt(v)}</text>`;
    });
    g += `<text x="${L + step * i + step / 2}" y="${H - 10}" font-size="11" text-anchor="middle" fill="#4a5468">${esc(c)}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img">${g}</svg>`;
}
export const legend = (items) =>
  `<div class="legend">${items.map(([l, c]) => `<span><i style="background:${c}"></i>${esc(l)}</span>`).join("")}</div>`;
