import { ThreeTotals } from "@/components/common/ThreeTotals";
import { plural } from "@/lib/format";
import { TypedMasterInput } from "@/components/common/TypedMasterInput";
import { NativeSelect } from "@/components/common/EliteInputs";
import { ReasonDialog } from "@/components/common/ReasonDialog";
import { useEffect, useMemo, useState, useCallback } from "react";
import { DateInput } from "@/components/common/DateInput";
import { AmountInput } from "@/components/common/AmountInput";
import { pick, branch } from "@/lib/branch";
import { Link } from "react-router-dom";
import { Ban, BellRing, ChevronDown, ChevronRight, Plus, Printer } from "lucide-react";
import { RowMenu } from "@/components/common/RowMenu";
import { toast } from "sonner";
import api, { errMsg, BASE_PATH } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/lib/utils";
import { fmtDate, inr, inrShort } from "@/lib/format";
import { AgreementRemark } from "@/components/common/AgreementRemark";
import { Card, EmptyState, Skeleton, StatusPill } from "@/components/v2";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { HistoryButton } from "@/components/common/HistoryTimeline";
import { SendReminderButton } from "@/components/common/SendReminderButton";
import { useSearchParams } from "react-router-dom";
import { QuickAddButton } from "@/components/common/QuickCreate";
import { addDays, addMonths, businessToday, monthStart } from "@/lib/businessDay";

const Sel = ({ value, onChange, children, testId, disabled }) => (
  <NativeSelect
    className="input !h-9 !w-auto text-sm"
    value={value}
    onChange={(e) => onChange(e.target.value)}
    disabled={disabled}
    data-testid={testId}
  >
    {children}
  </NativeSelect>
);
const Kpi = ({ label, value, hint, tone, testId }) => (
  <div
    className={cn(
      "rounded-2xl border border-warm-200 bg-white px-4 py-3",
      tone === "brick" && "border-brick/30 bg-brick/5",
    )}
    data-testid={testId}
  >
    <p className="text-[11px] font-semibold uppercase text-txt-muted">{label}</p>
    <p
      className={cn(
        "font-display text-[22px] tabular-nums text-ink-950",
        tone === "brick" && "text-brick",
      )}
    >
      {value ?? "—"}
    </p>
    {hint && <p className="text-[11px] text-txt-secondary">{hint}</p>}
  </div>
);
const Tot = ({ t, bold }) => (
  <>
    {[
      "cash_paise",
      "account_paise",
      "other_paise",
      "total_paise",
      "paid_paise",
      "balance_paise",
    ].map((k) => (
      <td
        key={k}
        className={cn(
          "px-3 py-2 text-right tabular-nums",
          bold && "font-semibold text-ink-950",
          k === "paid_paise" && "text-sage",
          k === "balance_paise" && t[k] > 0 && "text-brick",
        )}
      >
        {inr(t[k] / 100)}
      </td>
    ))}
  </>
);
const month0 = () => businessToday().slice(0, 7);
const PRESETS = { today: 0, "7d": 7, "30d": 30, month: "month" };

