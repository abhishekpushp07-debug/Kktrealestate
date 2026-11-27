import { exact, hbars, inr, legend, line, mlabel } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

export const FIN3_TABS = [
  ["overview", "Overview"],
  ["bands", "Ageing bands"],
  ["top", "Top debtors"],
  ["customers", "Customers"],
  ["trend", "Trend"],
];
const BAND_LABEL = {
  "Not due": "Not due yet",
  "0-30": "0–30 days",
  "31-60": "31–60 days",
  "61-90": "61–90 days",
  "90+": "90+ days",
  "Other bills": "Other bills",
};
const BAND_COLOR = {
  "Not due": "#8a93a3",
  "0-30": "#d9b45a",
  "31-60": "#e29a2a",
  "61-90": "#c8733a",
  "90+": "#c0392b",
  "Other bills": "#5b62d6",
};
const money = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });
const Phone = ({ v }) =>
  v ? (
    <a href={`tel:${v}`} data-testid={`pw-call-${v}`}>
      {v}
    </a>
  ) : (
    "—"
  );

function Overview({ r, onDrill }) {
  const t = r.totals;
  const CUBE_BAND = { d90: "90+", other: "Other bills", "not-due": "Not due" };
  return (
    <>
      <Cubes
        onPick={(id) =>
          CUBE_BAND[id]
            ? onDrill({ by: "band", id: CUBE_BAND[id], title: BAND_LABEL[CUBE_BAND[id]] })
            : onDrill({ by: "all", id: null, title: "Every unpaid bill" })
        }
        list={[
          {
            id: "total-due",
            l: "Total due",
            v: inr(t.due),
            cls: "neg",
            s: `${t.debtors} bookings · = FIN-1 Balance due`,
          },
          {
            id: "overdue",
            l: "Past due date",
            v: inr(t.overdue),
            cls: "neg",
            s: "0–30 to 90+ days",
          },
          { id: "d90", l: "90+ days", v: inr(t.d90), cls: "neg", s: `${t.d90_n} bookings` },
          { id: "not-due", l: "Not due yet", v: inr(t.not_due) },
          { id: "other", l: "Other bills", v: inr(t.other_bills), s: "no due date" },
          {
            id: "offset",
            l: "Advance on another share",
            v: inr(t.advance_offset),
            s: "lowers the same booking's due",
          },
        ]}
      />
      <Panel
        title="How old is what we are owed?"
        sub="Tap a band in Ageing bands for its bills"
        testid="pw-hero-fin3"
      >
        <Html
          html={hbars(
            r.bands.filter((b) => b.band !== "Not due").map((b) => [BAND_LABEL[b.band], b.amount]),
            "#c0392b",
            { L: 110 },
          )}
        />
      </Panel>
      <Tells items={r.insights} />
      <Ties r={r} />
    </>
  );
}

function Bands({ r, onDrill }) {
  return (
    <div className="pw-cubes" data-testid="pw-bands">
      {r.bands.map((b, i) => (
        <button
          key={b.band}
          className="pw-cube pw-band"
          style={{ "--i": i, borderColor: BAND_COLOR[b.band] }}
          onClick={() =>
            onDrill({
              by: "band",
              id: b.band,
              title: `${BAND_LABEL[b.band]} · the bills behind it`,
            })
          }
          data-testid={`pw-band-${b.band}`}
        >
          <div className="l">{BAND_LABEL[b.band]}</div>
          <div className="v neg">{inr(b.amount)}</div>
          <div className="s">{b.n} bookings · tap for the bills</div>
        </button>
      ))}
    </div>
  );
}

const DEBTOR_COLS = [
  { k: "customer", l: "Customer", f: (v, x) => `${v || "—"} · ${x.flat || ""}` },
  money("due", "⚑ Due", "neg"),
  money("d90", "90+ days", "neg"),
  { k: "oldest_due", l: "Oldest bill", f: (v, x) => (v ? `${x.oldest_bill} · ${v}` : "—") },
  { k: "oldest_age", l: "Age (days)", r: true, f: (v) => (v && v > 0 ? v : "—") },
  { k: "last_payment", l: "Last payment", f: (v) => v || "—" },
  { k: "next_due", l: "Next due", f: (v) => v || "—" },
  { k: "phone", l: "Phone", f: (v) => <Phone v={v} /> },
  { k: "agreement", l: "Agreement" },
  { k: "tower", l: "Project · tower", f: (v, x) => `${x.project} · ${v}` },
];

function Debtors({ rows, onDrill, testid, title }) {
  return (
    <Panel title={title} sub="Tap a row for its unpaid bills" testid={`${testid}-panel`}>
      <RoyalTable
        testid={testid}
        cols={DEBTOR_COLS}
        keys={["due", "oldest_age", "next_due", "last_payment", "phone", "agreement"]}
        rows={rows}
        onRow={(x) =>
          onDrill({ by: "booking", id: x.booking_id, title: `${x.customer} · ${x.flat}` })
        }
      />
    </Panel>
  );
}

function Trend({ r }) {
  const cats = r.trend.map((x) => mlabel(x.m));
  return (
    <Panel
      title="Dues at each month end"
      sub="Unpaid bills and the part past its due date"
      testid="pw-trend"
    >
      <Html
        html={
          line(cats, [
            { label: "Unpaid", color: "#1d3557", values: r.trend.map((x) => x.due) },
            { label: "Past due", color: "#c0392b", values: r.trend.map((x) => x.overdue) },
          ]) +
          legend([
            ["Unpaid bills", "#1d3557"],
            ["Past due date", "#c0392b"],
          ])
        }
      />
    </Panel>
  );
}

export function Fin3({ tab, r, onDrill }) {
  if (tab === "bands") return <Bands r={r} onDrill={onDrill} />;
  if (tab === "top")
    return <Debtors rows={r.top} onDrill={onDrill} testid="pw-top" title="Top 10 debtors" />;
  if (tab === "customers")
    return (
      <Debtors
        rows={r.debtors}
        onDrill={onDrill}
        testid="pw-debtors"
        title="Every customer who owes"
      />
    );
  if (tab === "trend") return <Trend r={r} />;
  return <Overview r={r} onDrill={onDrill} />;
}
