import type { Reaction } from "./api";
import type { Kind } from "./format";

type Json = { [k: string]: unknown };
export type Report = {
  id: string;
  code: string;
  name: string;
  section: string;
};
export type Figure =
  { kind: "value"; value: unknown } | { kind: "hidden" } | { kind: "none" };
type Headline = {
  label: string;
  kind: Kind;
  pick: (d: Json) => unknown;
  query?: (asOf: string) => string;
};

const at = (o: unknown, ...path: string[]): unknown =>
  path.reduce<unknown>(
    (v, k) => (v && typeof v === "object" ? (v as Json)[k] : undefined),
    o,
  );

const kpi = (d: Json, key: string): unknown => {
  const list = at(d, "sections", "exec", "kpis");
  return Array.isArray(list)
    ? at(
        list.find((k) => at(k, "key") === key),
        "value",
      )
    : undefined;
};

const day = (a: string) => `date_from=${a}&date_to=${a}`;

// The headline figure of each Home card, read from the report's own head (REPORTS.md / contract samples).
export const HEADLINES: Record<string, Headline> = {
  "fin-1": {
    label: "Balance due",
    kind: "money",
    pick: (d) => at(d, "totals", "due"),
  },
  "fin-2": {
    label: "Received this month",
    kind: "money",
    pick: (d) => at(d, "totals", "collected"),
    query: (a) => `from_date=${a.slice(0, 8)}01&to_date=${a}`,
  },
  "fin-3": {
    label: "Overdue",
    kind: "money",
    pick: (d) => at(d, "totals", "overdue"),
  },
  "cus-1": {
    label: "Customers",
    kind: "count",
    pick: (d) => at(d, "totals", "customers"),
  },
  "inv-1": {
    label: "Available flats",
    kind: "count",
    pick: (d) => at(d, "totals", "available"),
  },
  "prj-1": {
    label: "Sold",
    kind: "pct",
    pick: (d) => at(d, "totals", "sold_pct"),
  },
  "sal-1": {
    label: "Bookings this month",
    kind: "count",
    pick: (d) => at(d, "totals", "this_month"),
  },
  "uni-book": {
    label: "Total deal value",
    kind: "money",
    pick: (d) => kpi(d, "total_deal_value"),
  },
  "cash-day": {
    label: "{mode} in hand today",
    kind: "money",
    pick: (d) => at(d, "closing_cash_paise"),
    query: day,
  },
  history: {
    label: "Activity today",
    kind: "count",
    pick: (d) =>
      Array.isArray(d.items)
        ? `${d.items.length}${d.next_cursor ? "+" : ""}`
        : undefined, // one page
    query: day,
  },
};

type Get = (path: string) => Promise<{ data: Json }>;
type Put = (id: string, f: Figure) => void;

function figureOf(e: unknown, react: (e: unknown) => Reaction): Figure {
  const r = react(e);
  return r.kind === "denied" || r.kind === "not-found"
    ? { kind: "hidden" }
    : { kind: "none" };
}

async function one(
  r: Report,
  asOf: string,
  get: Get,
  put: Put,
  react: (e: unknown) => Reaction,
) {
  const h = HEADLINES[r.id];
  if (!h) return put(r.id, { kind: "none" });
  const q = [h.query?.(asOf), r.id === "history" ? "" : "size=1"]
    .filter(Boolean)
    .join("&");
  try {
    const answer = await get(`/reports/${r.id}?${q}`);
    put(r.id, { kind: "value", value: h.pick(answer.data) });
  } catch (e) {
    put(r.id, figureOf(e, react));
  }
}

export type Round = {
  get: Get;
  put: Put;
  live: () => boolean;
  react: (e: unknown) => Reaction;
};

// Three at a time (the server allows 4 calls at once per phone); stops when a wipe (409 / 401) ends this round.
export async function loadFigures(
  reports: Report[],
  asOf: string,
  { get, put, live, react }: Round,
) {
  for (let i = 0; i < reports.length && live(); i += 3) {
    await Promise.all(
      reports.slice(i, i + 3).map((r) => one(r, asOf, get, put, react)),
    );
  }
}
