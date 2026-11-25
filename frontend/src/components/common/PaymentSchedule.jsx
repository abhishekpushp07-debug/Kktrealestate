import { useEffect, useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { fmtDate, inr } from "@/lib/format";
import { AgreementRemark } from "@/components/common/AgreementRemark";

export const STATUS_TONE = {
  "Not yet due": "bg-warm-50 text-txt-secondary",
  Raised: "bg-slate2-50 text-slate",
  "Partially paid": "bg-amber2-50 text-amber2",
  Paid: "bg-sage-50 text-sage",
  Overdue: "bg-brick-50 text-brick",
};

// Live schedule preview used by the booking wizard (plan + agreed amounts, no booking yet).
export function pctPaise(amount, pct) {
  return Math.round(amount * pct) / 100;
}

const pctOf = (x, s) => (s >= 100 ? x : Math.round((x * s) / 100));

// 3D: the same split the booking will bill (services/billing_rule.step before agreement for P5-first)
function splitter(rule, P, A) {
  let bc = 0,
    ba = 0;
  return (s, pct) => {
    if (rule !== "p5_first") return [pctPaise(P, pct), pctPaise(A, pct)];
    const T = pctOf(A + P, s);
    const at = Math.min(Math.max(Math.min(pctOf(A, s), pctOf(A, 10)), T - P), A); // 3O overflow
    const da = Math.max(0, at - ba);
    const dc = Math.max(0, Math.min(P, T - Math.max(at, ba)) - bc);
    bc += dc;
    ba += da;
    return [dc, da];
  };
}

export function SchedulePreview({ plan, cash, account, bookingDate, rule }) {
  let cum = 0;
  const split = splitter(rule, cash, account);
  const rows = plan.installments.map((i) => {
    cum += i.percent;
    const [c, a] = split(cum, i.percent);
    const exp =
      i.trigger_type === "ON_BOOKING"
        ? bookingDate
        : i.trigger_type === "DAYS_AFTER_BOOKING"
          ? new Date(new Date(bookingDate).getTime() + i.trigger_days * 864e5)
              .toISOString()
              .slice(0, 10)
          : i.trigger_type === "ON_DATE"
            ? i.trigger_date
            : null;
    return { ...i, cum, exp, c, a };
  });
  return (
    <>
      <table className="w-full text-xs" data-testid="schedule-preview">
        <thead>
          <tr className="text-left text-[10px] uppercase tracking-wide text-txt-secondary">
            <th className="py-1 pr-2">#</th>
            <th className="py-1 pr-2">Installment</th>
            <th className="py-1 pr-2 text-right">%</th>
            <th className="py-1 pr-2">When</th>
            <th className="py-1 pr-2 text-right">P5 mode</th>
            <th className="py-1 pr-2 text-right">Account</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.seq} className="border-t">
              <td className="py-1 pr-2">{r.seq}</td>
              <td className="py-1 pr-2 font-medium text-ink-950">{r.name}</td>
              <td className="py-1 pr-2 text-right tabular">{r.percent}%</td>
              <td className="py-1 pr-2 text-txt-secondary">
                {r.exp ? fmtDate(r.exp) : r.trigger_label || "on stage"}
              </td>
              <td className="py-1 pr-2 text-right tabular">{inr(r.c)}</td>
              <td className="py-1 pr-2 text-right tabular">{inr(r.a)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rule === "p5_first" && (
        <BeforeAgreementLine
          text={
            `Before agreement: Account stays at ${inr(pctOf(account, 10))} until P5 is fully billed; ` +
            "after that, Account bills continue marked 'Agreement pending'"
          }
          testId="schedule-preview-before-agreement"
        />
      )}
    </>
  );
}

// 3O REQ-654: the one line that explains P5-first before the agreement (replaces "held until agreement")
export function BeforeAgreementLine({ text, testId }) {
  if (!text) return null;
  return (
    <p className="mt-2 text-xs text-txt-secondary" data-testid={testId}>
      {text}
    </p>
  );
}

