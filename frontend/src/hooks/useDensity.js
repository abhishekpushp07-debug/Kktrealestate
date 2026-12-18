import { useEffect, useState } from "react";
import { readChoice } from "@/lib/storage";

const KEY = "kkt:density";
export const DENSITIES = ["comfortable", "compact"];
// localStorage: density preference — non-sensitive (CR-7); unknown or corrupted values fall back to comfortable
let cur = readChoice(KEY, DENSITIES, "comfortable");
const subs = new Set();
export const setDensity = (d) => {
  cur = d;
  try {
    localStorage.setItem(KEY, d);
  } catch {
    /* storage unavailable: kept for this session */
  }
  subs.forEach((f) => f(d));
};
export function useDensity() {
  const [d, setD] = useState(cur);
  useEffect(() => {
    subs.add(setD);
    return () => subs.delete(setD);
  }, []);
  return [d, setDensity];
}
