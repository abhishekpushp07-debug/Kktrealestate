import { exact, inr, legend, stackedBars } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";
import { Period } from "./Fin2";

export const FIN4_TABS = [
  ["overview", "Overview"],
  ["invoices", "Invoices"],
  ["rates", "Rates"],
  ["series", "Series check"],
];
export const FIN5_TABS = [
  ["overview", "Overview"],
  ["months", "By month"],
  ["projects", "By project"],
  ["stages", "Stages"],
];
const RATE_COLORS = { 1: "#0f5c3d", 5: "#1d3557", 18: "#a83a5e", 12: "#c8733a", 0: "#8a93a3" };
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const mon = (ym) => {
  const [y, m] = ym.split("-");
  return m === "01" ? `Jan ${y.slice(2)}` : MON[Number(m) - 1];
};
const money = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });
const GST_COLS = [
  money("taxable", "Taxable"),
  money("cgst", "CGST"),
  money("sgst", "SGST"),
  money("gst", "GST"),
  money("total", "Total"),
];

function Fin4Overview({ r, onDrill }) {
  const t = r.totals;
  const rates = [...new Set(r.rates.map((x) => x.rate))];
  const series = rates.map((rt) => ({
    label: `${rt} %`,
    color: RATE_COLORS[rt] || "#5b62d6",
    values: r.months.map((m) => m[String(rt)] || 0),
  }));
  return (
    <>
      <Cubes
        onPick={(id) =>
          id === "gaps"
            ? null
            : onDrill({ by: "all", id: null, title: "Every invoice in the period" })
        }
        list={[
          { id: "gst", l: "GST billed", v: inr(t.gst), s: `${t.invoices} invoices` },
          { id: "taxable", l: "Taxable value", v: inr(t.taxable) },
          { id: "cgst", l: "CGST", v: inr(t.cgst) },
          { id: "sgst", l: "SGST", v: inr(t.sgst) },
          { id: "total", l: "Invoice total", v: inr(t.total), cls: "pos" },
          { id: "gaps", l: "Series gaps", v: String(t.gaps), s: "see Series check" },
        ]}
      />
      <Panel title="GST by month and rate" testid="pw-hero-fin4">
        {r.months.length ? (
          <Html
            html={
              stackedBars(
                r.months.map((m) => mon(m.month)),
                series,
                { top: true },
              ) + legend(series.map((s) => [s.label, s.color]))
            }
          />
        ) : (
          <div className="sub">No invoices in this period.</div>
        )}
      </Panel>
      <Tells items={r.insights} />
      <Ties r={r} />
    </>
  );
}

export function Fin4({ tab, r, onDrill, filters, setFilters }) {
  const body =
    tab === "invoices" ? (
      <Panel title="Invoices" sub="Account documents only" testid="pw-invoices">
        <RoyalTable
          testid="pw-invoice-table"
          cols={[
            { k: "number", l: "Invoice" },
            { k: "day", l: "Date" },
            { k: "customer", l: "Customer", f: (v, x) => `${v || "—"} · ${x.flat || ""}` },
            { k: "rate", l: "Rate %", r: true },
            ...GST_COLS,
          ]}
          keys={["day", "gst", "total"]}
          rows={r.invoices}
          total={{ number: "Total", ...r.totals }}
        />
      </Panel>
    ) : tab === "rates" ? (
      <Panel title="By GST rate" testid="pw-rates">
        <RoyalTable
          testid="pw-rate-table"
          cols={[
            { k: "rate", l: "Rate", f: (v) => `${v} %` },
            { k: "n", l: "Invoices", r: true },
            ...GST_COLS,
          ]}
          rows={r.rates}
          total={{ rate: "All", n: r.totals.invoices, ...r.totals }}
          onRow={(x) => onDrill({ by: "rate", id: String(x.rate), title: `GST ${x.rate} %` })}
        />
      </Panel>
    ) : tab === "series" ? (
      <Panel
        title="Series check"
        sub="Every gap or voided number, with its recorded reason"
        testid="pw-series"
      >
        {r.gaps.length ? (
          <RoyalTable
            testid="pw-gap-table"
            cols={[
              { k: "number", l: "Number" },
              { k: "kind", l: "Kind" },
              { k: "reason", l: "Reason" },
            ]}
            keys={["kind", "reason"]}
            rows={r.gaps}
          />
        ) : (
          <div className="sub">No gaps: every number is used.</div>
        )}
      </Panel>
    ) : (
      <Fin4Overview r={r} onDrill={onDrill} />
    );
  return (
    <>
      <Period r={r} filters={filters} setFilters={setFilters} />
      {body}
    </>
  );
}

