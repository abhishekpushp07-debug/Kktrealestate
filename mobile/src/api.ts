import { API } from "./config";

export class ApiFail extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    readonly detail: string,
  ) {
    super(code);
  }
}

// README §10 as one map: the server's answer code → what the app does.
export type Reaction =
  | { kind: "wait"; text: string }
  | { kind: "wipe-all" }
  | { kind: "denied"; text: string }
  | { kind: "not-found"; text: string }
  | { kind: "lock" }
  | { kind: "bad-filter"; text: string; range?: boolean }
  | { kind: "retry"; text: string }
  | { kind: "offline" }
  | { kind: "message"; text: string };

export const ERRORS: Record<string, Reaction> = {
  LINK_PENDING: {
    kind: "wait",
    text: "Waiting for the Owner to approve this phone",
  },
  LINK_REVOKED: { kind: "wipe-all" },
  NOT_ALLOWED: { kind: "denied", text: "This report is closed for you" }, // any 403
  REPORT_NOT_FOUND: { kind: "not-found", text: "This report is not available" },
  LOCKED: { kind: "lock" },
  BAD_FILTER: {
    kind: "bad-filter",
    text: "Some filters no longer exist — reset?",
  },
  SLOW_DOWN: {
    kind: "retry",
    text: "The server is busy — try again in a moment",
  }, // after the one retry
  OFFLINE: { kind: "offline" }, // 5xx or no network
};

// AP-Q6: a BAD_FILTER about the From/To range (server 12.2.6 BADF1: "Range must be ascending and at most 92 days")
// gets its own words; every other BAD_FILTER keeps the text above.
export const RANGE_TEXT = "Choose dates up to 92 days apart, From before To.";
export const RANGE_FILTER: Reaction = { kind: "bad-filter", text: RANGE_TEXT, range: true };

export function reactionOf(e: unknown): Reaction {
  if (!(e instanceof ApiFail) || e.status >= 500) return ERRORS.OFFLINE;
  if (e.status === 403) return ERRORS.NOT_ALLOWED;
  if (e.code === "BAD_FILTER" && /\brange\b|92 days/i.test(e.detail)) return RANGE_FILTER;
  return (
    ERRORS[e.code] ?? {
      kind: "message",
      text: e.detail || "Something went wrong — try again",
    }
  );
}

// onWait(true) while a 429 waits its Retry-After (the screen shows a quiet "Please wait…"), onWait(false) after.
type Opts = {
  method?: "GET" | "POST";
  token?: string | null;
  body?: object;
  onWait?: (on: boolean) => void;
};
type ErrorBody = { code?: string; detail?: unknown; retry_after?: number };

const RETRIES = 1; // AP2: wait Retry-After, then retry once
const sleep = (ms: number) => new Promise((done) => setTimeout(done, ms));

function waitMs(res: Response, body: ErrorBody): number {
  const s = Number(res.headers.get("Retry-After") ?? body.retry_after ?? 2);
  return Math.min(Math.max(Number.isFinite(s) ? s : 2, 1), 30) * 1000;
}

async function send(
  path: string,
  { method = "GET", token, body }: Opts,
): Promise<Response> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers["Content-Type"] = "application/json";
  try {
    return await fetch(`${API}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiFail(0, "OFFLINE", "");
  }
}

// AP-Q1 (REQ-1744): the server works on at most 4 calls at once per phone (OWNER_APP_MAX_PER_DEVICE) and answers a
// fifth at once with 429. So the app keeps at most LANE reads/report calls in flight (one slot stays free for a write
// or the PIN stamp, which do not queue here); the rest wait their turn in order. Same answers, no retries added.
const LANE = 3;
let running = 0;
const waiting: (() => void)[] = [];
async function inLane<T>(work: () => Promise<T>): Promise<T> {
  if (running >= LANE) await new Promise<void>((go) => waiting.push(go));
  running++;
  try {
    return await work();
  } finally {
    running--;
    waiting.shift()?.();
  }
}

// AP-Q1: one GET for the same URL with the same key at the same moment — later askers share the first one's answer.
const shared = new Map<string, Promise<unknown>>();

// Every owner-app call. Never logs the PIN, the poll secret or the device key.
export function call<T>(path: string, opts: Opts = {}): Promise<T> {
  if ((opts.method ?? "GET") !== "GET" || opts.body) return callOnce<T>(path, opts);
  const k = `${opts.token ?? ""} ${path}`;
  const was = shared.get(k);
  if (was) return was as Promise<T>;
  const p = callOnce<T>(path, opts).finally(() => shared.delete(k));
  shared.set(k, p);
  return p;
}

async function callOnce<T>(path: string, opts: Opts): Promise<T> {
  for (let i = 0; ; i++) {
    const res = await inLane(() => send(path, opts));
    if (res.ok) return (await res.json()) as T;
    const body = (await res.json().catch(() => ({}))) as ErrorBody;
    const fail = new ApiFail(
      res.status,
      body.code ?? "ERROR",
      typeof body.detail === "string" ? body.detail : "",
    );
    if (fail.code !== "SLOW_DOWN" || i >= RETRIES) throw fail;
    opts.onWait?.(true);
    await sleep(waitMs(res, body));
    opts.onWait?.(false);
  }
}
