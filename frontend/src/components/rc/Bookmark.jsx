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
// the owner's gate close-up, by its public URL (not copied into the app), for the Universal hero only, lazily
const HERO_PHOTO =
  "https://customer-assets-0z36b82j.emergentagent.net/job_flat-ledger-11--18pq6xp9/artifacts/2b8c14906ac23f57_IMG-20260822-WA0229%286%29.jpg";

// one shared IntersectionObserver: a card asks for the photo only once it is near the screen
let io;
const seen = new WeakMap();
function onSeen(el, fn) {
  io ||= new IntersectionObserver(
    (es) =>
      es.forEach((e) => {
        if (!e.isIntersecting) return;
        seen.get(e.target)?.();
        io.unobserve(e.target);
      }),
    { rootMargin: "0px 0px 80px 0px" },
  );
  seen.set(el, fn);
  io.observe(el);
  return () => io.unobserve(el);
}

// tab height, tab width and the inset panel [x, y, w, h] for a card of w × h
function layout(w, h, hero) {
  const t = hero ? 30 : 26,
    p = 12,
    wide = hero && w > 560;
  const tw = Math.min(wide ? w * 0.3 : w * 0.48, 300);
  const panel = wide
    ? [w * 0.46, t + p, w * 0.54 - p, h - 2 * t - 2 * p]
    : [p, t + p, w - 2 * p, hero ? 170 : Math.max(70, h * 0.3)];
  return { t, tw, panel };
}

function HeroPhoto({ panel }) {
  const [px, py, pw, ph] = panel;
  const [on, setOn] = useState(false);
  return (
    <span
      className="rc-hphoto"
      style={{ left: px, top: py, width: pw, height: ph }}
      aria-hidden="true"
    >
      <img
        src={HERO_PHOTO}
        alt=""
        loading="lazy"
        decoding="async"
        fetchPriority="low"
        data-on={on}
        onLoad={() => setOn(true)}
        data-testid="rc-hero-photo"
      />
      <i />
    </span>
  );
}

function Art({ w, h, hero, seed, show, photo }) {
  const id = useId().replace(/:/g, "");
  const { t, tw, panel } = layout(w, h, hero);
  const [px, py, pw, ph] = panel;
  // RC-r2: each card's related photo, a gentle crop shifted by the card's seed ("wide" shows it whole)
  const k = photo?.wide ? 1 : 1.18,
    n = hash(seed);
  const fx = (n % 101) / 100,
    fy = ((n >> 3) % 101) / 100;
  return (
    <svg className="rc-svg" width={w} height={h} aria-hidden="true">
      <defs>
        <linearGradient id={`b${id}`} x1="0" y1="0" x2="0.35" y2="1">
          <stop offset="0" style={{ stopColor: "var(--g1)" }} />
          <stop offset="1" style={{ stopColor: "var(--g2)" }} />
        </linearGradient>
        <linearGradient id={`s${id}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0.35" style={{ stopColor: "var(--g1)", stopOpacity: 0 }} />
          <stop offset="1" style={{ stopColor: "var(--g1)", stopOpacity: 0.7 }} />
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
      <g clipPath={`url(#c${id})`} className="rc-photo">
        {show && photo && !hero && (
          <image
            href={photo.src}
            x={px - (k - 1) * pw * fx}
            y={py - (k - 1) * ph * fy}
            width={pw * k}
            height={ph * k}
            preserveAspectRatio="xMidYMid slice"
          />
        )}
        <rect x={px} y={py} width={pw} height={ph} className="rc-tint" />
        <rect x={px} y={py} width={pw} height={ph} fill={`url(#s${id})`} />
      </g>
      <rect x={px} y={py} width={pw} height={ph} rx="12" className="rc-panel" />
    </svg>
  );
}

/** REQ-815: the royal bookmark card. Only the look: `to` is the route the old button opened. */
export function Bookmark({
  to,
  photo,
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
  onClick,
}) {
  const ref = useRef(null);
  const { w, h } = useSize(ref);
  const [show, setShow] = useState(false);
  useLayoutEffect(() => onSeen(ref.current, () => setShow(true)), []);
  const body = (
    <>
      <span className="rc-glow" aria-hidden="true" />
      <Art w={w} h={h} hero={hero} seed={seed || testid} show={show} photo={photo} />
      {hero && show && <HeroPhoto panel={layout(w, h, true).panel} />}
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
    <Link
      ref={ref}
      to={to}
      onClick={onClick}
      className={cls}
      data-tone={tone}
      data-testid={testid}
      title={title}
    >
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
