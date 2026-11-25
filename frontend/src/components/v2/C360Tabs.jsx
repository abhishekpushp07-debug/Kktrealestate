import { useMemo, useState } from "react";
import { ThreeTotals } from "@/components/common/ThreeTotals";
import { NativeSelect } from "@/components/common/EliteInputs";
import { Link } from "react-router-dom";
import { Eye, EyeOff, FileText, Lock, Printer, Receipt } from "lucide-react";
import { JourneyButton } from "@/components/common/JourneyPanel";
import { useFetch } from "@/hooks/useList";
import { BASE_PATH } from "@/lib/api";
import { cn } from "@/lib/utils";
import { shareLabel, actionLabel, fmtDate, fmtDateTime, inr, inrShort } from "@/lib/format";
import { AgreementRemark } from "@/components/common/AgreementRemark";
import { Card, EmptyState, Skeleton, StatusPill } from "@/components/v2";
import { SendReminderButton } from "@/components/common/SendReminderButton";
import { PriceSummary } from "@/components/common/BreakdownCard";
import {
  InlineGroup,
  PROFILE_FIELDS,
  CONTACT_FIELDS,
  KYC_FIELDS,
  BANK_FIELDS,
  NOMINEE_FIELDS,
} from "@/components/v2/InlineProfile";
import { Button } from "@/components/ui/button";
import { EliteDocLink, useEliteDocs } from "@/components/common/EliteDoc";
import { businessToday } from "@/lib/businessDay";

const KIND_LABEL = {
  transfer: "Transfers",
  booking: "Bookings",
  payment: "Payments",
  demand: "Bills raised",
  lead: "Leads",
  visit: "Visits",
  service: "Tickets",
  refund: "Refunds",
  milestone: "Stages",
  document: "Documents",
  customer: "Profile",
  notice: "Notices",
  portal: "Portal",
};
const titleOf = (e) => {
  const a = e.after || {};
  return [
    actionLabel(e.action),
    a.receipt_number || a.demand_number || a.refund_number || a.booking_number || a.number || "",
  ]
    .filter(Boolean)
    .join(" · ");
};

export function C360Timeline({ id, compact }) {
  const [kind, setKind] = useState("all");
  const [limit, setLimit] = useState(compact ? 5 : 40);
  const { data, loading } = useFetch(
    `/customers/${id}/events?limit=${limit}${kind === "all" ? "" : `&kinds=${kind}`}`,
  );
  const items = data?.items || [];
  const kinds = ["all", ...(data?.kinds || [])];
  return (
    <Card className="!p-0" testId="customer-timeline">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-warm-100 px-5 py-3">
        <h3 className="e-caps-blue">{compact ? "Latest activity" : "Timeline"}</h3>
        {!compact && (
          <div className="flex flex-wrap gap-1.5" data-testid="timeline-filter">
            {kinds.map((k) => (
              <button
                key={k}
                onClick={() => setKind(k)}
                className={cn(
                  "pill",
                  kind === k ? "bg-ink-950 text-warm-50" : "bg-warm-100 text-ink-950",
                )}
                data-testid={`timeline-chip-${k}`}
              >
                {k === "all" ? "All" : KIND_LABEL[k] || k}
              </button>
            ))}
          </div>
        )}
      </div>
      <div className="px-5 py-3">
        {loading && !data ? (
          <Skeleton className="h-32" />
        ) : items.length === 0 ? (
          <p className="py-4 text-center text-sm text-txt-muted">Nothing recorded yet.</p>
        ) : (
          <ul className="divide-y divide-warm-100">
            {items.map((e) => {
              const amt = (e.after || {}).amount_paise ?? (e.after || {}).total_paise;
              return (
                <li
                  key={e.id}
                  className="flex items-center gap-3 py-2"
                  data-testid={`timeline-event-${e.kind}`}
                >
                  <span className="h-2 w-2 shrink-0 rounded-full bg-gold" />
                  <div className="min-w-0 flex-1">
                    <Link
                      to={e.link || "#"}
                      className="block truncate text-sm font-semibold text-ink-950 hover:text-gold"
                    >
                      {titleOf(e)}
                    </Link>
                    <p className="truncate text-xs text-txt-secondary">
                      {e.actor_name} · {fmtDateTime(e.created_at)}
                    </p>
                  </div>
                  {typeof amt === "number" && (
                    <span className="text-sm tabular-nums text-ink-950">{inrShort(amt / 100)}</span>
                  )}
                </li>
              );
            })}
          </ul>
        )}
        {!compact && items.length >= limit && (
          <button
            onClick={() => setLimit(limit + 40)}
            className="mt-3 w-full rounded-xl border border-warm-200 py-2 text-xs font-semibold text-ink-950 hover:bg-warm-50"
            data-testid="timeline-load-more"
          >
            Load more
          </button>
        )}
        {compact && (
          <Link
            to={`?tab=timeline`}
            className="mt-2 block text-xs font-semibold text-ink-950 hover:text-gold"
          >
            Full timeline →
          </Link>
        )}
      </div>
    </Card>
  );
}

