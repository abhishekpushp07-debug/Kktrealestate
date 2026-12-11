import { useSyncExternalStore } from "react";

// EL2: the plain white curtain. Raised by any 409 LOCKED; kept per tab (sessionStorage, a flag — never a code)
const KEY = "kkt.w";
const CSRF = "kkt.wc"; // EL2-r1: the session's CSRF value, so the white tab can still ask /auth/refresh
const read = () => {
  try {
    return sessionStorage.getItem(KEY) === "1";
  } catch {
    return false;
  }
};
let on = read();
const subs = new Set();
let chan = null;
try {
  chan = new BroadcastChannel(KEY); // every tab of this browser goes white (or back) together
  chan.onmessage = (e) => put(e.data?.on === 1, false, e.data?.c);
} catch {
  /* no BroadcastChannel */
}
function put(v, tell = true, c = null) {
  try {
    if (v && c) sessionStorage.setItem(CSRF, c);
    if (!v) sessionStorage.removeItem(CSRF);
  } catch {
    /* storage unavailable */
  }
  if (on === v) return;
  on = v;
  if (tell) chan?.postMessage({ on: v ? 1 : 0, c });
  try {
    if (v) sessionStorage.setItem(KEY, "1");
    else sessionStorage.removeItem(KEY);
  } catch {
    /* storage unavailable */
  }
  subs.forEach((f) => f());
}

export const curtain = {
  raise: (csrf) => put(true, true, csrf),
  lower: () => put(false),
  csrf: () => {
    try {
      return sessionStorage.getItem(CSRF) || "";
    } catch {
      return "";
    }
  },
};

const subscribe = (f) => {
  subs.add(f);
  return () => subs.delete(f);
};
export const useCurtain = () => useSyncExternalStore(subscribe, () => on);