// Booking detail tab: server-computed installment schedule with statuses.
export function BookingScheduleTab({ bookingId }) {
  const [d, setD] = useState(null);
  useEffect(() => {
    api
      .get(`/bookings/${bookingId}/schedule`)
      .then((r) => setD(r.data))
      .catch((e) => toast.error(errMsg(e)));
  }, [bookingId]);
  if (!d) return <p className="text-sm text-txt-muted">Loading…</p>;
  if (!d.plan?.name)
    return (
      <div className="card p-5 text-sm text-txt-secondary" data-testid="schedule-none">
        No payment plan on this booking.
      </div>
    );
  return (
    <div className="space-y-4" data-testid="booking-schedule">
      <div className="card flex flex-wrap items-center gap-6 p-4 text-sm">
        <div>
          <p className="label-xs">Payment plan</p>
          <p className="font-bold text-ink-950" data-testid="schedule-plan-name">
            {d.plan.name}{" "}
            <span className="text-xs font-normal text-txt-secondary">· {d.plan.plan_type}</span>
          </p>
        </div>
        {d.acceptance && (
          <div>
            <p className="label-xs">Accepted</p>
            <p>
              {fmtDate(d.acceptance.accepted_on)} · {d.acceptance.mode}
            </p>
          </div>
        )}
        {d.next && (
          <div>
            <p className="label-xs">Next installment</p>
            <p>
              {d.next.name} · {d.next.trigger_label}
              {d.next.expected_date ? ` · ${fmtDate(d.next.expected_date)}` : ""}
            </p>
          </div>
        )}
      </div>
      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-xs uppercase tracking-wide text-txt-secondary">
              <th className="px-3 py-2">#</th>
              <th className="px-3 py-2">Installment</th>
              <th className="px-3 py-2 text-right">%</th>
              <th className="px-3 py-2">Trigger</th>
              <th className="px-3 py-2">Status</th>
              <th className="px-3 py-2">Raised</th>
              <th className="px-3 py-2">Due</th>
              <th className="px-3 py-2 text-right">P5 mode</th>
              <th className="px-3 py-2 text-right">Account</th>
              <th className="px-3 py-2 text-right">Paid</th>
            </tr>
          </thead>
          <tbody>
            {d.items.map((r) => (
              <tr key={r.seq} className="border-t" data-testid={`schedule-row-${r.seq}`}>
                <td className="px-3 py-2">{r.seq}</td>
                <td className="px-3 py-2 font-medium text-ink-950">
                  {r.name}
                  {r.demand_number && (
                    <span className="block font-mono text-[10px] text-txt-muted">
                      {r.demand_number}
                    </span>
                  )}
                  <AgreementRemark text={r.remark} testId={`schedule-remark-${r.seq}`} />
                </td>
                <td className="px-3 py-2 text-right tabular">{r.percent}%</td>
                <td className="px-3 py-2 text-txt-secondary">{r.trigger_label}</td>
                <td className="px-3 py-2">
                  <span
                    className={`rounded-full px-2 py-0.5 text-[11px] font-bold ${STATUS_TONE[r.status]}`}
                    data-testid={`schedule-status-${r.seq}`}
                  >
                    {r.status}
                  </span>
                </td>
                <td className="px-3 py-2">
                  {r.raised_on ? (
                    fmtDate(r.raised_on)
                  ) : r.expected_date ? (
                    <span className="text-txt-muted">exp. {fmtDate(r.expected_date)}</span>
                  ) : (
                    <span className="text-txt-muted">on stage</span>
                  )}
                </td>
                <td className="px-3 py-2">{r.due_date ? fmtDate(r.due_date) : "—"}</td>
                <td className="px-3 py-2 text-right tabular">{inr(r.cash_expected)}</td>
                <td className="px-3 py-2 text-right tabular">{inr(r.account_expected)}</td>
                <td className="px-3 py-2 text-right tabular">{inr(r.paid)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="px-3 pb-3">
          <BeforeAgreementLine text={d.before_agreement_line} testId="schedule-before-agreement" />
        </div>
      </div>
    </div>
  );
}
