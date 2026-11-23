import { useEffect, useRef } from "react";
import { cn } from "@/lib/utils";
import "@/styles/royal.css";

const WATCH = '.u-rail, [data-testid="u-tabs"], .u-hubgrid, .u-seg, .u-card, .u-tiles, .u-presets';

/** 3R: the Reports scope — pauses the effects when the page is hidden or a block is offscreen. */
export function useRoyal() {
  const ref = useRef(null);
  useEffect(() => {
    const root = ref.current;
    if (!root) return undefined;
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
    return () => {
      document.removeEventListener("visibilitychange", vis);
      io.disconnect();
      mo.disconnect();
      clearTimeout(t);
    };
  }, []);
  return ref;
}

export function GlassCard({ as: C = "div", className, ...p }) {
  return <C className={cn("r-glass", className)} {...p} />;
}

export function GlossTab({ on, className, ...p }) {
  return (
    <button type="button" data-on={!!on} className={cn("r-gloss r-run", className)} {...p} />
  );
}

export function RunBorder({ as: C = "div", className, ...p }) {
  return <C className={cn("r-run", className)} {...p} />;
}
