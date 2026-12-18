// AP-W1 (P18): the one write client every write screen uses (REQ-1630..1635).
// - One Idempotency-Key per user action, made when the user confirms, kept in memory and in secure storage until
//   the action ends with a final answer, and reused on every retry of that action (never for another body).
// - PIN: the caller's "Confirm with PIN" sheet gives the PIN; the client gets a fresh server stamp (BKA3c: POST
//   /unlock, ≤ 120 s) and sends within its life. On 401 PIN_REQUIRED it asks once more and retries, same key.
// - Retries: network failure / timeout (≤ 3 tries, backoff, same key) and 429 after Retry-After. A 4xx business
//   refusal is final. No offline queue. 409 LOCKED / LINK_REVOKED go through the session's read reaction.
import { API } from "../config";
import { ApiFail, type Reaction } from "../api";
import type { Writer } from "../session";
import { storage } from "../utils/storage";
import { DETAIL_TEXT, ERROR_TEXT, GENERIC_ERROR } from "./errorText";

export const TRIES = 3; // network failure or timeout
export const BUSY_TRIES = 5; // 429 waits
export const TIMEOUT_MS = 15000;
export const BACKOFF_MS = [800, 1600, 3200];

export type Status =
  | { kind: "sending" }
  | { kind: "checking" } // after a drop/timeout: the same key will tell the true result
  | { kind: "busy"; seconds: number; text: string } // "Busy, trying again in N s" + the server's reason
  | { kind: "pin" }; // waiting for the PIN sheet

export type Outcome<T> =
  | { ok: true; status: number; data: T }
  | {
      ok: false;
      kind: "refused" | "not-sent" | "unknown" | "lock" | "ended" | "pin-cancelled" | "wrong-pin";
      code: string;
      status: number;
      text: string;
    };

export type Action = {
  id: string; // stable name of the action on this screen (e.g. "book-start"): its key survives an app restart
  path: string; // under /api/owner-app/v1
  body: object;
  pin?: boolean; // a PIN-confirmed write
  // false when the server does not replay a route by Idempotency-Key: after a drop the result is unknown and a resend
  // could start a second one, so the client stops and says so. (POST /books replays since 12.0.1: no route uses it now.)
  replays?: boolean;
};

type Hooks = {
  writer: Writer;
  onStatus?: (s: Status) => void;
  askPin?: (again: boolean) => Promise<string | null>; // the Confirm-with-PIN sheet; null = cancelled
  fetcher?: typeof fetch; // the test harness swaps in a dropping fetch
};

const NOT_SENT = "Not sent. Nothing was saved. Try again.";
const UNKNOWN = "No answer from the server. A book may have started: wait a minute before you prepare it again.";
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

// Q-1581: a hand-written line for every code the owner-app routes can return; anything else is one friendly
// sentence followed by the server's own message.
export function textFor(code: string, serverText?: string): string {
  const said = DETAIL_TEXT[(serverText ?? "").trim()]; // AP-LC: a shared code whose server sentence has its own words
  if (said) return said;
  const own = ERROR_TEXT[code];
  if (own) return own;
  const s = (serverText ?? "").trim();
  return s ? `${GENERIC_ERROR} ${/[.!?…]$/.test(s) ? s : `${s}.`}` : `${GENERIC_ERROR} Try again.`;
}

function newKey(): string {
  const c = globalThis.crypto as Crypto | undefined;
  if (c?.randomUUID) return c.randomUUID();
  const b = new Uint8Array(16);
  if (c?.getRandomValues) c.getRandomValues(b);
  else for (let i = 0; i < 16; i++) b[i] = Math.floor(Math.random() * 256);
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  const h = Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

// The kept key for an action: same action + same body → same key until the action ends.
const slot = (id: string) => `write_${id.replace(/[^A-Za-z0-9._-]/g, "_")}`;
const hash = (s: string) => {
  let h = 5381;
  for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0;
  return (h >>> 0).toString(36);
};
export async function keyFor(a: Action): Promise<string> {
  const body = hash(`${a.path} ${JSON.stringify(a.body)}`);
  const kept = await storage.secureGet<string | null>(slot(a.id), null);
  const [k, b] = (kept ?? "").split(" ");
  if (k && b === body) return k; // the same action, still open: the same key
  const key = newKey();
  await storage.secureSet(slot(a.id), `${key} ${body}`);
  return key;
}
export const endAction = (id: string) => storage.secureRemove(slot(id));

type Sent = { res: Response | null; body: Record<string, unknown> };

async function sendOnce(f: typeof fetch, token: string, a: Action, key: string): Promise<Sent> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), TIMEOUT_MS);
  try {
    const res = await f(`${API}${a.path}`, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        "Idempotency-Key": key,
      },
      body: JSON.stringify(a.body),
      signal: ctl.signal,
    });
    const body = (await res.json().catch(() => ({}))) as Record<string, unknown>;
    return { res, body };
  } catch {
    return { res: null, body: {} }; // dropped or timed out: the result is unknown
  } finally {
    clearTimeout(t);
  }
}

