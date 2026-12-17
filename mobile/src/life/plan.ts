// AP-LC (P28): what each lifecycle action sends — the website's own fields and checks, per kind. Every figure shown
// comes from a server read (booking, cancellation preview, refunds, waivers); the app computes no refund, charge or
// due. One kind = one owner-app route; `pin` = the route takes a fresh /unlock stamp (README §22–24).
import { money } from "../format";
import { parsePaise, rupees } from "../book/money";

type Json = Record<string, unknown>;
export type Mode = { id: string; name: string; code: string };
export type Bank = { id: string; bank_name: string; account_name?: string; account_number_masked?: string };
export type Kind =
  | "agreement_signed" | "correct_signed" | "cancel" | "transfer" | "handover" | "pay_refund"
  | "waiver_request" | "waiver_approve" | "waiver_reject" | "waiver_cancel" | "charge";
export const KINDS: Kind[] = ["agreement_signed", "correct_signed", "cancel", "transfer", "handover", "pay_refund",
  "waiver_request", "waiver_approve", "waiver_reject", "waiver_cancel", "charge"];
export type Ctx = {
  b: Json;
  role: string;
  modes: Mode[];
  banks: Bank[];
  refunds: Json[];
  waiver: Json | null;
  line: Json | null;
  flat: { id: string; flat_number: string } | null; // transfer: the picked flat
  other: Json | null; // swap: the picked booking
};
export type F = Record<string, string>;
export type Plan = { title: string; verb: string; button: string; path: string; body: object; pin: boolean; rows: [string, string][]; why: string | null };

export const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
const n = (v: unknown) => (typeof v === "number" ? v : 0);
const s = (v: unknown) => (v == null ? "" : String(v));
const short3 = (r: string) => (r.trim().length < 3 ? "Type the reason (at least 3 characters)" : null);
export const SIGN_MODES = ["In person", "WhatsApp", "Email", "Courier"];
export const refundModes = (m: Mode[]) => m.filter((x) => x.code !== "LOAN_DISBURSEMENT"); // REQ-232
export const pendingRefunds = (r: Json[]) => r.filter((x) => x.status === "Pending" && !x.parent_refund_id);

// GiveWaiver's "Waive from" list: what the booking read says is open, per share and per demanded charge line.
export function waiverTargets(b: Json) {
  const m = (b.summary ?? {}) as Json;
  return [
    { value: "share:Account", label: "Account share", open: n(m.account_due_paise) },
    { value: "share:Cash", label: "P5 mode share", open: n(m.cash_due_paise) },
    ...((b.other_charges as Json[] | undefined) ?? []).map((l) => ({
      value: `line:${l.line_id}`, label: s(l.name), open: n(l.demanded_paise) - n(l.paid_paise),
    })),
  ].filter((o) => o.open > 0);
}

export function initial(k: Kind, c: Ctx): F {
  const acc = (c.b.plan_acceptance ?? {}) as Json;
  const refund = pendingRefunds(c.refunds)[0];
  return {
    mode: k === "pay_refund" ? "NEFT_RTGS" : "In person",
    on: k === "correct_signed" ? s(acc.accepted_on) : today(),
    reason: "", deduction: "", amount: "", reference: "", bank: "", pct: "",
    how: "transfer", price: "revise_agreement", old: "Available", hold: "", holdDays: "",
    refund: refund ? s(refund.id) : "",
    target: waiverTargets(c.b)[0]?.value ?? "",
  };
}

const VERB: Record<Kind, string> = {
  agreement_signed: "mark the agreement signed", correct_signed: "correct the signed date", cancel: "cancel this booking",
  transfer: "move this booking", handover: "complete the handover", pay_refund: "pay this refund",
  waiver_request: "request this waiver", waiver_approve: "approve this waiver", waiver_reject: "reject this waiver",
  waiver_cancel: "cancel this waiver", charge: "raise this charge",
};
export const TITLE: Record<Kind, string> = {
  agreement_signed: "Mark agreement signed", correct_signed: "Correct signed date", cancel: "Cancel booking",
  transfer: "Transfer booking", handover: "Complete handover", pay_refund: "Pay refund", waiver_request: "Request waiver",
  waiver_approve: "Approve waiver", waiver_reject: "Reject waiver", waiver_cancel: "Cancel waiver", charge: "Raise other charge",
};

