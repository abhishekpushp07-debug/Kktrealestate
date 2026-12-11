import { useEffect } from "react";
import api from "@/lib/api";

const EVERY_MS = 5000;

// EL2: while signed in and the tab is visible, a tiny no-DB pulse every 5 s (+ once on focus). A 409 LOCKED from it
// raises the curtain through the api interceptor, so an idle open screen goes white too.
export function useLockPulse(on) {
  useEffect(() => {
    if (!on) return undefined;
    let t = null;
    const pulse = () => api.get("/auth/lock-pulse").catch(() => {});
    const sync = () => {
      clearInterval(t);
      t = document.visibilityState === "visible" ? setInterval(pulse, EVERY_MS) : null;
    };
    sync();
    document.addEventListener("visibilitychange", sync);
    window.addEventListener("focus", pulse);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", sync);
      window.removeEventListener("focus", pulse);
    };
  }, [on]);
}