function retryAfter(res: Response, body: Record<string, unknown>): number {
  const s = Number(res.headers.get("Retry-After") ?? body.retry_after ?? 2);
  return Math.min(Math.max(Number.isFinite(s) ? s : 2, 1), 60);
}

function fromReaction(r: Reaction, code: string, status: number): Outcome<never> {
  if (r.kind === "lock") return { ok: false, kind: "lock", code, status, text: textFor("LOCKED") };
  return { ok: false, kind: "ended", code, status, text: textFor("LINK_REVOKED") };
}

export async function runWrite<T>(a: Action, h: Hooks): Promise<Outcome<T>> {
  const f = h.fetcher ?? fetch;
  const key = await keyFor(a);
  let drops = 0;
  let busy = 0;
  let asked = false;
  const stampOrStop = async (): Promise<Outcome<T> | null> => {
    h.onStatus?.({ kind: "pin" });
    const pin = await h.askPin?.(asked && !!a.pin); // "ran out" only for a stamp we already gave
    if (!pin) return { ok: false, kind: "pin-cancelled", code: "PIN_REQUIRED", status: 401, text: textFor("PIN_REQUIRED") };
    const s = await h.writer.stamp(pin);
    if (s === "ok") return null;
    if (s === "wrong") return { ok: false, kind: "wrong-pin", code: "BAD_PIN", status: 200, text: "Wrong PIN" };
    if (s.kind === "lock" || s.kind === "wipe-all") return fromReaction(s, s.kind === "lock" ? "LOCKED" : "LINK_REVOKED", 0);
    return { ok: false, kind: "not-sent", code: "OFFLINE", status: 0, text: NOT_SENT };
  };
  if (a.pin) {
    asked = false;
    const stop = await stampOrStop();
    if (stop) return stop;
  }
  for (;;) {
    const token = h.writer.token();
    if (!token) return { ok: false, kind: "ended", code: "LINK_REVOKED", status: 401, text: textFor("LINK_REVOKED") };
    h.onStatus?.(drops ? { kind: "checking" } : { kind: "sending" });
    const { res, body } = await sendOnce(f, token, a, key);
    if (!res && a.replays === false)
      return { ok: false, kind: "unknown", code: "OFFLINE", status: 0, text: UNKNOWN };
    if (!res || res.status >= 500) {
      if (++drops >= TRIES) return { ok: false, kind: "not-sent", code: "OFFLINE", status: res?.status ?? 0, text: NOT_SENT };
      h.onStatus?.({ kind: "checking" });
      await sleep(BACKOFF_MS[drops - 1] ?? 3200);
      continue;
    }
    const code = String(body.code ?? "");
    const detail = typeof body.detail === "string" ? body.detail : "";
    if (res.ok) {
      await endAction(a.id);
      return { ok: true, status: res.status, data: body as T };
    }
    if (res.status === 429 && busy < BUSY_TRIES) {
      busy++;
      const s = retryAfter(res, body);
      const why = detail || textFor(code);
      for (let left = s; left > 0; left--) {
        h.onStatus?.({ kind: "busy", seconds: left, text: why });
        await sleep(1000);
      }
      continue;
    }
    if (code === "IDEMPOTENCY_IN_PROGRESS" && drops < TRIES) {
      drops++; // the first send is still running on the server: ask again with the same key
      h.onStatus?.({ kind: "checking" });
      await sleep(BACKOFF_MS[drops - 1] ?? 3200);
      continue;
    }
    if (code === "PIN_REQUIRED" && (a.pin || h.askPin) && !asked) {
      asked = true; // the stamp ran out / was spent, or the server wants one for this write: ask once, same key
      const stop = await stampOrStop();
      if (stop) return stop;
      continue;
    }
    if (code === "LOCKED" || code === "LINK_REVOKED") {
      const r = h.writer.react(new ApiFail(res.status, code, detail));
      await endAction(a.id);
      return fromReaction(r, code, res.status);
    }
    await endAction(a.id); // a final business answer ends the action
    return { ok: false, kind: "refused", code, status: res.status, text: textFor(code, detail) };
  }
}
