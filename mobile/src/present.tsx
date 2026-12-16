// AP-PR (P20): Present mode state. While on:
// - the screens are /present and /present/cost-sheet only (PresentGuard sends any other route back);
// - the bottom bar is hidden, a banner shows, leaving needs the app PIN;
// - browsing is the one tower it was opened from: a snapshot of flat ids + numbers, never statuses or prices
//   (each flat's customer-safe status comes from GET /present);
// - photos are held in memory for this session only (data URIs, never written to disk) and dropped on exit, on
//   lock, on unlink and whenever the app leaves "inside".
import { usePathname, useRouter } from "expo-router";
import { createContext, type ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";

import { useSession } from "./session";

export type PresentTower = {
  id: string;
  name: string;
  positions: number[];
  floors: { label: string; flats: { id: string; flat_number: string; position: number | null }[] }[];
};
type Ctx = {
  on: boolean;
  tower: PresentTower | null;
  flatId: string | null;
  enter: (t: PresentTower, flatId: string) => void;
  pick: (flatId: string) => void;
  exit: () => void;
  media: (url: string) => Promise<string | null>;
  mediaCount: () => number;
};
const C = createContext<Ctx | null>(null);
const MAX_MEDIA = 24;

async function asDataUri(url: string): Promise<string | null> {
  try {
    const res = await fetch(url);
    if (!res.ok) return null;
    const blob = await res.blob();
    return await new Promise<string | null>((resolve) => {
      const r = new FileReader();
      r.onload = () => resolve(typeof r.result === "string" ? r.result : null);
      r.onerror = () => resolve(null);
      r.readAsDataURL(blob);
    });
  } catch {
    return null;
  }
}

export function PresentProvider({ children }: { children: ReactNode }) {
  const { phase } = useSession();
  const [tower, setTower] = useState<PresentTower | null>(null);
  const [flatId, setFlatId] = useState<string | null>(null);
  const cache = useRef(new Map<string, Promise<string | null>>());
  const exit = useCallback(() => {
    cache.current.clear();
    setTower(null);
    setFlatId(null);
  }, []);
  // Lock, unlink, an ended link or the cover: the session is no longer inside → Present ends and its media goes.
  const inside = phase === "inside";
  const [seen, setSeen] = useState(inside);
  if (seen !== inside) {
    setSeen(inside); // React's derived-state update while rendering (no effect cascade)
    if (!inside) {
      setTower(null);
      setFlatId(null);
    }
  }
  useEffect(() => {
    if (!inside) cache.current.clear(); // the session's media goes with it
  }, [inside]);
  useEffect(() => {
    if (!__DEV__) return;
    const g = globalThis as { __presentMedia?: () => number };
    g.__presentMedia = () => cache.current.size; // QA only (dev bundles): how many photos are held
  }, []);
  const value = useMemo<Ctx>(
    () => ({
      on: !!tower,
      tower,
      flatId,
      enter: (t, id) => {
        cache.current.clear();
        setTower(t);
        setFlatId(id);
      },
      pick: (id) => setFlatId(id),
      exit,
      media: (url) => {
        const m = cache.current;
        if (!m.has(url)) {
          if (m.size >= MAX_MEDIA) m.delete(m.keys().next().value as string);
          m.set(url, asDataUri(url));
        }
        return m.get(url)!;
      },
      mediaCount: () => cache.current.size,
    }),
    [tower, flatId, exit],
  );
  return <C.Provider value={value}>{children}</C.Provider>;
}

export function usePresent(): Ctx {
  const c = useContext(C);
  if (!c) throw new Error("usePresent outside PresentProvider");
  return c;
}

// In Present mode no other screen opens: a deep link, a back gesture or a tab lands on /present again.
export function PresentGuard() {
  const { on } = usePresent();
  const path = usePathname();
  const router = useRouter();
  useEffect(() => {
    if (on && !path.startsWith("/present")) router.replace("/present");
  }, [on, path, router]);
  return null;
}
