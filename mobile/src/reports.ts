// AP2: what the app knows about the 10 live reports, from contract.json / REPORTS.md. Pure functions, no maths.
import { type Kind, money, num, short } from "./format";

export type Json = { [k: string]: unknown };
export type Option = {
  id: string;
  name: string;
  code?: string;
  project_id?: string;
};
export type Answer = {
  id: string;
  code: string;
  name: string;
  as_of: string | null;
  generated_at: string;
  level: string;
  filters_applied: Json;
  matches_website: { ok: boolean; checks: { name: string; ok: boolean }[] };
  page: { size: number; next: string | null; total: number };
  cache: { age_s: number };
  data: Json;
};

// contract.json level_lists: level → the engine list(s) that level pages through (none = the head only).
export const LEVEL_LISTS: Record<string, Record<string, string[]>> = {
  "fin-1": {
    company: [],
    project: ["projects"],
    tower: ["towers"],
    flat: ["top_due"],
    customer: ["top_due"],
  },
  "fin-2": {
    company: ["days", "series"],
    project: [],
    tower: [],
    flat: ["receipts", "in_hand", "bounced"],
    customer: ["receipts", "in_hand", "bounced"],
  },
  "fin-3": {
    company: [],
    project: [],
    tower: [],
    flat: ["debtors"],
    customer: ["customers"],
  },
  "cus-1": {
    company: ["blocks"],
    project: [],
    tower: [],
    customer: ["customers"],
  },
  "inv-1": {
    company: [],
    project: ["board.projects"],
    tower: ["towers"],
    flat: ["rows"],
  },
  "prj-1": { company: [], project: [], tower: ["towers"] },
  "sal-1": {
    company: ["monthly"],
    project: [],
    tower: [],
    flat: ["register", "pending"],
    customer: ["register", "pending"],
  },
  "uni-book": {
    company: [],
    project: [],
    tower: ["sections.towers.rows"],
    flat: ["sections.customers.regular", "sections.customers.family"],
    customer: ["sections.customers.regular", "sections.customers.family"],
  },
  "cash-day": {
    company: ["receipts", "contra", "refunds", "reversals"],
    project: ["receipts"],
  },
  history: {
    company: ["items"],
    project: ["items"],
    tower: ["items"],
    customer: ["items"],
  },
};

export const LEVEL_NAMES: Record<string, string> = {
  company: "Company",
  project: "Project",
  tower: "Tower",
  flat: "Flat",
  customer: "Customer",
};

export const FILTER_NAMES: Record<string, string> = {
  projects: "Project (site)",
  towers: "Tower",
  flat_types: "Flat type / BHK",
  floor_bands: "Floor band",
  facing: "Facing",
  customer_type: "Customer type",
  sales: "Sales person",
  statuses: "Booking status",
  modes: "Payment mode",
  banks: "Bank",
  clearing: "Cleared / in hand / bounced",
  received_by: "Received by",
  plans: "Payment plan",
  methods: "Payment method",
  people: "Staff member",
  modules: "Module",
  kinds: "Kind of change",
};

export const DATE_NAMES: Record<string, string> = {
  as_of: "As of",
  from_date: "From",
  to_date: "To",
  date_from: "From",
  date_to: "To",
  receipt_from: "Receipts from",
  receipt_to: "Receipts to",
  compare_date: "Compare with",
};

// "{mode}" is the server's own word for the cash mode (catalog options.modes CASH): the app has no word of its own.
const LABELS: Record<string, string> = {
  deal: "Total deal",
  billed: "Bills raised",
  received: "Received",
  flat_received: "Flat received",
  other_received: "Other charges received",
  p5: "{mode}",
  account: "Account",
  waived: "Waived",
  due: "Balance due",
  advance: "Advance held",
  net: "Net position",
  notbilled: "Not billed yet",
  loan: "Home loan",
  refunds_owed: "Refunds owed",
  refunds_n: "Refunds (no.)",
  refunds_unsplit: "Refunds not split",
  n: "Count",
  collected: "Collected",
  prev: "Previous period",
  receipts: "Receipts",
  avg: "Average receipt",
  in_hand: "Cheques in hand",
  in_hand_n: "Cheques in hand (no.)",
  bounced: "Bounced",
  bounced_n: "Bounced (no.)",
  reversed: "Reversed",
  cash: "{mode}",
  gross: "Gross due",
  overdue: "Overdue",
  d90: "Over 90 days",
  d90_n: "Over 90 days (no.)",
  not_due: "Not due",
  other_bills: "Other bills",
  sold_pct: "Sold %",
  collected_pct: "Collected %",
  construction_pct: "Construction %",
  avg_ticket: "Average ticket",
  signed_pct: "Signed %",
  this_month: "Booked this month",
  this_month_value: "Value this month",
  avg_days_to_sign: "Avg days to sign",
  total_p5: "Total {mode}",
  p5_due: "{mode} due",
  p5_received: "{mode} received",
  p5_mode: "{mode}",
  cash_received: "{mode} received",
  cash_dues: "{mode} dues",
  opening_cash: "Opening in hand",
  closing_cash: "Closing in hand",
  cash_refunds: "Refunds in hand",
  cash_reversed: "Reversed in hand",
  cash_paid_out: "Paid out in hand",
  cash_withdrawals: "Withdrawals",
  bank_deposits: "Bank deposits",
  total_receipts: "Total receipts",
  pending: "Pending",
  at_ist: "When",
};

