// 5S S0 Speed monitor: tap→ready per screen and per-call timing (total, Server-Timing, KB), batched every 30 s. No PII:
// paths carry no ids, no query strings, no bodies.
import api, { API, tokens } from "@/lib/api";

const Q = [];
const S = { off: false, pending: 0, scr: null, tap: 0, first: true, quiet: null };
const dev = /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? "phone" : "desktop";
const net = () => navigator.connection?.effectiveType || "";
const norm = (p) =>
  (p || "")
    .split("?")[0]
    .replace(API, "/api")
    .replace(/\/(?:[0-9a-f]{8}-[0-9a-f-]{27}|[0-9a-f]{24}|\d+)(?=\/|$)/gi, "/:id");
const timing = (h) => {
  const o = {};
  (h || "").split(",").forEach((x) => {
    const m = x.match(/^\s*(\w+);dur=([\d.]+)/);
    if (m) o[m[1]] = Number(m[2]);
  });
  return o;
};
const kbOf = (url, r) => {
  const e = performance.getEntriesByName(url).pop();
  const b = e?.encodedBodySize || Number(r?.headers?.["content-length"]) || 0;
  return Math.round(b / 102.4) / 10;
};
const push = (s) => {
  if (!S.off && Q.length < 1000) Q.push({ dev, net: net(), ...s });
};

function startScreen() {
  const now = performance.now();
  if (S.scr && !S.scr.done) finishScreen(true);
  S.scr = {
    s: norm(window.location.pathname),
    t0: S.first ? 0 : now - S.tap < 1500 ? S.tap : now,
    n: 0,
    kb: 0,
    cold: false,
  };
  S.first = false;
  settle();
}
function finishScreen(cut) {
  const c = S.scr;
  if (!c || c.done) return;
  c.done = true;
  if (!cut)
    push({
      k: "screen",
      s: c.s,
      ms: Math.round(performance.now() - c.t0),
      n: c.n,
      kb: c.kb,
      cold: c.cold,
    });
}
function settle() {
  clearTimeout(S.quiet);
  if (S.pending === 0) S.quiet = setTimeout(() => finishScreen(false), 150);
}

async function flush() {
  if (S.off || !Q.length || !tokens.access) return;
  const samples = Q.splice(0, 200);
  try {
    const r = await fetch(`${API}/speed/beacon`, {
      method: "POST",
      keepalive: true,
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${tokens.access}` },
      body: JSON.stringify({ samples }),
    });
    if (r.ok && (await r.json()).off) S.off = true;
  } catch {
    /* telemetry never bothers the user */
  }
}

export function installSpeed() {
  try {
    performance.setResourceTimingBufferSize?.(1000);
    performance.addEventListener?.("resourcetimingbufferfull", () =>
      performance.clearResourceTimings(),
    );
  } catch {
    /* old browser */
  }
  window.addEventListener("pointerdown", () => (S.tap = performance.now()), {
    capture: true,
    passive: true,
  });
  for (const fn of ["pushState", "replaceState"]) {
    const orig = history[fn];
    history[fn] = function patched(...a) {
      const before = window.location.pathname;
      const out = orig.apply(this, a);
      if (window.location.pathname !== before) startScreen();
      return out;
    };
  }
  window.addEventListener("popstate", startScreen);
  api.interceptors.request.use((c) => {
    if (/^\/?(emergency-lock|auth\/lock-pulse)/.test(c.url || "")) return c; // EL2: never sampled
    c._sp = performance.now();
    S.pending += 1;
    if (S.scr) S.scr.n += 1;
    clearTimeout(S.quiet);
    return c;
  });
  const done = (r, err) => {
    const c = r?.config || err?.config;
    if (!c?._sp) return;
    S.pending = Math.max(0, S.pending - 1);
    const ms = Math.round(performance.now() - c._sp);
    const t = timing(r?.headers?.["server-timing"]);
    const kb = kbOf(api.getUri(c), r);
    const cold = ms > 5000 && t.total != null && ms - t.total > 4000;
    if (S.scr && !S.scr.done) {
      S.scr.kb = Math.round((S.scr.kb + kb) * 10) / 10;
      S.scr.cold = S.scr.cold || cold;
    }
    push({ k: "call", s: S.scr?.s || "", p: norm(c.url), m: (c.method || "get").toUpperCase(),
      st: r?.status || 0, ms, sv: t.total, db: t.db, q: t.dbq, kb, cold }); // prettier-ignore
    settle();
  };
  api.interceptors.response.use(
    (r) => (done(r), r),
    (e) => (done(e.response, e), Promise.reject(e)),
  );
  const ping = window.__kktPing; // index.html: /api/health fired at page open (wakes a cold backend)
  ping?.p?.then((end) => {
    const ms = Math.round(end - ping.t0);
    push({ k: "call", s: norm(window.location.pathname), p: "/api/health (page open)", m: "GET", st: 200, ms,
      cold: ms > 5000 }); // prettier-ignore
  });
  startScreen();
  setInterval(flush, 30000);
  document.addEventListener(
    "visibilitychange",
    () => document.visibilityState === "hidden" && flush(),
  );
}
