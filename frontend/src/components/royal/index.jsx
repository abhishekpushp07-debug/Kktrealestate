import { useCallback, useRef, useSyncExternalStore } from "react";
import { cn } from "@/lib/utils";
import "@/styles/royal.css";

const WATCH = '.u-rail, [data-testid="u-tabs"], .u-hubgrid, .u-seg, .u-card, .u-tiles, .u-presets';

/** 3R: the Reports scope — pauses the effects when the page is hidden or a block is offscreen.
 *  A callback ref, so it attaches whenever the root appears (after a skeleton or an error state). */
export function useRoyal() {
  const stop = useRef(null);
  return useCallback((root) => {
    stop.current?.();
    stop.current = null;
    if (!root) return;
    const vis = () => root.toggleAttribute("data-r-paused", document.hidden);
    document.addEventListener("visibilitychange", vis);
    const io = new IntersectionObserver((es) =>
      es.forEach((e) => e.target.toggleAttribute("data-r-off", !e.isIntersecting)),
    );
    const seen = new WeakSet();
    const scan = () =>
      root.querySelectorAll(WATCH).forEach((el) => {
        if (!seen.has(el)) {
          seen.add(el);
          io.observe(el);
        }
      });
    let t;
    const mo = new MutationObserver(() => {
      clearTimeout(t);
      t = setTimeout(scan, 200);
    });
    scan();
    mo.observe(root, { childList: true, subtree: true });
    stop.current = () => {
      document.removeEventListener("visibilitychange", vis);
      io.disconnect();
      mo.disconnect();
      clearTimeout(t);
    };
  }, []);
}

// 3R REQ-642: the "Royal look" switch — ON by default, remembered per browser
const KEY = "kkt.royal_look";
const subs = new Set();
const read = () => {
  try {
    return localStorage.getItem(KEY) !== "off";
  } catch {
    return true;
  }
};
export function setRoyalLook(on) {
  try {
    localStorage.setItem(KEY, on ? "on" : "off");
  } catch {
    /* private mode: the switch lasts for this page only */
  }
  subs.forEach((f) => f());
}
export function useRoyalLook() {
  return useSyncExternalStore(
    (f) => {
      subs.add(f);
      return () => subs.delete(f);
    },
    read,
    () => true,
  );
}
/** "r-royal …" when the Royal look is on, else "" — every Reports root uses it. */
export function useRoyalClass(extra = "") {
  return useRoyalLook() ? cn("r-royal", extra) : "";
}

export function RoyalToggle() {
  const on = useRoyalLook();
  return (
    <button
      type="button"
      role="switch"
      aria-checked={on}
      onClick={() => setRoyalLook(!on)}
      className="inline-flex items-center gap-2 rounded-full border border-current/20 px-3 py-1 text-xs font-semibold"
      data-testid="royal-look-toggle"
    >
      <span
        className={cn("h-2 w-2 rounded-full", on ? "bg-teal-500" : "bg-slate-400")}
        aria-hidden="true"
      />
      Royal look: {on ? "On" : "Off"}
    </button>
  );
}

export function GlassCard({ as: C = "div", className, ...p }) {
  return <C className={cn("r-glass", className)} {...p} />;
}

export function GlossTab({ on, className, ...p }) {
  return <button type="button" data-on={!!on} className={cn("r-gloss r-run", className)} {...p} />;
}

export function RunBorder({ as: C = "div", className, ...p }) {
  return <C className={cn("r-run", className)} {...p} />;
}
