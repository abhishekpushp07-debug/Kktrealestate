import { useEffect, useRef, useState } from "react";

// 5S S2-R: Universal sections below the fold mount when they come near the screen (or before printing), so the
// phone paints the first section at once. Every section still renders the same figures. Switch: localStorage
// kkt_fast_reports = "off" mounts everything at once, as before.
const FAST =
  typeof window === "undefined" || window.localStorage?.getItem("kkt_fast_reports") !== "off";

export function LazyMount({ eager, id, children }) {
  const [on, setOn] = useState(eager || !FAST || typeof IntersectionObserver === "undefined");
  const ref = useRef(null);
  useEffect(() => {
    if (on) return undefined;
    const o = new IntersectionObserver((e) => e.some((x) => x.isIntersecting) && setOn(true), {
      rootMargin: "800px 0px",
    });
    if (ref.current) o.observe(ref.current);
    const all = () => setOn(true);
    window.addEventListener("beforeprint", all);
    window.addEventListener("kkt:mount-all", all);
    return () => {
      o.disconnect();
      window.removeEventListener("beforeprint", all);
      window.removeEventListener("kkt:mount-all", all);
    };
  }, [on]);
  if (on) return children;
  return (
    <div ref={ref} data-sec={id} className="u-card min-h-[320px]" data-testid={`u-lazy-${id}`} />
  );
}