export function BookingRich({ b, plan, can, onPay }) {
  const s = b.summary || {},
    ps = b.plan_summary || {};
  const done = plan?.installments_raised || 0,
    tot = plan?.installments_total || 0,
    paid = plan?.installments_paid || 0;
  return (
    <Card className="!p-5" testId={`booking-card-${b.booking_number}`}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <Link
            to={`/bookings/${b.id}`}
            className="block truncate text-[15px] font-semibold text-ink-950 hover:text-gold"
          >
            {b.block_name} · {b.flat_snapshot?.flat_number} · {b.flat_snapshot?.flat_type_code}
          </Link>
          <p className="truncate text-xs text-txt-secondary">
            {b.booking_number} · {b.project_name}
            {b.allocation_category_code ? ` · ${b.allocation_category_code}` : ""}
          </p>
        </div>
        <StatusPill status={b.status} />
      </div>
      <ThreeTotals t={b.three_totals} testId={`booking-card-${b.booking_number}-totals`} />
      <div className="mt-4">
        <div className="flex items-center justify-between text-xs">
          <span className="text-txt-secondary">
            {plan?.plan_name || ps.plan_name || "No plan"} · {done}/{tot} installments raised ·{" "}
            {paid} paid
          </span>
          <span className="font-semibold text-ink-950">
            {tot ? Math.round((done / tot) * 100) : 0}%
          </span>
        </div>
        <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-warm-100">
          <span
            className="block h-full rounded-full bg-gold"
            style={{ width: `${tot ? (done / tot) * 100 : 0}%` }}
          />
        </div>
      </div>
      <table
        className="mt-4 w-full text-xs"
        data-testid={`booking-card-${b.booking_number}-two-sided`}
      >
        <thead className="text-[10px] uppercase text-txt-muted">
          <tr>
            <th className="text-left font-semibold">Ledger</th>
            <th className="text-right font-semibold">Bill raised</th>
            <th className="text-right font-semibold">Received</th>
            <th className="text-right font-semibold">Net</th>
          </tr>
        </thead>
        <tbody className="tabular-nums">
          {[
            ["P5 mode", s.cash_bill_raised_paise, s.cash_received_paise],
            ["Account", s.account_bill_raised_paise, s.account_received_paise],
            ["All", s.total_bill_raised_paise, s.total_received_paise],
          ].map(([l, u, j]) => (
            <tr
              key={l}
              className={cn(
                "border-t border-warm-100",
                l === "All" && "font-semibold text-ink-950",
              )}
            >
              <td className="py-1">{l}</td>
              <td className="py-1 text-right">{inr((u || 0) / 100)}</td>
              <td className="py-1 text-right text-sage">{inr((j || 0) / 100)}</td>
              <td
                className={cn(
                  "py-1 text-right",
                  (u || 0) - (j || 0) > 0 ? "text-brick" : "text-sage",
                )}
              >
                {inr(((u || 0) - (j || 0)) / 100)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {b.pricing && (
        <details className="mt-3 text-xs" data-testid={`booking-card-${b.booking_number}-price`}>
          <summary className="cursor-pointer text-txt-secondary">
            Price summary · total final value {inr(b.pricing.total_final_value)}
          </summary>
          <div className="mt-2">
            <PriceSummary booking={b} compact />
          </div>
        </details>
      )}
      {ps.next_installment && (
        <p className="mt-3 text-xs text-txt-secondary">
          <span className="pill bg-gold-light text-[var(--accent)]">
            Next · {ps.next_installment.name}
          </span>{" "}
          {ps.next_installment.trigger_label}
          {ps.next_installment.expected_date
            ? ` · ${fmtDate(ps.next_installment.expected_date)}`
            : ""}{" "}
          ·{" "}
          <span className="font-semibold text-ink-950">
            {inr(ps.next_installment.total_paise / 100)}
          </span>
        </p>
      )}
      {ps.overdue_count > 0 && (
        <p
          className="mt-1 text-xs font-semibold text-brick"
          data-testid={`booking-card-${b.booking_number}-overdue`}
        >
          {ps.overdue_count} overdue bill{ps.overdue_count > 1 ? "s" : ""}
        </p>
      )}
      <div
        className="mt-4 flex flex-wrap gap-1.5"
        data-testid={`booking-card-${b.booking_number}-actions`}
      >
        {can("finance.payment.create") && b.status === "Active" && (
          <Button
            onClick={onPay}
            variant="primary"
            size="compact"
            data-testid={`bc-pay-${b.booking_number}`}
          >
            <Receipt className="h-3.5 w-3.5" />
            Record payment
          </Button>
        )}
        {can("finance.ledger.export") && (
          <a
            href={`${BASE_PATH}/print/statement/${b.id}`}
            target="_blank"
            rel="noreferrer"
            className="btn btn-secondary btn-sm"
            data-testid={`bc-statement-${b.booking_number}`}
          >
            <Printer className="h-3.5 w-3.5" />
            Statement
          </a>
        )}
        {can("documents.document.generate") && (
          <Link
            to={`/documents?booking_id=${b.id}&project_id=${b.project_id}&block_id=${b.block_id}&type=demand`}
            className="btn btn-secondary btn-sm"
            data-testid={`bc-demand-letters-${b.booking_number}`}
          >
            <FileText className="h-3.5 w-3.5" />
            Bill letters
          </Link>
        )}
        {can("messaging.message.send") && b.status === "Active" && ps.overdue_count > 0 && (
          <SendReminderButton bookingId={b.id} testId={`bc-remind-${b.booking_number}`} />
        )}
        {can("sales.booking.edit") && b.status === "Active" && (
          <Link to={`/bookings/${b.id}?action=transfer`} className="btn btn-ghost btn-sm">
            Transfer
          </Link>
        )}
        {can("sales.booking.cancel") && b.status === "Active" && (
          <Link to={`/bookings/${b.id}?action=cancel`} className="btn btn-ghost btn-sm text-brick">
            Cancel
          </Link>
        )}
      </div>
    </Card>
  );
}

export function DemandsTab({ items, loading, can }) {
  const today = businessToday();
  const [q, setQ] = useState("");
  const rows = useMemo(
    () =>
      items.filter(
        (d) =>
          !q ||
          `${d.demand_number} ${d.installment_name} ${d.milestone_name} ${d.booking_number}`
            .toLowerCase()
            .includes(q.toLowerCase()),
      ),
    [items, q],
  );
  if (loading && items.length === 0) return <Skeleton className="h-64" />;
  if (items.length === 0)
    return (
      <EmptyState
        title="No bills raised yet"
        description="Bills are raised automatically from the payment plan as stages complete."
        testId="demands-empty"
      />
    );
  return (
    <Card className="!p-0" testId="demands-tab">
      <div className="flex items-center justify-between gap-3 px-5 py-3">
        <h3 className="e-caps-blue">
          Bills raised <span className="text-sm font-normal text-txt-muted">· {rows.length}</span>
        </h3>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search (press /)"
          className="input !h-8 !w-56 text-xs"
          data-testid="c360-search"
        />
      </div>
      <div className="overflow-x-auto">
        <table className="stack-table w-full text-sm">
          <thead className="bg-warm-50 text-left text-[11px] uppercase text-txt-muted">
            <tr>
              <th className="px-4 py-2">Bill</th>
              <th className="px-4 py-2">Why</th>
              <th className="px-4 py-2">Raised</th>
              <th className="px-4 py-2">Due</th>
              <th className="px-4 py-2 text-right">Amount</th>
              <th className="px-4 py-2 text-right">Paid</th>
              <th className="px-4 py-2 text-right">Balance</th>
              <th className="px-4 py-2">Status</th>
              <th className="px-4 py-2" />
            </tr>
          </thead>
          <tbody className="tabular-nums">
            {rows.map((d) => {
              const bal = Math.max((d.total_demand_paise || 0) - (d.paid_paise || 0), 0);
              const od = d.status !== "Paid" && !d.voided && d.due_date < today;
              const age = od ? Math.round((new Date(today) - new Date(d.due_date)) / 864e5) : 0;
              return (
                <tr
                  key={d.id}
                  className={cn("border-t border-warm-100", d.voided && "line-through opacity-50")}
                  data-testid={`demand-row-${d.demand_number}`}
                >
                  <td className="px-4 py-2 font-semibold text-ink-950">
                    {d.demand_number}
                    <p className="text-[11px] font-normal text-txt-secondary">{d.booking_number}</p>
                  </td>
                  <td className="px-4 py-2 text-xs text-txt-secondary">
                    {[
                      d.plan_name,
                      d.milestone_name || d.installment_name,
                      d.percent != null ? `${d.percent}%` : null,
                      d.trigger,
                    ]
                      .filter(Boolean)
                      .join(" · ")}
                    <AgreementRemark
                      text={d.agreement_remark}
                      testId={`c360-demand-remark-${d.demand_number}`}
                    />
                  </td>
                  <td className="px-4 py-2">{fmtDate(d.demand_date)}</td>
                  <td className="px-4 py-2">
                    {fmtDate(d.due_date)}
                    {od && (
                      <span className="ml-1 text-[10px] font-semibold text-brick">{age} d</span>
                    )}
                  </td>
                  <td className="px-4 py-2 text-right">{inr(d.total_demand_paise / 100)}</td>
                  <td className="px-4 py-2 text-right text-sage">
                    {inr((d.paid_paise || 0) / 100)}
                  </td>
                  <td className={cn("px-4 py-2 text-right", bal > 0 ? "text-brick" : "text-sage")}>
                    {inr(bal / 100)}
                  </td>
                  <td className="px-4 py-2">
                    <StatusPill status={d.voided ? "Voided" : od ? "Overdue" : d.status} />
                    {d.paid_detail && (
                      <p
                        className="text-[11px] text-txt-secondary"
                        data-testid={`c360-demand-paid-detail-${d.demand_number}`}
                      >
                        {d.paid_detail}
                      </p>
                    )}
                  </td>
                  <td className="flex items-center justify-end gap-1 px-4 py-2">
                    {can("admin.audit.view") && (
                      <JourneyButton
                        entityType="demand"
                        entityId={d.id}
                        label=""
                        className="btn btn-ghost btn-sm"
                        testId={`journey-btn-bill-${d.demand_number}`}
                      />
                    )}
                    {can("finance.demand.export") && !d.voided && (
                      <a
                        href={`${BASE_PATH}/api/bookings/${d.booking_id}/demands/${d.id}/letter.pdf`}
                        target="_blank"
                        rel="noreferrer"
                        className="btn btn-ghost btn-sm"
                        title="Print letter"
                        data-testid={`demand-print-${d.demand_number}`}
                      >
                        <Printer className="h-3.5 w-3.5" />
                      </a>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

export function ReceiptsDocsTab({ receipts, docs, can, kyc }) {
  const elite = useEliteDocs(receipts.map((r) => r.id));
  return (
    <div className="grid gap-5 lg:grid-cols-3" id="c360-profile">
      <Card className="min-w-0 overflow-hidden !p-0 lg:col-span-2" testId="receipts-list">
        <h3 className="px-5 pt-4 e-caps-blue">
          Receipts <span className="text-sm font-normal text-txt-muted">· {receipts.length}</span>
        </h3>
        {receipts.length === 0 ? (
          <p className="px-5 py-6 text-sm text-txt-muted">No receipts yet.</p>
        ) : (
          <table className="stack-table mt-2 w-full text-sm">
            <thead className="bg-warm-50 text-left text-[11px] uppercase text-txt-muted">
              <tr>
                <th className="px-4 py-2">Receipt</th>
                <th className="px-4 py-2">Date</th>
                <th className="px-4 py-2">Mode</th>
                <th className="px-4 py-2 text-right">Amount</th>
                <th className="px-4 py-2">Status</th>
                <th className="px-4 py-2" />
              </tr>
            </thead>
            <tbody className="tabular-nums">
              {receipts.map((r) => (
                <tr
                  key={r.id}
                  className="border-t border-warm-100"
                  data-testid={`receipt-row-${r.receipt_number}`}
                >
                  <td className="px-4 py-2 font-semibold text-ink-950">
                    {r.receipt_number}
                    <p className="text-[11px] font-normal text-txt-secondary">{r.booking_number}</p>
                  </td>
                  <td className="px-4 py-2">{fmtDate(r.payment_date)}</td>
                  <td className="px-4 py-2 text-xs">
                    {r.payment_mode_name} · {shareLabel(r.payment_category)}
                  </td>
                  <td className="px-4 py-2 text-right">{inr(r.amount_paise / 100)}</td>
                  <td className="px-4 py-2">
                    <StatusPill status={r.status} />
                  </td>
                  <td className="flex items-center justify-end gap-1 px-4 py-2">
                    {can("admin.audit.view") && (
                      <JourneyButton
                        entityType="payment"
                        entityId={r.id}
                        label=""
                        className="btn btn-ghost btn-sm"
                        testId={`journey-btn-receipt-${r.receipt_number}`}
                      />
                    )}
                    <EliteDocLink id={r.id} docs={elite} />
                    {can("finance.receipt.download") && (
                      <a
                        href={`${BASE_PATH}/api/payments/${r.id}/receipt.pdf`}
                        target="_blank"
                        rel="noreferrer"
                        className="btn btn-ghost btn-sm"
                        title="Print receipt"
                      >
                        <Printer className="h-3.5 w-3.5" />
                      </a>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        <h3 className="px-5 pt-5 e-caps-blue">
          Generated documents{" "}
          <span className="text-sm font-normal text-txt-muted">· {docs.length}</span>
        </h3>
        {docs.length === 0 ? (
          <p className="px-5 py-4 text-sm text-txt-muted">
            Nothing generated yet — use Generate document.
          </p>
        ) : (
          <ul className="mt-2 divide-y divide-warm-100 pb-2">
            {docs.map((d) => (
              <li
                key={d.id}
                className="flex items-center justify-between gap-3 px-5 py-2 text-sm"
                data-testid={`gendoc-${d.id}`}
              >
                <div className="min-w-0">
                  <p className="truncate font-semibold text-ink-950">
                    {d.type_name} · {d.number}
                  </p>
                  <p className="text-[11px] text-txt-secondary">
                    {d.generated_by_name} · {fmtDateTime(d.generated_at)}
                    {d.sent ? ` · sent via ${d.sent.channel}` : " · not sent"}
                  </p>
                </div>
                <a
                  href={`${BASE_PATH}/api/docgen/${d.id}/download`}
                  target="_blank"
                  rel="noreferrer"
                  className="btn btn-ghost btn-sm"
                >
                  <Printer className="h-3.5 w-3.5" />
                  Re-download
                </a>
              </li>
            ))}
          </ul>
        )}
      </Card>
      <Card testId="kyc-docs">
        <h3 className="e-caps-blue">KYC documents</h3>
        <div className="mt-3">{kyc}</div>
      </Card>
    </div>
  );
}

export function ConstructionTab({ items, photos }) {
  const photosByBlock = useMemo(() => {
    const m = {};
    for (const p of photos || []) (m[p.entity_id] ||= []).push(p);
    return m;
  }, [photos]);
  if (items.length === 0)
    return (
      <EmptyState
        title="No towers"
        description="Construction appears here once the customer has a booking."
      />
    );
  return (
    <div className="grid gap-5 lg:grid-cols-2" data-testid="construction-tab">
      {items.map((t) => (
        <Card key={t.block_id} testId={`construction-${t.block_name}`}>
          <div className="flex items-center justify-between">
            <h3 className="e-caps-blue">{t.block_name}</h3>
            <span className="font-display text-xl text-ink-950">{t.construction_percent}%</span>
          </div>
          <p className="text-xs text-txt-secondary">
            {t.stage_plan_name || "Stage plan"}
            {t.planned_completion ? ` · planned ${fmtDate(t.planned_completion)}` : ""}
          </p>
          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-warm-100">
            <span
              className="block h-full bg-gold"
              style={{ width: `${t.construction_percent}%` }}
            />
          </div>
          <ul className="mt-3 space-y-1 text-xs">
            {t.stages.map((s) => (
              <li key={s.name || s.stage_id} className="flex items-center justify-between">
                <span
                  className={cn(s.status === "Completed" ? "text-ink-950" : "text-txt-secondary")}
                >
                  {s.name}
                </span>
                <span className="text-txt-muted">
                  {s.status === "Completed"
                    ? fmtDate(s.completed_on)
                    : s.planned_on
                      ? `planned ${fmtDate(s.planned_on)}`
                      : s.status}
                </span>
              </li>
            ))}
          </ul>
          <div className="mt-3 grid grid-cols-4 gap-1.5">
            {(photosByBlock[t.block_id] || []).slice(0, 4).map((p) => (
              <img
                key={p.id}
                src={`${BASE_PATH}/api/files/variants/${p.id}-thumb.webp`}
                alt={p.caption || ""}
                className="aspect-square rounded-lg object-cover"
                loading="lazy"
              />
            ))}
          </div>
        </Card>
      ))}
    </div>
  );
}

export function ProfileTab({ c, reveal, onReveal, can, label, onKyc, portal, onSaved }) {
  const kv = (k) => (reveal ? c[k] : c[`${k}_masked`]) || "—";
  const edit = can("sales.customer.edit");
  return (
    <div className="grid gap-5 lg:grid-cols-3">
      <Card testId="kyc-card">
        <div className="flex items-center justify-between">
          <h3 className="e-caps-blue">KYC</h3>
          <StatusPill status={c.kyc_status} />
        </div>
        {reveal && edit ? (
          <div className="mt-3">
            <InlineGroup c={c} fields={KYC_FIELDS} onSaved={onSaved} canEdit testId="inline-kyc" />
          </div>
        ) : (
          <dl className="mt-3 space-y-2 text-sm">
            {[
              ["PAN", kv("pan")],
              ["Aadhaar", kv("aadhaar")],
            ].map(([k, v]) => (
              <div key={k} className="flex items-baseline justify-between gap-4 leading-6">
                <dt className="flex items-center gap-1.5 text-txt-secondary">
                  <Lock className="h-3.5 w-3.5 text-txt-muted" />
                  {k}
                </dt>
                <dd className="font-mono text-ink-950">{v}</dd>
              </div>
            ))}
          </dl>
        )}
        {!reveal && (
          <p className="mt-1 text-[11px] text-txt-muted" data-testid="kyc-edit-hint">
            Reveal to edit PAN / Aadhaar / account number (audit-logged).
          </p>
        )}
        <h4 className="mt-4 label-xs">Bank</h4>
        {reveal && edit ? (
          <InlineGroup c={c} fields={BANK_FIELDS} onSaved={onSaved} canEdit testId="inline-bank" />
        ) : (
          <p className="text-sm text-ink-950" data-testid="bank-masked">
            {c.bank?.bank_name
              ? `${c.bank.bank_name} · ${(reveal ? c.bank.account_number : c.bank.account_number_masked) || "—"}${c.bank.ifsc ? ` · ${c.bank.ifsc}` : ""}`
              : "—"}
          </p>
        )}
        <h4 className="mt-4 label-xs">Nominee</h4>
        <InlineGroup
          c={c}
          fields={NOMINEE_FIELDS}
          onSaved={onSaved}
          canEdit={edit}
          testId="inline-nominee"
        />
        <div className="mt-4 flex flex-wrap items-center gap-2">
          {can("sales.kyc.reveal") && (
            <Button onClick={onReveal} variant="soft" size="compact" data-testid="kyc-reveal-btn">
              {reveal ? (
                <>
                  <EyeOff className="h-3.5 w-3.5" />
                  Hide
                </>
              ) : (
                <>
                  <Eye className="h-3.5 w-3.5" />
                  Reveal
                </>
              )}
            </Button>
          )}
          {reveal && <span className="text-[11px] text-amber2">Reveal is audit-logged</span>}
          {can("sales.kyc.reveal") && (
            <NativeSelect
              value={c.kyc_status}
              onChange={(e) => onKyc(e.target.value)}
              className="input !h-8 !w-auto !text-xs"
              data-testid="kyc-status-select"
            >
              {["Pending", "Submitted", "Verified", "Rejected"].map((k) => (
                <option key={k}>{k}</option>
              ))}
            </NativeSelect>
          )}
        </div>
      </Card>
      <Card testId="profile-card">
        <div className="flex items-center justify-between">
          <h3 className="e-caps-blue">Profile</h3>
          {edit && (
            <Link
              to={`/customers/${c.id}/edit`}
              className="btn btn-secondary btn-sm"
              data-testid="profile-edit"
            >
              Full form
            </Link>
          )}
        </div>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {(c.preferences?.bhk_ids || []).map((b) => (
            <span key={b} className="pill bg-warm-100 text-txt-secondary">
              {label("bhk_preference", b)}
            </span>
          ))}
          {(c.preferences?.facing_ids || []).map((b) => (
            <span key={b} className="pill bg-warm-100 text-txt-secondary">
              {label("facing", b)} facing
            </span>
          ))}
          {c.preferences?.budget_band_id && (
            <span className="pill bg-gold-light text-[var(--accent)]">
              {label("budget_band", c.preferences.budget_band_id)}
            </span>
          )}
        </div>
        <div className="mt-3">
          <InlineGroup
            c={c}
            fields={PROFILE_FIELDS}
            onSaved={onSaved}
            canEdit={edit}
            testId="inline-profile"
          />
        </div>
        <h4 className="mt-4 label-xs">Contact</h4>
        <InlineGroup
          c={c}
          fields={CONTACT_FIELDS}
          onSaved={onSaved}
          canEdit={edit}
          testId="inline-contact"
        />
      </Card>
      <div id="c360-portal">{portal}</div>
    </div>
  );
}
