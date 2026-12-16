// AP-BL: bookings list + detail — the BKA3d read routes, their parts joined, and plain-word labels.
// Cache: the session's memo (memory only; wiped with the session cache on lock, unlink and the background rule).
import type { Reaction } from "../api";
import { dayText, money, short } from "../format";
import type { Result } from "../session";

export type Request = <T>(path: string) => Promise<Result<T>>;
type Json = Record<string, unknown>;

export type Balance = { state: string; due_paise: number; advance_paise: number; overdue_days: number };
export type Row = {
  id: string;
  booking_number: string;
  booking_date: string;
  customer_name: string;
  status: string;
  project_code?: string;
  block_code?: string;
  block_name?: string;
  flat_snapshot?: { flat_number?: string; flat_type_code?: string };
  card?: { balance?: Balance };
};
export type Page = { items: Row[]; status_counts?: Record<string, number>; next_cursor?: string | null };

// One answer in all its parts: `next_part` until null, the lists at `keys` (dotted) joined in order.
export async function getAll<T>(request: Request, path: string, keys: string[]): Promise<Result<T>> {
  const first = await request<Json>(path);
  if (!first.ok) return first;
  const out = first.data;
  let next = out.next_part as string | null | undefined;
  for (let n = 0; next && n < 200; n++) {
    const r = await request<Json>(`${path}${path.includes("?") ? "&" : "?"}part=${encodeURIComponent(next)}`);
    if (!r.ok) return r;
    for (const k of keys) {
      const [a, b] = k.split(".");
      const src = (b ? (r.data[a] as Json | undefined)?.[b] : r.data[a]) as unknown[] | undefined;
      const dst = b ? (out[a] as Json | undefined) : out;
      if (dst && Array.isArray(src)) dst[b ?? a] = [...((dst[b ?? a] as unknown[]) ?? []), ...src];
    }
    next = r.data.next_part as string | null | undefined;
  }
  return { ok: true, data: out as T };
}

export const textOf = (r: Reaction, fallback = "Not loaded. Pull down to try again."): string =>
  "text" in r ? r.text : fallback;

export const flatLine = (b: Row) =>
  [b.project_code, b.block_code || b.block_name, b.flat_snapshot?.flat_number, b.flat_snapshot?.flat_type_code]
    .filter(Boolean)
    .join(" · ");

export const amount = (paise: number) => short(paise) ?? money(paise);

// The website's CardBalance words.
export function dues(k?: Balance): string {
  if (!k) return "No dues yet";
  if (k.state === "due")
    return `Due ${amount(k.due_paise)}${k.overdue_days > 0 ? ` · overdue ${k.overdue_days} days` : ""}`;
  if (k.state === "advance") return `Advance ${amount(k.advance_paise)}`;
  return "All clear";
}

// The website's plan-timeline bill words.
export type Bill = { state: string; due_date?: string; overdue_days?: number; paid_paise?: number; open_paise?: number };
const BILL: Record<string, string> = {
  paid: "Paid", part_paid: "Part-paid", overdue: "Overdue", billed: "Billed", not_billed: "Not billed",
};
export function billText(b: Bill, withAmount = true): string {
  if (b.state === "overdue")
    return `Overdue ${b.overdue_days} day${b.overdue_days === 1 ? "" : "s"}${(b.paid_paise ?? 0) > 0 ? " · part-paid" : ""}`;
  if (b.state === "billed") return `Billed · due ${dayText(b.due_date)}`;
  if (b.state === "part_paid") return withAmount ? `Part-paid · ${amount(b.open_paise ?? 0)} open` : "Part-paid";
  return BILL[b.state] ?? b.state;
}

// /actions keys in plain words (unknown keys: their own name, made readable).
const ACTIONS: Record<string, string> = {
  record_payment: "Record payment",
  agreement_signed: "Mark agreement signed",
  correct_signed: "Correct signed date",
  revise: "Revise agreement",
  change_plan: "Change payment plan",
  transfer: "Transfer booking",
  cancel: "Cancel booking",
  handover: "Complete handover",
  pay_refund: "Pay refund",
  print: "Print",
};
export const actionName = (k: string) =>
  ACTIONS[k] ?? k.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());

export const STATUSES = ["", "Active", "Completed", "Cancelled"] as const;

// AP-BL Account view (no P5 right): a bill with no Account part is a P5-only bill and is not shown; a P5 receipt neither.
type J = Record<string, unknown>;
export const shownDemands = (b: J, p5: boolean): J[] =>
  ((b.demands as J[] | undefined) ?? []).filter((d) => p5 || Number(d.account_demand_paise ?? 0) > 0);
export const isP5Payment = (p: J) => p.payment_category === "Cash" || p.payment_mode_code === "CASH";