const F5_DRILL = {
  billed: { by: "kind", id: "Billed", title: "Billed, unpaid" },
  expected: { by: "kind", id: "Expected", title: "Expected, not yet billed" },
  now: { by: "bucket", id: "Past due", title: "Past due" },
  unscheduled: {
    by: "bucket",
    id: "Not yet scheduled — no planned date",
    title: "Not yet scheduled",
  },
};
const BUCKET_COLS = [
  { k: "bucket", l: "When" },
  money("billed", "Billed, unpaid", "neg"),
  money("expected", "Expected"),
  money("total", "Total", "pos"),
];

export function Fin5({ tab, r, onDrill }) {
  const t = r.totals;
  const drillBucket = (x) => onDrill({ by: "bucket", id: x.bucket, title: x.bucket });
  if (tab === "months")
    return (
      <Panel title="By month" sub="Tap a month for its bills and stages" testid="pw-f5-months">
        <RoyalTable
          testid="pw-f5-month-table"
          cols={BUCKET_COLS}
          rows={r.months}
          total={{
            bucket: "Total",
            billed: t.billed,
            expected: t.expected,
            total: t.billed + t.expected,
          }}
          onRow={drillBucket}
        />
      </Panel>
    );
  if (tab === "projects")
    return (
      <Panel title="By project" testid="pw-f5-projects">
        <RoyalTable
          testid="pw-f5-project-table"
          cols={[
            { k: "project", l: "Project" },
            money("billed", "Billed, unpaid", "neg"),
            money("expected", "Expected"),
            money("unscheduled", "No planned date"),
          ]}
          rows={r.projects}
          total={{
            project: "Total",
            billed: t.billed,
            expected: t.expected,
            unscheduled: t.unscheduled,
          }}
        />
      </Panel>
    );
  if (tab === "stages")
    return (
      <Panel
        title="Stages not yet billed"
        sub="Placed on the stage plan's date; no date is guessed"
        testid="pw-f5-stages"
      >
        <RoyalTable
          testid="pw-f5-stage-table"
          cols={[
            { k: "stage", l: "Stage" },
            { k: "n", l: "Bookings", r: true },
            { k: "date", l: "Planned date", f: (v) => v || "Not yet scheduled — no planned date" },
            money("expected", "Expected"),
          ]}
          keys={["date", "expected"]}
          rows={r.stages}
        />
      </Panel>
    );
  const months = r.months.filter((m) => /^\d{4}-\d{2}$/.test(m.bucket));
  return (
    <>
      <Cubes
        onPick={(id) =>
          onDrill(F5_DRILL[id] || { by: "all", id: null, title: "Everything still to come in" })
        }
        list={[
          {
            id: "billed",
            l: "Billed, unpaid",
            v: inr(t.billed),
            cls: "neg",
            s: "= FIN-1 Balance due",
          },
          { id: "expected", l: "Expected", v: inr(t.expected), s: "= FIN-1 Not yet billed" },
          { id: "now", l: "Past due", v: inr(t.now), cls: "neg" },
          { id: "next3", l: "Next 3 months", v: inr(t.next3), cls: "pos" },
          { id: "next12", l: "Next 12 months", v: inr(t.next12), cls: "pos" },
          {
            id: "unscheduled",
            l: "Not yet scheduled",
            v: inr(t.unscheduled),
            s: "no planned date",
          },
        ]}
      />
      <Panel title="Expected money by month" testid="pw-hero-fin5">
        <Html
          html={
            stackedBars(
              months.map((m) => mon(m.bucket)),
              [
                { label: "Billed, unpaid", color: "#c0392b", values: months.map((m) => m.billed) },
                { label: "Expected", color: "#1d3557", values: months.map((m) => m.expected) },
              ],
              { top: true },
            ) +
            legend([
              ["Billed, unpaid", "#c0392b"],
              ["Expected (not billed)", "#1d3557"],
            ])
          }
        />
      </Panel>
      <Tells items={r.insights} />
      <Ties r={r} />
    </>
  );
}
