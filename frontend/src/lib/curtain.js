import { useSyncExternalStore } from "react";

// EL2: the plain white curtain. Raised by any 409 LOCKED; kept for this tab only (sessionStorage), never a code.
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
const put = (v) => {
  on = v;
  try {
    if (v) sessionStorage.setItem(KEY, "1");
    else sessionStorage.removeItem(KEY);
  } catch {
    /* storage unavailable */
  }
  subs.forEach((f) => f());
};

export const curtain = {
  raise: () => !on && put(true),
  lower: () => on && put(false),
};

const subscribe = (f) => {
  subs.add(f);
  return () => subs.delete(f);
};
export const useCurtain = () => useSyncExternalStore(subscribe, () => on);