function dateWhy(on: string, b: Json): string | null {
  if (!on) return "Pick the signing date";
  if (on > today()) return "The signing date cannot be in the future";
  if (on < s(b.booking_date).slice(0, 10)) return "The signing date cannot be before the booking date";
  return null;
}

type Part = Omit<Plan, "title" | "verb">;
const BUILD: Record<Kind, (c: Ctx, f: F, base: string) => Part> = {
  agreement_signed: (c, f, base) => ({
    button: "Mark signed with PIN", path: `${base}/agreement-signed`, pin: true,
    body: { mode: f.mode, signed_on: f.on }, rows: [["How", f.mode], ["Signed on", f.on]], why: dateWhy(f.on, c.b),
  }),
  correct_signed: (c, f, base) => ({
    button: "Correct with PIN", path: `${base}/agreement-signed/correct`, pin: true,
    body: { signed_on: f.on, reason: f.reason.trim() },
    rows: [["Was", s(((c.b.plan_acceptance ?? {}) as Json).accepted_on)], ["New date", f.on], ["Reason", f.reason.trim()]],
    why: !f.on ? "Pick the signing date" : f.on < s(c.b.booking_date).slice(0, 10) ? "The date can't be before the booking date"
      : f.reason.trim().length < 3 ? "Type a reason (3+ letters)" : null,
  }),
  cancel: (c, f, base) => {
    const d = parsePaise(f.deduction);
    return {
      button: "Cancel booking with PIN", path: `${base}/cancel`, pin: true,
      body: { reason: f.reason.trim(), ...(f.deduction.trim() && d != null ? { deduction: rupees(d) } : {}), version: c.b.version },
      rows: [["Reason", f.reason.trim()], ["Deduction", f.deduction.trim() && d != null ? money(d) : "Project policy"]],
      why: f.reason.trim().length < 3 ? "Type a reason (3+ letters)" : f.deduction.trim() && d == null ? "Enter the deduction in rupees" : null,
    };
  },
  transfer: (c, f, base) => {
    if (f.how === "swap") {
      const o = c.other;
      return {
        button: "Swap with PIN", path: `${base}/swap`, pin: true,
        body: { other_booking_id: s(o?.id), reason: f.reason.trim(), version: c.b.version },
        rows: [["Swap with", o ? `${o.booking_number} · ${o.customer_name}` : ""], ["Reason", f.reason.trim()]],
        why: !o ? "Pick the booking to swap with" : short3(f.reason),
      };
    }
    const pct = f.pct.trim();
    return {
      button: "Transfer with PIN", path: `${base}/transfer`, pin: true,
      body: {
        new_flat_id: s(c.flat?.id), reason: f.reason.trim(), price_handling: f.price, old_flat_status: f.old,
        old_flat_hold_expires_at: f.old === "Hold" && f.hold ? f.hold : null,
        cash_percent: f.price === "revise_agreement" && pct ? Number(pct) : null, version: c.b.version,
      },
      rows: [["New flat", c.flat?.flat_number ?? ""], ["Price", f.price === "revise_agreement" ? "Revise agreement to the new unit price" : "Keep current agreement"],
        ["Old flat becomes", f.old === "Hold" ? `Hold until ${f.hold.slice(0, 10)}` : f.old], ...(pct ? [["P5 mode %", pct] as [string, string]] : [])],
      why: !c.flat ? "Pick the new flat" : f.old === "Hold" && !f.hold ? "Set until when the old flat stays on hold"
        : pct && !(Number(pct) >= 0 && Number(pct) <= 100) ? "P5 mode % must be between 0 and 100" : short3(f.reason),
    };
  },
  handover: (c, _f, base) => ({
    button: "Complete with PIN", path: `${base}/complete`, pin: true, body: { version: c.b.version },
    rows: [["Flat", s(((c.b.flat_snapshot ?? {}) as Json).flat_number)], ["After", "The flat is marked Sold"]], why: null,
  }),
  pay_refund: (c, f) => {
    const r = c.refunds.find((x) => x.id === f.refund);
    const cash = f.mode === "CASH";
    const bank = c.banks.find((x) => x.id === f.bank);
    return {
      button: "Pay refund with PIN", path: `/sales/refunds/${f.refund}/pay`, pin: true,
      body: { paid_date: f.on, mode: f.mode, bank_account_id: cash ? null : f.bank || null, reference: f.reference.trim() || null },
      rows: [["Refund", s(r?.refund_number)], ["Payable", money(n(r?.amount_total_paise ?? r?.amount_paise))], ["Paid on", f.on],
        ["Mode", c.modes.find((m) => m.code === f.mode)?.name ?? f.mode], ...(cash ? [] : [["From", s(bank?.bank_name)] as [string, string]]),
        ["Reference", f.reference.trim() || "—"]],
      why: !r ? "No refund is waiting to be paid" : !cash && !f.bank ? "Pick the bank account the refund is paid from" : null,
    };
  },
  waiver_request: (c, f) => {
    const t = waiverTargets(c.b).find((o) => o.value === f.target);
    const p = parsePaise(f.amount) ?? 0;
    const [kind, id] = f.target.split(":");
    return {
      button: c.role === "Owner" ? "Request with PIN" : "Send request", path: "/sales/waivers", pin: c.role === "Owner",
      body: { booking_id: c.b.id, target: kind === "share" ? { kind, share: id } : { kind, line_id: id }, amount: rupees(p), reason: f.reason.trim() },
      rows: [["Waive from", t?.label ?? ""], ["Amount", money(p)], ["Reason", f.reason.trim()],
        ["Then", c.role === "Owner" ? "Approved at once (your own request)" : "Waits for approval; no money moves until then"]],
      why: !t ? "Nothing is open on this booking" : !p ? "Enter the amount" : p > t.open ? `Only ${money(t.open)} is open on the ${t.label}`
        : f.reason.trim().length < 3 ? "Pick or type the reason" : null,
    };
  },
  waiver_approve: (c) => ({
    button: "Approve with PIN", path: `/sales/waivers/${s(c.waiver?.id)}/approve`, pin: true, body: {},
    rows: waiverRows(c.waiver), why: c.waiver ? null : "This waiver was not found",
  }),
  waiver_reject: (c, f) => ({
    button: "Reject", path: `/sales/waivers/${s(c.waiver?.id)}/reject`, pin: false, body: { reason: f.reason.trim() },
    rows: [...waiverRows(c.waiver), ["Reason", f.reason.trim()]], why: c.waiver ? short3(f.reason) : "This waiver was not found",
  }),
  waiver_cancel: (c, f) => ({
    button: "Cancel waiver with PIN", path: `/sales/waivers/${s(c.waiver?.id)}/cancel`, pin: true, body: { reason: f.reason.trim() },
    rows: [...waiverRows(c.waiver), ["Credit note", s(c.waiver?.cn_number)], ["Reason", f.reason.trim()]],
    why: c.waiver ? short3(f.reason) : "This waiver was not found",
  }),
  charge: (c, _f, base) => ({
    button: "Raise with PIN", path: `${base}/other-charges/demand`, pin: true,
    body: { line_id: s(c.line?.line_id), version: c.b.version },
    rows: [["Charge", s(c.line?.name)], ["Total", money(n(c.line?.total_paise))]], why: c.line ? null : "This charge was not found",
  }),
};

function waiverRows(w: Json | null): [string, string][] {
  if (!w) return [];
  return [["Waiver", s(w.waiver_number)], ["Amount", money(n(w.amount_paise))], ["From", s(w.target_label)], ["Asked by", s(w.requested_by_name)]];
}

export function planOf(k: Kind, c: Ctx, f: F): Plan {
  const p = BUILD[k](c, f, `/sales/bookings/${s(c.b.id)}`);
  return { ...p, title: TITLE[k], verb: VERB[k], rows: [["Booking", s(c.b.booking_number)], ...p.rows] };
}
