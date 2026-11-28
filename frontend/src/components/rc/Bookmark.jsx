import { useId, useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import "@/styles/rc.css";

// Phase RC: one shared ResizeObserver; each card redraws its silhouette in real pixels (no stretched tabs)
let ro;
const subs = new WeakMap();
function observe(el, fn) {
  ro ||= new ResizeObserver((es) => es.forEach((e) => subs.get(e.target)?.(e.contentRect)));
  subs.set(el, fn);
  ro.observe(el);
  return () => {
    ro.unobserve(el);
    subs.delete(el);
  };
}

function useSize(ref) {
  const [s, setS] = useState({ w: 240, h: 300 });
  useLayoutEffect(
    () =>
      observe(ref.current, (r) => {
        const w = Math.round(r.width),
          h = Math.round(r.height);
        setS((p) => (p.w === w && p.h === h ? p : { w, h }));
      }),
    [ref],
  );
  return s;
}

// folder-tab silhouette: raised tab top-right, matching tab bottom-left, S-curve (concave) joins
export function shape(w, h, t, tw, r = 16, j = 16) {
  const A = w - tw;
  return [
    `M0 ${t + r}Q0 ${t} ${r} ${t}L${A - j} ${t}C${A - j * 0.35} ${t} ${A - j * 0.65} 0 ${A} 0`,
    `L${w - r} 0Q${w} 0 ${w} ${r}L${w} ${h - t - r}Q${w} ${h - t} ${w - r} ${h - t}`,
    `L${tw + j} ${h - t}C${tw + j * 0.35} ${h - t} ${tw + j * 0.65} ${h} ${tw} ${h}`,
    `L${r} ${h}Q0 ${h} 0 ${h - r}Z`,
  ].join("");
}

const hash = (s) => [...String(s)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);

// procedural silk ribbon: parallel cubic lines that twist across the panel
function ribbon(x, y, w, h, seed) {
  const s = (hash(seed) % 628) / 100,
    n = 22,
    amp = h * 0.42;
  return Array.from({ length: n }, (_, i) => {
    const f = i / (n - 1),
      y0 = y + h * (0.12 + 0.62 * f + 0.12 * Math.sin(s));
    const c1 = y0 - amp * Math.sin(s + f * 2.1),
      c2 = y0 + amp * Math.cos(s * 1.3 + f * 1.6);
    const y1 = y + h * (0.3 + 0.5 * f) + h * 0.1 * Math.sin(s + f);
    return `M${x - 4} ${y0.toFixed(1)}C${(x + w * 0.34).toFixed(1)} ${c1.toFixed(1)} ${(x + w * 0.66).toFixed(1)} ${c2.toFixed(1)} ${x + w + 4} ${y1.toFixed(1)}`;
  });
}

function Art({ w, h, hero, seed }) {
  const id = useId().replace(/:/g, "");
  const t = hero ? 30 : 26;
  const wide = hero && w > 560;
  const tw = Math.min(wide ? w * 0.3 : w * 0.48, 300);
  const p = 12;
  const panel = wide
    ? [w * 0.46, t + p, w * 0.54 - p, h - 2 * t - 2 * p]
    : [p, t + p, w - 2 * p, Math.max(70, h * (hero ? 0.4 : 0.33))];
  const [px, py, pw, ph] = panel;
  return (
    <svg className="rc-svg" width={w} height={h} aria-hidden="true">
      <defs>
        <linearGradient id={`b${id}`} x1="0" y1="0" x2="0.35" y2="1">
          <stop offset="0" style={{ stopColor: "var(--g1)" }} />
          <stop offset="1" style={{ stopColor: "var(--g2)" }} />
        </linearGradient>
        <linearGradient id={`m${id}`} x1="0" y1="0" x2="1" y2="0.2">
          <stop offset="0" style={{ stopColor: "var(--ac)", stopOpacity: 0.15 }} />
          <stop offset="0.45" style={{ stopColor: "var(--ac2)", stopOpacity: 0.95 }} />
          <stop offset="1" style={{ stopColor: "var(--ac)", stopOpacity: 0.25 }} />
        </linearGradient>
        <clipPath id={`c${id}`}>
          <rect x={px} y={py} width={pw} height={ph} rx="12" />
        </clipPath>
      </defs>
      <path d={shape(w, h, t, tw)} fill={`url(#b${id})`} className="rc-edge" />
      {hero && (
        <path
          d={shape(w - 12, h - 12, t, tw - 6, 12, 12)}
          transform="translate(6 6)"
          className="rc-inner"
        />
      )}
      <rect x={px} y={py} width={pw} height={ph} rx="12" className="rc-panel" />
      <g clipPath={`url(#c${id})`} stroke={`url(#m${id})`} fill="none" strokeWidth="0.9">
        {ribbon(px, py, pw, ph, seed).map((d, i) => (
          <path key={i} d={d} />
        ))}
      </g>
    </svg>
  );
}

/** REQ-815: the royal bookmark card. Only the look: `to` is the route the old button opened. */
export function Bookmark({
  to,
  tone,
  hero = false,
  label,
  caption,
  head,
  fig,
  sub,
  foot,
  seed,
  testid,
  title,
}) {
  const ref = useRef(null);
  const { w, h } = useSize(ref);
  const body = (
    <>
      <span className="rc-glow" aria-hidden="true" />
      <Art w={w} h={h} hero={hero} seed={seed || testid} />
      <span className="rc-label">— {label}</span>
      <span className="rc-text">
        {caption && <span className="rc-cap">{caption}</span>}
        {fig ? (
          <b className="rc-h rc-fig" key="fig">
            {fig}
          </b>
        ) : (
          <b className="rc-h" key="name">
            {head}
          </b>
        )}
        {sub && <span className="rc-sub">{sub}</span>}
        {foot && <span className="rc-foot">{foot}</span>}
      </span>
      <span className="rc-dots" aria-hidden="true">
        <i />
        <i />
        <i />
      </span>
    </>
  );
  const cls = `rc-card${hero ? " rc-hero" : ""}${hero && w > 560 ? " rc-wide" : ""}`;
  return to ? (
    <Link ref={ref} to={to} className={cls} data-tone={tone} data-testid={testid} title={title}>
      {body}
    </Link>
  ) : (
    <button
      ref={ref}
      type="button"
      disabled
      className={cls}
      data-tone={tone}
      data-testid={testid}
      title={title || "Coming soon"}
    >
      {body}
    </button>
  );
}