export default function Demands() {
  const { can } = useAuth();
  const [qs0] = useSearchParams(); // Home drill-downs: open on the exact filter the widget added up
  const [basis, setBasis] = useState(qs0.get("basis") || "raised");
  const [f, setF] = useState({
    date_from: qs0.get("date_from") || "",
    date_to: qs0.get("date_to") || "",
    ...(qs0.get("stale_days") ? { stale_days: qs0.get("stale_days") } : {}),
    project_id: qs0.get("project_id") || "",
    block_id: "",
    stage: "",
    plan: "",
    status: "",
    source: "",
    bucket: "",
    customer: "",
  });
  const [opts, setOpts] = useState({ projects: [], towers: [] });
  const [data, setData] = useState(null);
  const [kpis, setKpis] = useState(null);
  const [cal, setCal] = useState(null);
  const [month, setMonth] = useState(month0());
  const [open, setOpen] = useState({});
  const [qs] = useSearchParams();
  const [manual, setManual] = useState(qs.get("new") === "manual");
  const [manualInit] = useState({
    project_id: qs.get("project_id") || "",
    block_id: qs.get("block_id") || "",
    booking_id: qs.get("booking_id") || "",
  });
  const [voidRow, setVoidRow] = useState(null);
  const params = useMemo(
    () => ({ basis, ...Object.fromEntries(Object.entries(f).filter(([, v]) => v)) }),
    [basis, f],
  );
  const load = useCallback(() => {
    api
      .get("/demands/register", { params })
      .then((r) => {
        setData(r.data);
        setOpen((o) =>
          Object.keys(o).length
            ? o
            : Object.fromEntries(r.data.groups.slice(0, 1).map((g) => [g.date, true])),
        );
      })
      .catch((e) => toast.error(errMsg(e)));
    api
      .get("/demands/kpis", {
        params: { project_id: f.project_id || undefined, block_id: f.block_id || undefined },
      })
      .then((r) => setKpis(r.data));
  }, [params, f.project_id, f.block_id]);
  useEffect(() => {
    load();
  }, [load]);
  useEffect(() => {
    api
      .get("/demands/calendar", {
        params: {
          month,
          basis,
          project_id: f.project_id || undefined,
          block_id: f.block_id || undefined,
        },
      })
      .then((r) => setCal(r.data));
  }, [month, basis, f.project_id, f.block_id]);
  useEffect(() => {
    api
      .get("/docgen/options", { params: { project_id: f.project_id || undefined } })
      .then((r) => setOpts(r.data))
      .catch(() => {});
  }, [f.project_id]);
  const preset = (k) => {
    const t = businessToday();
    if (k === "month") setF({ ...f, date_from: monthStart(t), date_to: t });
    else setF({ ...f, date_from: addDays(t, -PRESETS[k]), date_to: t });
  };
  const stages = useMemo(
    () => [
      ...new Set(
        (data?.groups || [])
          .flatMap((g) =>
            g.projects.flatMap((p) => p.towers.flatMap((t) => t.rows.map((r) => r.stage))),
          )
          .filter(Boolean),
      ),
    ],
    [data],
  );
  const toggle = (k) => setOpen((o) => ({ ...o, [k]: !o[k] }));
  const remind = async (r) => {
    try {
      await api.post(`/demands/${r.id}/reminder-sent`);
      toast.success("Reminder marked sent");
      load();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <div className="space-y-5" data-testid="demands-page">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="e-title" data-testid="page-title">
            bills raised.
          </h1>
          <p className="e-sub">
            Every bill raised — by day, project and tower, straight from the ledger.
          </p>
          {data?.booking && (
            <div data-testid="demands-booking-view">
              <p className="mt-2 text-xs text-txt-secondary">
                Booking {data.booking.booking_number}
              </p>
              <ThreeTotals t={data.booking.three_totals} testId="demands-booking-totals" />
            </div>
          )}
        </div>
        <div className="flex flex-wrap gap-2">
          {can("demands.register.create") && (
            <Button
              className="bg-ink-950 hover:bg-ink-800"
              onClick={() => setManual(true)}
              data-testid="demands-manual-btn"
            >
              <Plus className="mr-1 h-4 w-4" />
              Manual bill
            </Button>
          )}
          <a
            href={`${BASE_PATH}/api/demands/register?${new URLSearchParams({ ...params, format: "csv" })}`}
            className="btn btn-secondary"
            data-testid="demands-csv"
          >
            CSV
          </a>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-5" data-testid="demands-kpis">
        <Kpi
          label="Raised today"
          value={kpis && inrShort(kpis.raised_today_paise / 100)}
          hint={kpis && `${plural(kpis.raised_today_count, "bill")}`}
          testId="kpi-raised-today"
        />
        <Kpi
          label="Raised this month"
          value={kpis && inrShort(kpis.raised_month_paise / 100)}
          hint={kpis && `${plural(kpis.raised_month_count, "bill")}`}
          testId="kpi-raised-month"
        />
        <Kpi
          label="Due this week"
          value={kpis && inrShort(kpis.due_week_paise / 100)}
          hint={kpis && `${plural(kpis.due_week_count, "bill")}`}
          testId="kpi-due-week"
        />
        <Kpi
          label="Overdue"
          value={kpis && inrShort(kpis.overdue_paise / 100)}
          hint={kpis && `${plural(kpis.overdue_count, "bill")}`}
          tone={kpis?.overdue_paise > 0 ? "brick" : undefined}
          testId="kpi-overdue"
        />
        <Kpi
          label="Collection on raised"
          value={kpis && (kpis.collection_pct != null ? `${kpis.collection_pct}%` : "—")}
          testId="kpi-collection"
        />
      </div>
      <Card testId="demands-controls">
        <div className="flex flex-wrap items-center gap-2">
          <div
            className="flex rounded-full border border-warm-200 p-0.5 text-xs"
            data-testid="demands-basis"
          >
            {[
              ["raised", "Raised on"],
              ["due", "Due on"],
            ].map(([k, l]) => (
              <button
                key={k}
                onClick={() => setBasis(k)}
                className={cn(
                  "rounded-full px-3 py-1 font-semibold",
                  basis === k ? "bg-ink-950 text-warm-50" : "text-txt-secondary",
                )}
                data-testid={`basis-${k}`}
              >
                {l}
              </button>
            ))}
          </div>
          {Object.keys(PRESETS).map((k) => (
            <button
              key={k}
              onClick={() => preset(k)}
              className="pill bg-warm-100 text-xs"
              data-testid={`preset-${k}`}
            >
              {pick(k === "today", "Today", k === "month", "This month", `Last ${k}`)}
            </button>
          ))}
          <DateInput
            className="input !h-9 !w-auto text-xs"
            value={f.date_from}
            onChange={(e) => setF({ ...f, date_from: e.target.value })}
            data-testid="f-from"
          />
          <DateInput
            className="input !h-9 !w-auto text-xs"
            value={f.date_to}
            onChange={(e) => setF({ ...f, date_to: e.target.value })}
            data-testid="f-to"
          />
          <Sel
            value={f.project_id}
            onChange={(v) => setF({ ...f, project_id: v, block_id: "" })}
            testId="f-project"
          >
            <option value="">All projects</option>
            {opts.projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </Sel>
          <Sel
            value={f.block_id}
            onChange={(v) => setF({ ...f, block_id: v })}
            disabled={!f.project_id}
            testId="f-tower"
          >
            <option value="">All towers</option>
            {opts.towers.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </Sel>
          <Sel value={f.stage} onChange={(v) => setF({ ...f, stage: v })} testId="f-stage">
            <option value="">Any stage</option>
            {stages.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </Sel>
          <Sel value={f.status} onChange={(v) => setF({ ...f, status: v })} testId="f-status">
            <option value="">Any status</option>
            {(data?.statuses || []).map((s) => (
              <option key={s}>{s}</option>
            ))}
          </Sel>
          <Sel value={f.source} onChange={(v) => setF({ ...f, source: v })} testId="f-source">
            <option value="">Any source</option>
            {Object.entries(data?.sources || {}).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </Sel>
          <Sel value={f.bucket} onChange={(v) => setF({ ...f, bucket: v })} testId="f-bucket">
            <option value="">Any bucket</option>
            <option value="cash">P5 mode</option>
            <option value="account">Account</option>
          </Sel>
          <input
            value={f.customer}
            onChange={(e) => setF({ ...f, customer: e.target.value })}
            placeholder="Customer / booking / flat"
            className="input !h-9 !w-52 text-xs"
            data-testid="f-customer"
          />
          {Object.values(f).some(Boolean) && (
            <button
              onClick={() =>
                setF({
                  date_from: "",
                  date_to: "",
                  project_id: "",
                  block_id: "",
                  stage: "",
                  plan: "",
                  status: "",
                  source: "",
                  bucket: "",
                  customer: "",
                })
              }
              className="text-xs underline"
              data-testid="f-clear"
            >
              clear
            </button>
          )}
        </div>
      </Card>
      <Card className="!p-3" testId="demands-calendar">
        <div className="flex items-center justify-between px-1 text-xs">
          <button onClick={() => setMonth(addMonths(month, -1))} data-testid="cal-prev">
            ‹
          </button>
          <span className="font-semibold text-ink-950">
            {new Date(month + "-01").toLocaleString("en-IN", { month: "long", year: "numeric" })} ·{" "}
            {basis === "due" ? "due" : "raised"}
          </span>
          <button onClick={() => setMonth(addMonths(month, 1))} data-testid="cal-next">
            ›
          </button>
        </div>
        <div className="mt-2 grid grid-cols-7 gap-1 md:grid-cols-[repeat(31,minmax(0,1fr))]">
          {Array.from(
            { length: new Date(+month.slice(0, 4), +month.slice(5, 7), 0).getDate() },
            (_, i) => {
              const d = `${month}-${String(i + 1).padStart(2, "0")}`;
              const c = cal?.days.find((x) => x.date === d);
              const h =
                c && cal.max_paise
                  ? Math.max(8, Math.round((c.total_paise / cal.max_paise) * 40))
                  : 0;
              return (
                <button
                  key={d}
                  onClick={() => setF({ ...f, date_from: d, date_to: d })}
                  className={cn(
                    "flex flex-col items-center justify-end rounded-md pb-1 text-[10px] hover:bg-warm-100",
                    f.date_from === d && f.date_to === d && "bg-gold-light",
                  )}
                  title={c ? `${inr(c.total_paise / 100)} · ${c.count}` : "—"}
                  data-testid={`cal-day-${d}`}
                >
                  <span className="w-3 rounded-sm bg-gold" style={{ height: h }} />
                  <span className="text-txt-secondary">{i + 1}</span>
                </button>
              );
            },
          )}
        </div>
      </Card>
      <Card className="!p-0" testId="demands-groups">
        {branch(
          !data,
          () => (
            <Skeleton className="h-64" />
          ),
          data?.groups.length === 0,
          () => (
            <EmptyState
              title="Nothing raised in this range"
              description="Change the date basis or widen the filters."
              testId="demands-empty"
            />
          ),
          () => (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-warm-50 text-left text-[11px] uppercase text-txt-muted">
                  <tr>
                    <th className="px-3 py-2">Day ▸ Project ▸ Tower</th>
                    <th className="px-3 py-2 text-right">P5 mode</th>
                    <th className="px-3 py-2 text-right">Account</th>
                    <th className="px-3 py-2 text-right">Other</th>
                    <th className="px-3 py-2 text-right">Total</th>
                    <th className="px-3 py-2 text-right">Paid</th>
                    <th className="px-3 py-2 text-right">Balance</th>
                    <th className="px-3 py-2 text-right">#</th>
                  </tr>
                </thead>
                <tbody>
                  {data.groups.map((g) => (
                    <GroupRows
                      key={g.date}
                      g={g}
                      open={open}
                      toggle={toggle}
                      can={can}
                      onVoid={setVoidRow}
                      onRemind={remind}
                    />
                  ))}
                  <tr
                    className="border-t-2 border-ink-950 bg-warm-50 font-semibold text-ink-950"
                    data-testid="demands-grand-total"
                  >
                    <td className="px-3 py-2">Total · {data.row_count} bill(s)</td>
                    <Tot t={data.totals} bold />
                    <td className="px-3 py-2 text-right">{data.totals.count}</td>
                  </tr>
                  {data.reconcile && (
                    <tr
                      className="bg-warm-50 text-xs text-txt-secondary"
                      data-testid="demands-reconcile"
                    >
                      <td className="px-3 py-2" colSpan={9}>
                        {data.reconcile.basis} Open bills{" "}
                        {inr(data.reconcile.bills_open_paise / 100)} + other charges due{" "}
                        {inr(data.reconcile.other_charges_due_paise / 100)}
                        {data.reconcile.adjustment_paise !== 0 &&
                          ` + bucket netting ${inr(data.reconcile.adjustment_paise / 100)}`}{" "}
                        ={" "}
                        <span
                          className="font-semibold text-ink-950"
                          data-testid="demands-reconcile-outstanding"
                        >
                          Outstanding {inr(data.reconcile.outstanding_paise / 100)}
                        </span>
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          ),
        )}
      </Card>
      <ManualSheet
        open={manual}
        onOpenChange={setManual}
        opts={opts}
        onSaved={load}
        initial={manualInit}
      />
      {voidRow?._unvoid ? (
        <ReasonDialog
          title={`Restore ${voidRow.demand_number}?`}
          body={`Voided because: ${voidRow.void_reason || "—"}. The bill comes back on ${voidRow.booking_number} and is audited.`}
          cta="Restore bill"
          testId="unvoid-dialog"
          onClose={() => setVoidRow(null)}
          onSubmit={async (reason) => {
            const r = await api.post(`/demands/${voidRow.id}/unvoid`, { reason });
            toast.success(`${r.data.demand_number} restored`);
            load();
          }}
        />
      ) : (
        <VoidDialog row={voidRow} onClose={() => setVoidRow(null)} onDone={load} />
      )}
    </div>
  );
}

function GroupRows({ g, open, toggle, can, onVoid, onRemind }) {
  const today = businessToday();
  const k = g.date,
    o = !!open[k];
  return (
    <>
      <tr
        className="cursor-pointer border-t border-warm-200 bg-warm-50/60 font-semibold text-ink-950 hover:bg-warm-100"
        onClick={() => toggle(k)}
        data-testid={`group-day-${g.date}`}
      >
        <td className="px-3 py-2">
          {o ? (
            <ChevronDown className="mr-1 inline h-3.5 w-3.5" />
          ) : (
            <ChevronRight className="mr-1 inline h-3.5 w-3.5" />
          )}
          {fmtDate(g.date)}
          {g.date === today && <span className="pill ml-2 bg-gold-light text-[10px]">today</span>}
        </td>
        <Tot t={g.totals} bold />
        <td className="px-3 py-2 text-right">{g.totals.count}</td>
      </tr>
      {o &&
        g.projects.map((p) => {
          const pk = `${k}|${p.project_id}`;
          const po = open[pk] !== false;
          return (
            <GroupP
              key={pk}
              pk={pk}
              p={p}
              po={po}
              toggle={toggle}
              open={open}
              can={can}
              onVoid={onVoid}
              onRemind={onRemind}
              today={today}
            />
          );
        })}
    </>
  );
}

function GroupP({ pk, p, po, toggle, open, can, onVoid, onRemind, today }) {
  return (
    <>
      <tr
        className="cursor-pointer border-t border-warm-100 text-ink-950"
        onClick={() => toggle(pk)}
        data-testid={`group-project-${pk}`}
      >
        <td className="px-3 py-1.5 pl-8 font-semibold">
          {po ? "▾" : "▸"} {p.project_name}
        </td>
        <Tot t={p.totals} />
        <td className="px-3 py-1.5 text-right">{p.totals.count}</td>
      </tr>
      {po &&
        p.towers.map((t) => {
          const tk = `${pk}|${t.block_id}`;
          const to = open[tk] !== false;
          return (
            <GroupT
              key={tk}
              tk={tk}
              t={t}
              to={to}
              toggle={toggle}
              can={can}
              onVoid={onVoid}
              onRemind={onRemind}
              today={today}
            />
          );
        })}
    </>
  );
}

function GroupT({ tk, t, to, toggle, can, onVoid, onRemind, today }) {
  return (
    <>
      <tr
        className="cursor-pointer border-t border-warm-100 text-txt-secondary"
        onClick={() => toggle(tk)}
        data-testid={`group-tower-${tk}`}
      >
        <td className="px-3 py-1.5 pl-14 font-semibold">
          {to ? "▾" : "▸"} {t.block_name}
        </td>
        <Tot t={t.totals} />
        <td className="px-3 py-1.5 text-right">{t.totals.count}</td>
      </tr>
      {to &&
        t.rows.map((r) => (
          <tr
            key={r.id}
            className={cn("border-t border-warm-100/70 text-xs", r.voided && "opacity-50")}
            data-testid={`demand-row-${r.demand_number}`}
          >
            <td className="px-3 py-1.5 pl-20">
              <div className="flex flex-wrap items-center gap-x-2">
                <span className={cn("font-semibold text-ink-950", r.voided && "line-through")}>
                  {r.demand_number}
                </span>
                <AgreementRemark
                  text={r.agreement_remark}
                  testId={`demand-remark-${r.demand_number}`}
                />
                <span className="text-txt-muted">
                  {fmtDate(r.demand_date)} → due {fmtDate(r.due_date)}
                </span>
                <Link
                  to={`/customers/${r.customer_id}`}
                  className="font-medium text-ink-950 hover:text-gold"
                >
                  {r.customer_name}
                </Link>
                <span>
                  {r.booking_number} · {r.flat_number}
                </span>
                <StatusPill status={r.status} />
                {r.paid_detail && (
                  <span
                    className="text-[11px] text-txt-secondary"
                    data-testid={`demand-paid-detail-${r.demand_number}`}
                  >
                    {r.paid_detail}
                  </span>
                )}
                {r.age_band && (
                  <span className="pill bg-brick/10 text-[10px] text-brick">{r.age_band} d</span>
                )}
                <span className="pill bg-warm-100 text-[10px]">{r.source_label}</span>
              </div>
              <p className="text-[11px] text-txt-secondary">
                why: {r.why || "—"}
                {r.voided && ` · Voided: ${r.void_reason}`}
              </p>
            </td>
            <Tot t={r} />
            <td className="px-3 py-1.5 text-right">
              <div className="flex justify-end gap-0.5">
                {can("messaging.message.send") && r.status === "Overdue" && (
                  <SendReminderButton
                    bookingId={r.booking_id}
                    className="btn btn-ghost btn-sm text-[10px] text-gold"
                    testId={`send-reminder-${r.demand_number}`}
                  />
                )}
                <RowMenu
                  testId={`bill-menu-${r.demand_number}`}
                  label={`Actions for ${r.demand_number}`}
                  items={[
                    {
                      label: "Print letter",
                      icon: Printer,
                      href: `${BASE_PATH}/api/bookings/${r.booking_id}/demands/${r.id}/letter.pdf`,
                      testId: `print-${r.demand_number}`,
                      show: can("demands.register.print") && !r.voided,
                    },
                    {
                      label: r.reminder_sent_at
                        ? `Reminder sent ${fmtDate(r.reminder_sent_at)}`
                        : "Mark reminder sent",
                      icon: BellRing,
                      onClick: () => onRemind(r),
                      testId: `remind-${r.demand_number}`,
                      show: can("demands.register.print") && !r.voided && r.status !== "Paid",
                    },
                    {
                      label: "Void bill",
                      icon: Ban,
                      onClick: () => onVoid(r),
                      testId: `void-${r.demand_number}`,
                      danger: true,
                      show: can("demands.register.void") && !r.voided && r.paid_paise === 0,
                    },
                    {
                      label: "Restore bill (un-void)",
                      icon: Ban,
                      onClick: () => onVoid({ ...r, _unvoid: true }),
                      testId: `unvoid-${r.demand_number}`,
                      show: can("demands.register.void") && r.voided && r.source === "manual",
                    },
                  ]}
                />
                <HistoryButton
                  entityType="demand"
                  entityId={r.id}
                  label={r.demand_number}
                  compact
                  testId={`history-${r.demand_number}`}
                />
              </div>
            </td>
          </tr>
        ))}
      {t.more > 0 && (
        <tr>
          <td colSpan={8} className="px-3 py-1 pl-20 text-[11px] text-txt-muted">
            + {t.more} more — narrow the filters or export CSV
          </td>
        </tr>
      )}
    </>
  );
}

function ManualSheet({ open, onOpenChange, opts, onSaved, initial }) {
  const [f, setF] = useState({
    project_id: "",
    block_id: "",
    booking_id: "",
    ...initial,
    kind: "manual",
    name: "",
    cash_amount: "",
    account_amount: "",
    due_date: "",
    note: "",
  });
  const [bk, setBk] = useState([]);
  const [effect, setEffect] = useState(null);
  const [towers, setTowers] = useState([]);
  const [extra, setExtra] = useState({ projects: [] });
  useEffect(() => {
    if (!f.project_id) return;
    api
      .get("/docgen/options", {
        params: { project_id: f.project_id, block_id: f.block_id || undefined },
      })
      .then((r) => {
        setTowers(r.data.towers);
        setBk(r.data.bookings.filter((b) => b.status === "Active"));
      });
  }, [f.project_id, f.block_id]);
  const body = useMemo(
    () => ({
      booking_id: f.booking_id,
      kind: f.kind,
      name: f.name,
      cash_amount: Number(f.cash_amount) || 0,
      account_amount: Number(f.account_amount) || 0,
      due_date: f.due_date,
      note: f.note || null,
    }),
    [f],
  );
  useEffect(() => {
    if (
      !body.booking_id ||
      !(body.cash_amount + body.account_amount) ||
      !body.due_date ||
      body.name.length < 2
    ) {
      setEffect(null);
      return;
    }
    api
      .post("/demands/manual", { ...body, preview: true })
      .then((r) => setEffect(r.data.effect))
      .catch(() => setEffect(null));
  }, [body]);
  const save = async () => {
    try {
      const r = await api.post("/demands/manual", body);
      toast.success(
        `${r.data.demand_number} raised · Bill raised +${inr(r.data.effect.bill_raised_delta_paise / 100)}`,
      );
      onOpenChange(false);
      onSaved();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent
        className="w-[420px] overflow-y-auto sm:max-w-[420px]"
        data-testid="manual-demand-sheet"
      >
        <SheetHeader>
          <SheetTitle>Manual bill</SheetTitle>
        </SheetHeader>
        <div className="mt-4 grid gap-2 text-sm">
          <Sel
            value={f.project_id}
            onChange={(v) => setF({ ...f, project_id: v, block_id: "", booking_id: "" })}
            testId="md-project"
          >
            <option value="">Project…</option>
            {[...opts.projects, ...extra.projects].map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </Sel>
          <QuickAddButton
            kind="project"
            onCreated={(p) => {
              setExtra((x) => ({ ...x, projects: [...x.projects, p] }));
              setF({ ...f, project_id: p.id, block_id: "", booking_id: "" });
            }}
            testId="md-quick-add-project"
          />
          <Sel
            value={f.block_id}
            onChange={(v) => setF({ ...f, block_id: v, booking_id: "" })}
            disabled={!f.project_id}
            testId="md-tower"
          >
            <option value="">Tower…</option>
            {towers.map((t) => (
              <option key={t.id} value={t.id}>
                {t.name}
              </option>
            ))}
          </Sel>
          <QuickAddButton
            kind="tower"
            prefill={{ project_id: f.project_id }}
            disabled={!f.project_id}
            onCreated={(t) => {
              setTowers((a) => [...a, t]);
              setF({ ...f, block_id: t.id, booking_id: "" });
            }}
            testId="md-quick-add-tower"
          />
          <Sel
            value={f.booking_id}
            onChange={(v) => setF({ ...f, booking_id: v })}
            disabled={!f.project_id}
            testId="md-booking"
          >
            <option value="">Booking…</option>
            {bk.map((b) => (
              <option key={b.id} value={b.id}>
                {b.customer_name} · {b.booking_number} · {b.flat_snapshot?.flat_number}
              </option>
            ))}
          </Sel>
          <Link
            to={`/bookings/new?project=${f.project_id}${f.block_id ? `&block=${f.block_id}` : ""}`}
            className="btn btn-ghost btn-sm"
            data-testid="md-new-booking-link"
          >
            New booking →
          </Link>
          <Sel value={f.kind} onChange={(v) => setF({ ...f, kind: v })} testId="md-kind">
            <option value="manual">Manual</option>
            <option value="other_charge">Other charge</option>
            <option value="bounce">Bounce charge</option>
          </Sel>
          <input
            className="input !h-9"
            placeholder="Charge / installment name"
            value={f.name}
            onChange={(e) => setF({ ...f, name: e.target.value })}
            data-testid="md-name"
          />
          <div className="grid grid-cols-2 gap-2">
            <AmountInput
              className="input !h-9"
              placeholder="P5 mode"
              value={f.cash_amount}
              onChange={(e) => setF({ ...f, cash_amount: e.target.value })}
              data-testid="md-cash"
            />
            <AmountInput
              className="input !h-9"
              placeholder="Account"
              value={f.account_amount}
              onChange={(e) => setF({ ...f, account_amount: e.target.value })}
              data-testid="md-account"
            />
          </div>
          <DateInput
            className="input !h-9"
            value={f.due_date}
            onChange={(e) => setF({ ...f, due_date: e.target.value })}
            data-testid="md-due"
          />
          <input
            className="input !h-9"
            placeholder="Note"
            value={f.note}
            onChange={(e) => setF({ ...f, note: e.target.value })}
            data-testid="md-note"
          />
          {effect && (
            <div className="rounded-xl bg-warm-50 p-3 text-xs" data-testid="md-effect">
              <p className="font-semibold text-ink-950">Ledger effect · {effect.booking_number}</p>
              <p>
                Bill raised +{inr(effect.bill_raised_delta_paise / 100)} → balance{" "}
                {inr((effect.balance_before_paise || 0) / 100)} →{" "}
                <b>{inr(effect.balance_after_paise / 100)}</b>
              </p>
            </div>
          )}
          <Button
            why={!effect ? "Fill the bill to see its effect first" : undefined}
            disabled={!effect}
            onClick={save}
            className="bg-ink-950 hover:bg-ink-800"
            data-testid="md-save"
          >
            Raise bill
          </Button>
        </div>
      </SheetContent>
    </Sheet>
  );
}

function VoidDialog({ row, onClose, onDone }) {
  const [reason, setReason] = useState("");
  if (!row) return null;
  const go = async () => {
    try {
      const r = await api.post(`/demands/${row.id}/void`, { reason });
      toast.success(
        r.data.ledger_held_it
          ? `${r.data.demand_number} voided · Bill raised ${inr(r.data.bill_raised_delta_paise / 100)} on ${r.data.booking_number}`
          : `${r.data.demand_number} voided · ledger unchanged (it never carried this demand)`,
      );
      setReason("");
      onClose();
      onDone();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink-950/50 p-4"
      data-testid="void-dialog"
    >
      <div className="w-full max-w-md rounded-2xl bg-white p-5">
        <h3 className="e-caps-blue">Void {row.demand_number}?</h3>
        <p className="mt-1 text-xs text-txt-secondary">
          Ledger effect: Bill raised −{inr(row.total_paise / 100)} on {row.booking_number}. A voided
          manual bill can be restored later with a reason; stage bills stay voided.
        </p>
        <div className="mt-3">
          <TypedMasterInput
            list="void_reason"
            value={reason}
            onChange={setReason}
            placeholder="Reason (required)"
            testId="void-reason"
          />
        </div>
        <div className="mt-3 flex justify-end gap-2">
          <Button variant="outline" onClick={onClose} data-testid="void-cancel">
            Cancel
          </Button>
          <Button
            why={reason.length < 3 ? "Type a reason (3+ letters)" : undefined}
            disabled={reason.length < 3}
            onClick={go}
            className="bg-brick hover:bg-brick/90"
            data-testid="void-confirm"
          >
            Void bill
          </Button>
        </div>
      </div>
    </div>
  );
}
