import {
  createContext,
  type PropsWithChildren,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { AppState, Platform } from "react-native";

import { ApiFail, call, ERRORS, type Reaction, reactionOf } from "./api";
import { SECTIONS } from "./accents";
import { type Figure, loadFigures, type Report } from "./cards";
import { BACKGROUND_PIN_MS, LINK_BY_PHONE_LAB, LOCK_MS, POLL_MS } from "./config";
import type { Option } from "./reports";
import { purgeFiles, startFileJanitor } from "./files";
import { storage } from "./utils/storage";

// loading → unlinked ⇄ pending → linked (the cover) ⇄ inside (after the right PIN)
export type Phase = "loading" | "unlinked" | "pending" | "linked" | "inside";
export type Me = {
  name: string;
  role: string;
  company: { name: string; code: string };
  rights?: string[]; // AT2 (12.1.1): the person's website permission strings, sorted, read fresh
  user_id?: string; // AT3 (12.1.2): the person's own id (the website's own-waiver-request rule)
};
export type CatalogReport = Report & {
  meaning: string;
  filters: string[];
  dates: string[];
  levels: string[];
};
export type Catalog = {
  company: { name: string; code: string };
  person: { name: string; p5: boolean };
  reports: CatalogReport[];
  options: Record<string, Option[]>;
  as_of: string;
};
export type Result<T> =
  { ok: true; data: T } | { ok: false; reaction: Reaction };
// AP-UL (REQ-1816): company code + email + PIN (LE1, 12.2.4); the phone only behind LINK_BY_PHONE_LAB.
export type LinkForm = { code: string; email: string; phone: string; pin: string };

// What the app knows inside. Memory only: never written to disk, so a wipe is just dropping it.
export type Inside = {
  me: Me | null;
  catalog: Catalog | null;
  figures: Record<string, Figure>;
  at: Date | null;
  offline: boolean;
  loading: boolean;
};

type Session = {
  phase: Phase;
  inside: Inside;
  shield: boolean;
  deviceName: string;
  unlock: (pin: string) => Promise<void>;
  link: (f: LinkForm) => Promise<string | null>;
  restartLink: () => void;
  reload: () => Promise<void>;
  more: (ids: string[]) => void; // AP-Q1: a folder's figures that Home itself does not show, asked when it opens
  leave: () => Promise<string | null>;
  request: <T>(
    path: string,
    onWait?: (on: boolean) => void,
  ) => Promise<Result<T>>;
  memo: Map<string, unknown>; // the last answer per report request, memory only (wiped with the cache)
  writer: Writer; // AP-W1: what the one write client needs from the session (no new rules)
};

// AP-W1: the write client's hooks into the session. `react` is the same reaction reads use (409 → the
// curtain/cover, 401 LINK_REVOKED → wipe). `stamp` is the BKA3c PIN stamp: a plain POST /unlock with the PIN,
// which on success stamps this phone's link (≤ 120 s); it never changes the phase and never stores the PIN.
export type Writer = {
  token: () => string | null;
  react: (e: unknown) => Reaction;
  stamp: (pin: string) => Promise<"ok" | "wrong" | Reaction>;
};

// AP-Q1: what Home shows by itself — its 4 ring orbs (+ fin-1, the due behind "Overdue of due") and each folder
// tile's lead figure (the folder's first listed card). Every other headline waits for its folder to open (`more`).
const ORBS = ["fin-1", "fin-2", "fin-3", "prj-1", "sal-1"];
function onHome(r: Report, all: Report[]): boolean {
  if (ORBS.includes(r.id)) return true;
  const known = new Set(SECTIONS.flatMap((f) => f.reports));
  const leads = SECTIONS.map((f) => f.reports.find((id) => all.some((x) => x.id === id)));
  return leads.includes(r.id) || (!known.has(r.id) && all.find((x) => !known.has(x.id))?.id === r.id);
}

const EMPTY: Inside = {
  me: null,
  catalog: null,
  figures: {},
  at: null,
  offline: false,
  loading: false,
};
const K = { key: "device_key", poll: "poll_secret", id: "device_id" }; // SecureStore names ([A-Za-z0-9._-])
const WRONG = LINK_BY_PHONE_LAB
  ? "The company code, phone or PIN is not right, or this login has no Owner app access."
  : "The company code, email or PIN is not right, or this login has no Owner app access.";
// AP-UL: a server before 12.2.4 rejects the email body (422: "email: Extra inputs…", "phone: Field required").
// Say so plainly; never fall back to the phone body silently.
const UPDATE_NEEDED = "Update needed on the server. Linking with email needs the server update (12.2.4).";
const oldServer = (e: ApiFail) =>
  e.status === 422 && /email: Extra inputs|phone: Field required/i.test(e.detail ?? "");
const NO_NET = "No connection — try again";
export const BOSSES = ["Owner", "Super Admin"];
export const isBoss = (role?: string) => !!role && BOSSES.includes(role);

const DEVICE_NAME = (
  Platform.OS === "android"
    ? `${Platform.constants.Brand} ${Platform.constants.Model}`
    : `${Platform.OS} phone`
).slice(0, 60);

async function deviceId(): Promise<string> {
  const have = await storage.secureGet<string | null>(K.id, null);
  if (have) return have;
  const id = `hindu-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
  await storage.secureSet(K.id, id);
  return id;
}

const Ctx = createContext<Session | null>(null);

export function useSession(): Session {
  const s = useContext(Ctx);
  if (!s) throw new Error("useSession outside SessionProvider");
  return s;
}

export function SessionProvider({ children }: PropsWithChildren) {
  const [phase, setPhase] = useState<Phase>("loading");
  const [inside, setInside] = useState<Inside>(EMPTY);
  const insideRef = useRef(inside); // AP-Q1: `more` reads the current catalog / figures without re-creating itself
  useEffect(() => {
    insideRef.current = inside;
  }, [inside]);
  const [shield, setShield] = useState(false);
  const key = useRef<string | null>(null);
  const gen = useRef(0); // bumped on every wipe: answers of an older round are dropped
  const phaseNow = useRef<Phase>("loading");
  const awaySince = useRef<number | null>(null);
  const memo = useRef(new Map<string, unknown>());
  const headlinesDone = useRef(false); // REQ-1419: Home asks the reports for headlines once per session

  useEffect(() => {
    phaseNow.current = phase;
  }, [phase]);

  useEffect(() => startFileJanitor(), []); // AP-W1-r1: on start (and each return), clear files past life or 24 h

  const wipeCache = useCallback(() => {
    gen.current += 1;
    memo.current.clear();
    headlinesDone.current = false;
    setInside(EMPTY);
  }, []);

  // 409 LOCKED: wipe the cached answers, keep the device key, show the cover.
  const toCover = useCallback(() => {
    wipeCache();
    setPhase(key.current ? "linked" : "unlinked");
  }, [wipeCache]);

  // Unlink, panic, 401 LINK_REVOKED: the device key too → the empty cover.
  const wipeAll = useCallback(async () => {
    key.current = null;
    purgeFiles(true); // AP-W1-r1: downloaded books / documents go with the link
    wipeCache();
    setPhase("unlinked");
    await Promise.all([
      storage.secureRemove(K.key),
      storage.secureRemove(K.poll),
    ]);
  }, [wipeCache]);

  const react = useCallback(
    (e: unknown): Reaction => {
      const r = reactionOf(e);
      if (r.kind === "lock") {
        purgeFiles(true); // the company is locked (Emergency Lock): no file stays on the phone
        toCover();
      }
      if (r.kind === "wipe-all") void wipeAll();
      return r;
    },
    [toCover, wipeAll],
  );

  const authed = useCallback(
    <T,>(path: string, method: "GET" | "POST" = "GET") =>
      call<T>(path, {
        method,
        token: key.current,
        body: method === "POST" ? {} : undefined,
      }),
    [],
  );

  // An answer only counts for the key it was asked with (a late answer after a wipe or a new link is dropped).
  const checkLock = useCallback(async () => {
    const k = key.current;
    if (!k) return;
    try {
      const s = await authed<{ locked: boolean }>("/lock-state");
      if (s.locked && key.current === k) {
        purgeFiles(true);
        toCover();
      }
    } catch (e) {
      if (key.current === k) react(e);
    }
  }, [authed, toCover, react]);

  // On open: the stored key (or a waiting link), then GET /lock-state.
  useEffect(() => {
    void (async () => {
      key.current = await storage.secureGet<string | null>(K.key, null);
      const poll = await storage.secureGet<string | null>(K.poll, null);
      setPhase(key.current ? "linked" : poll ? "pending" : "unlinked");
      void checkLock();
    })();
  }, [checkLock]);

  // README §4: poll GET /link every 15 s while waiting; the first answer after approval carries the key, once.
  useEffect(() => {
    if (phase !== "pending") return;
    const tick = async () => {
      const poll = await storage.secureGet<string | null>(K.poll, null);
      if (!poll) return setPhase("unlinked");
      try {
        const r = await call<{ state: string; token?: string }>("/link", {
          token: poll,
        });
        if (!r.token) return void wipeAll(); // the key was handed out before and is gone: link again
        await storage.secureSet(K.key, r.token);
        await storage.secureRemove(K.poll);
        key.current = r.token;
        setPhase("linked");
      } catch (e) {
        if (reactionOf(e).kind === "wipe-all") void wipeAll();
      }
    };
    void tick();
    const t = setInterval(tick, POLL_MS);
    return () => clearInterval(t);
  }, [phase, wipeAll]);

  // README §6: GET /lock-state every 15 s while inside.
  useEffect(() => {
    if (phase !== "inside") return;
    const t = setInterval(checkLock, LOCK_MS);
    return () => clearInterval(t);
  }, [phase, checkLock]);

  // The cover over everything in background / recents; the PIN again after > 30 s away; lock-state on return.
  useEffect(() => {
    const away = () => {
      setShield(true);
      awaySince.current ??= Date.now();
    };
    const back = () => {
      setShield(false);
      const gone = awaySince.current ? Date.now() - awaySince.current : 0;
      awaySince.current = null;
      if (phaseNow.current === "inside" && gone > BACKGROUND_PIN_MS) toCover();
      void checkLock();
    };
    const subs = [
      AppState.addEventListener("change", (s) =>
        s === "active" ? back() : away(),
      ),
    ];
    if (Platform.OS === "android") {
      subs.push(
        AppState.addEventListener("blur", away),
        AppState.addEventListener("focus", back),
      );
    }
    return () => subs.forEach((s) => s.remove());
  }, [toCover, checkLock]);

  const reload = useCallback(async () => {
    const g = gen.current;
    const live = () => g === gen.current;
    const put = (f: (s: Inside) => Inside) => live() && setInside(f);
    put((s) => ({ ...s, loading: true }));
    try {
      const [me, catalog] = await Promise.all([
        authed<Me>("/me"),
        authed<Catalog>("/catalog"),
      ]);
      put((s) => ({ ...s, me, catalog, at: new Date(), offline: false }));
      if (headlinesDone.current) {
        put((s) => ({ ...s, loading: false }));
        return;
      }
      headlinesDone.current = true;
      await loadFigures(catalog.reports.filter((r) => onHome(r, catalog.reports)), catalog.as_of, {
        get: (path) => authed(path),
        put: (id, f) =>
          put((s) => ({ ...s, figures: { ...s.figures, [id]: f } })),
        live,
        react: (e) => (live() ? react(e) : reactionOf(e)),
      });
    } catch (e) {
      const r = live() ? react(e) : reactionOf(e);
      put((s) => ({
        ...s,
        offline: r.kind === "offline" || r.kind === "retry",
      }));
    }
    put((s) => ({ ...s, loading: false }));
  }, [authed, react]);

  useEffect(() => {
    if (phase === "inside") void reload();
  }, [phase, reload]);

  // AP-Q1: the figures only a folder sheet shows, once, when that folder opens (same calls, same rule as the round).
  const asked = useRef(new Set<string>());
  const more = useCallback(
    (ids: string[]) => {
      const catalog = insideRef.current.catalog;
      const todo = (catalog?.reports ?? []).filter((r) => ids.includes(r.id) && !insideRef.current.figures[r.id] && !asked.current.has(r.id));
      if (!catalog || !todo.length) return;
      todo.forEach((r) => asked.current.add(r.id));
      const g = gen.current;
      const live = () => g === gen.current;
      void loadFigures(todo, catalog.as_of, {
        get: (path) => authed(path),
        put: (id, f) => live() && setInside((s) => ({ ...s, figures: { ...s.figures, [id]: f } })),
        live,
        react: (e) => (live() ? react(e) : reactionOf(e)),
      });
    },
    [authed, react],
  );

  // README §2 / §6: POST /unlock. Right → Home; wrong or "unlocked" → nothing visible; 409 → wipe, stay on the cover.
  const unlock = useCallback(
    async (pin: string) => {
      const k = key.current;
      if (!k) return;
      try {
        const r = await call<{ ok: boolean }>("/unlock", {
          method: "POST",
          token: k,
          body: { pin },
        });
        if (r.ok && key.current === k) setPhase("inside");
      } catch (e) {
        if (key.current === k) react(e);
      }
    },
    [react],
  );

  const link = useCallback(async (f: LinkForm): Promise<string | null> => {
    try {
      const body = {
        company_code: f.code.trim().toUpperCase(),
        ...(LINK_BY_PHONE_LAB ? { phone: f.phone.trim() } : { email: f.email.trim().toLowerCase() }),
        pin: f.pin,
        device_id: await deviceId(),
        device_name: DEVICE_NAME,
      };
      const r = await call<{ poll_secret: string }>("/link", {
        method: "POST",
        body,
      });
      await storage.secureSet(K.poll, r.poll_secret);
      setPhase("pending");
      return null;
    } catch (e) {
      if (
        e instanceof ApiFail &&
        ["INVALID_CREDENTIALS", "NOT_FOUND"].includes(e.code)
      )
        return WRONG;
      if (e instanceof ApiFail && !LINK_BY_PHONE_LAB && oldServer(e)) return UPDATE_NEEDED;
      const r = reactionOf(e);
      return r.kind === "message" ? r.text : NO_NET;
    }
  }, []);

  const restartLink = useCallback(() => {
    void storage.secureRemove(K.poll);
    setPhase("unlinked");
  }, []);

  // README §5: Owner / Super Admin → POST /panic; everyone else → POST /unlink. Then wipe everything.
  const leave = useCallback(async (): Promise<string | null> => {
    try {
      await authed(isBoss(inside.me?.role) ? "/panic" : "/unlink", "POST");
      await wipeAll();
      return null;
    } catch (e) {
      const r = react(e);
      return r.kind === "message"
        ? r.text
        : r.kind === "offline" || r.kind === "retry"
          ? NO_NET
          : null;
    }
  }, [authed, inside.me?.role, react, wipeAll]);

  // One report call for a screen: the AP1 reactions (409 → cover, 401 → wipe) happen here, for the current key only.
  const request = useCallback(
    async <T,>(
      path: string,
      onWait?: (on: boolean) => void,
    ): Promise<Result<T>> => {
      const k = key.current;
      const g = gen.current;
      if (!k) return { ok: false, reaction: ERRORS.LINK_REVOKED };
      try {
        return { ok: true, data: await call<T>(path, { token: k, onWait }) };
      } catch (e) {
        if (g === gen.current && key.current === k)
          return { ok: false, reaction: react(e) };
        return { ok: false, reaction: reactionOf(e) };
      }
    },
    [react],
  );

  const writer = useMemo<Writer>(
    () => ({
      token: () => key.current,
      react,
      stamp: async (pin: string) => {
        const k = key.current;
        if (!k) return ERRORS.LINK_REVOKED;
        try {
          const r = await call<{ ok: boolean }>("/unlock", {
            method: "POST",
            token: k,
            body: { pin },
          });
          return r.ok ? "ok" : "wrong";
        } catch (e) {
          return key.current === k ? react(e) : reactionOf(e);
        }
      },
    }),
    [react],
  );

  const value = useMemo<Session>(
    () => ({
      phase,
      inside,
      shield,
      deviceName: DEVICE_NAME,
      unlock,
      link,
      restartLink,
      reload,
      more,
      leave,
      request,
      memo: memo.current,
      writer,
    }),
    [
      phase,
      inside,
      shield,
      unlock,
      link,
      restartLink,
      reload,
      more,
      leave,
      request,
      writer,
    ],
  );
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