const COUNT = new Set([
  "units",
  "sold",
  "sold_regular",
  "sold_family",
  "hold",
  "remaining",
  "flats",
  "floor",
  "available",
  "blocked",
  "not_for_sale",
  "landowner",
  "customers",
  "bookings",
  "debtors",
  "active",
  "family",
  "advance_holders",
  "agreement_pending",
  "done",
  "signed",
  "cancelled",
  "this_month",
  "count",
  "pages",
  "seconds",
  "ms",
  "changes_total",
  "Available",
  "Hold",
  "Booked",
  "Sold",
  "Blocked",
  "Not for sale",
]);
const COUNT_IN: Record<string, string[]> = {
  "inv-1": ["total", "booked"],
  "sal-1": ["pending"],
};
const HIDE =
  /(^|_)id$|^_|^k_|^mode_code$|^at$|^stamp$|^question$|^account_only$|^ties(_ok)?$|^definitions$|^next_cursor$|^code$|^name$/;
const TITLE = [
  "customer",
  "customer_name",
  "name",
  "tower",
  "project",
  "flat",
  "booking",
  "booking_number",
  "receipt",
  "month",
  "m",
  "day",
  "type",
  "band",
  "status",
  "bank",
  "mode",
  "action",
  "field",
  "label",
  "text",
];

export const isObj = (v: unknown): v is Json =>
  !!v && typeof v === "object" && !Array.isArray(v);
export const at = (o: unknown, path: string): unknown =>
  path.split(".").reduce<unknown>((v, k) => (isObj(v) ? v[k] : undefined), o);
const rowsOf = (v: unknown): Json[] =>
  Array.isArray(v) ? v.filter(isObj) : [];

export function label(key: string, word: string): string {
  const base = key.replace(/_paise$/, "");
  const l =
    LABELS[key] ??
    LABELS[base] ??
    base.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());
  return l.replace("{mode}", word);
}

export function kindOf(
  rid: string,
  key: string,
  v: number,
  inPct = false,
): Kind {
  if (inPct || key === "pct" || key.endsWith("_pct")) return "pct";
  if (key.endsWith("_paise")) return "money";
  if (
    COUNT.has(key) ||
    COUNT_IN[rid]?.includes(key) ||
    /(^|_)n$|^n_|days|_age$|^area|_no$/.test(key)
  )
    return "count";
  return Number.isInteger(v) ? "money" : "count";
}

const TOTAL_TEXT = new Set(["next_stage"]);

export type Figure = {
  key: string;
  label: string;
  text: string;
  short: string | null;
  sub?: string;
};

function fig(
  rid: string,
  key: string,
  v: number,
  word: string,
  kind?: Kind,
  name?: string,
): Figure {
  const k = kind ?? kindOf(rid, key, v);
  const text = k === "money" ? money(v) : k === "pct" ? `${num(v)}%` : num(v);
  return {
    key,
    label: name ?? label(key, word),
    text,
    short: k === "money" ? short(v) : null,
  };
}

// The scalar figures of one object, in the server's order (a float twin of a *_paise key is the same figure).
export function figuresOf(rid: string, o: Json, word: string): Figure[] {
  const out: Figure[] = [];
  for (const [k, v] of Object.entries(o)) {
    if (HIDE.test(k) || typeof v === "boolean") continue;
    if (typeof v === "number" && !(`${k}_paise` in o))
      out.push(fig(rid, k, v, word));
    else if (typeof v === "string" && TOTAL_TEXT.has(k))
      out.push({ key: k, label: label(k, word), text: v, short: null });
    else if (k === "pct" && isObj(v)) {
      for (const [pk, pv] of Object.entries(v))
        if (typeof pv === "number")
          out.push(fig(rid, `pct.${pk}`, pv, word, "pct", `${pk} %`));
    }
  }
  return out;
}

// The headline totals: `totals`; UNI-BOOK's exec KPIs (labels and kinds from the server); CASH-DAY's own scalars.
export function headline(rid: string, d: Json, word: string): Figure[] {
  const kpis = rowsOf(at(d, "sections.exec.kpis"));
  if (kpis.length) {
    return kpis.flatMap((k) => {
      if (typeof k.value !== "number") return [];
      const kind: Kind =
        k.kind === "money" ? "money" : k.kind === "pct" ? "pct" : "count";
      const f = fig(
        rid,
        String(k.key),
        k.value,
        word,
        kind,
        String(k.label ?? k.key),
      );
      return [{ ...f, sub: typeof k.sub === "string" ? k.sub : undefined }];
    });
  }
  return figuresOf(rid, isObj(d.totals) ? d.totals : d, word);
}

