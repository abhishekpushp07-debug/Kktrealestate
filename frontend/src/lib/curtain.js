import { useSyncExternalStore } from "react";

// EL2: the plain white curtain. Raised by any 409 LOCKED; kept per tab (sessionStorage, a flag — never a code)
const KEY = "kkt.w";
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
  chan.onmessage = (e) => put(e.data === 1, false);
} catch {
  /* no BroadcastChannel */
}
function put(v, tell = true) {
  if (on === v) return;
  on = v;
  if (tell) chan?.postMessage(v ? 1 : 0);
  try {
    if (v) sessionStorage.setItem(KEY, "1");
    else sessionStorage.removeItem(KEY);
  } catch {
    /* storage unavailable */
  }
  subs.forEach((f) => f());
}

export const curtain = {
  raise: () => put(true),
  lower: () => put(false),
};

const subscribe = (f) => {
  subs.add(f);
  return () => subs.delete(f);
};
export const useCurtain = () => useSyncExternalStore(subscribe, () => on);