export function insightsOf(d: Json): string[] {
  const list = Array.isArray(d.insights)
    ? d.insights
    : at(d, "sections.exec.insights");
  return Array.isArray(list)
    ? list.filter((s): s is string => typeof s === "string")
    : [];
}

// The head's own short lists (bands, modes, months, …), shown folded under the totals.
export function headLists(
  rid: string,
  level: string,
  d: Json,
): { path: string; rows: Json[] }[] {
  const skip = new Set([
    ...Object.values(LEVEL_LISTS[rid] ?? {}).flat(),
    "ties",
    "definitions",
    "insights",
    "sections.exec.kpis",
    "sections.definitions.items",
    "sections.definitions.not_offered",
  ]);
  const out: { path: string; rows: Json[] }[] = [];
  const add = (path: string, v: unknown) => {
    const rows = rowsOf(v);
    if (!skip.has(path) && rows.length) out.push({ path, rows });
  };
  const walk = (o: Json, path: string, depth: number) => {
    for (const [k, v] of Object.entries(o)) {
      const p = path ? `${path}.${k}` : k;
      if (Array.isArray(v)) add(p, v);
      else if (isObj(v) && depth < 2) walk(v, p, depth + 1);
    }
  };
  walk(d, "", 0);
  return level === "company"
    ? out
    : out.filter((l) => !l.path.startsWith("sections.towers"));
}

export function listTitle(path: string): string {
  return path
    .split(".")
    .filter((p) => p !== "sections")
    .map((p) => label(p, ""))
    .join(" · ");
}

// One row: a title, the other short words, its figures and its sub-rows (bookings, changes, towers…).
export function rowParts(rid: string, r: Json, word: string) {
  const tk = TITLE.find((k) => typeof r[k] === "string" && r[k]);
  const words: string[] = [];
  const subs: { key: string; rows: Json[] }[] = [];
  for (const [k, v] of Object.entries(r)) {
    if (k === tk || HIDE.test(k)) continue;
    if (typeof v === "string" && v && v.length <= 80) words.push(v);
    else if (isObj(v) && k !== "pct") {
      const w = [v.name, v.label, v.role].filter(
        (x): x is string => typeof x === "string",
      );
      if (w.length) words.push(w.join(" · "));
    } else if (rowsOf(v).length) subs.push({ key: k, rows: rowsOf(v) });
  }
  return {
    title: tk ? String(r[tk]) : "",
    words,
    figures: figuresOf(rid, r, word),
    subs,
  };
}

// The rows of one level, joined over the pages in the server's order (never re-numbered).
export function levelRows(
  rid: string,
  level: string,
  pages: Answer[],
): { path: string; rows: Json[] }[] {
  return (LEVEL_LISTS[rid]?.[level] ?? []).map((path) => ({
    path,
    rows: pages.flatMap((p) => rowsOf(at(p.data, path))),
  }));
}

// The dates the report shows, from the answer when the person picked none.
// The business day of an answer. CASH-DAY / HISTORY envelopes carry as_of null: their date_to, else the catalog's day.
export function asOfOf(a: Answer, fallback?: string): string | null {
  const v = a.as_of ?? a.data.to_date ?? a.data.date_to ?? fallback;
  return typeof v === "string" ? v : null;
}

export function dateValue(
  key: string,
  picked: Record<string, string>,
  a: Answer | undefined,
): string {
  if (picked[key]) return picked[key];
  const v = a
    ? (a.data[key] ?? (key === "as_of" ? a.as_of : undefined))
    : undefined;
  return typeof v === "string" ? v : "";
}

// The query: only the filters and dates this report lists, only values the company has.
export function query(
  r: { filters: string[]; dates: string[] },
  options: Record<string, Option[]>,
  s: {
    level: string;
    filters: Record<string, string[]>;
    dates: Record<string, string>;
    cursor?: string | null;
    size: number;
  },
): string {
  const q: string[] = [`level=${s.level}`, `size=${s.size}`];
  for (const f of r.filters) {
    const ids = new Set((options[f] ?? []).map((o) => o.id));
    for (const v of s.filters[f] ?? [])
      if (ids.has(v)) q.push(`${f}=${encodeURIComponent(v)}`);
  }
  for (const d of r.dates)
    if (/^\d{4}-\d{2}-\d{2}$/.test(s.dates[d] ?? ""))
      q.push(`${d}=${s.dates[d]}`);
  if (s.cursor) q.push(`cursor=${encodeURIComponent(s.cursor)}`);
  return q.join("&");
}

// The server's own word for the cash mode (the website's "modes" list), so no such word is the app's own.
export const modeWord = (options?: Record<string, Option[]>): string =>
  options?.modes?.find((o) => o.id === "CASH")?.name ?? "Other mode";
