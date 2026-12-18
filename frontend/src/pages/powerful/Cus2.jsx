import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { legend, line, mlabel } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Seg, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

export const CUS2_TABS = [
  ["overview", "Overview"],
  ["bands", "Score bands"],
  ["topbottom", "Top & bottom 10"],
  ["customers", "Customers"],
  ["trend", "Trend"],
];
const pctf = (v) => (v == null ? "—" : `${v} %`);
const COLS = [
  { k: "customer", l: "Customer" },
  { k: "score", l: "Score" },
  { k: "on_time_pct", l: "On time", r: true, f: pctf },
  { k: "avg_days_late", l: "Avg days late", r: true },
  { k: "bills_due", l: "Bills due", r: true },
  { k: "late", l: "Paid late", r: true },
  { k: "bounces", l: "Bounces", r: true },
  { k: "waivers", l: "Waivers", r: true },
  { k: "reminders", l: "Reminders sent", r: true },
  { k: "last_payment", l: "Last payment", f: (v) => v || "—" },
];

const CUBE2 = {
  ontime: "Customers with bills due",
  late: "Customers who paid late",
  bounced: "Customers with a bounced cheque",
};

function Overview({ r, onDrill }) {
  const t = r.totals;
  return (
    <>
      <Cubes
        onPick={(id) =>
          id.length === 1
            ? onDrill({ by: "score", id, title: `Customers scoring ${id}` })
            : CUBE2[id] && onDrill({ by: "cube", id, title: CUBE2[id] })
        }
        list={[
          ...r.bands
            .filter((b) => b.score.length === 1)
            .map((b) => ({ id: b.score, l: `Score ${b.score}`, v: b.n, s: b.classic })),
          {
            id: "ontime",
            l: "On-time %",
            v: pctf(t.on_time_pct),
            s: `${t.on_time} of ${t.bills_due} bills`,
          },
          { id: "late", l: "Average days late", v: t.avg_days_late },
          { id: "bounced", l: "Bounced cheques", v: t.bounced },
          { id: "broken", l: "Broken promises", v: "—", s: t.broken_promises },
        ]}
      />
      <Tells items={r.insights} />
      <Ties r={r} />
    </>
  );
}

function Table({ rows, testid }) {
  const nav = useNavigate();
  return (
    <RoyalTable
      testid={testid}
      cols={COLS}
      rows={rows}
      keys={["score", "on_time_pct", "avg_days_late"]}
      onRow={(x) => nav(`/customers/${x.customer_id}`)}
    />
  );
}

function Bands({ r }) {
  const [s, setS] = useState("A");
  return (
    <Panel title="Score bands" sub="A ≥ 90 % · B 75–89 · C 60–74 · D 40–59 · E < 40 on time">
      <Seg
        name="score"
        opts={r.bands.map((b) => [b.score, `${b.score.length === 1 ? b.score : "None"} (${b.n})`])}
        on={s}
        onPick={setS}
      />
      <Table rows={r.customers.filter((c) => c.score === s)} testid="pw-score-table" />
    </Panel>
  );
}

function Trend({ r }) {
  const cats = r.trend.map((x) => mlabel(x.m));
  return (
    <Panel
      title="On-time % at each month end"
      sub="From data dated up to that day only"
      testid="pw-trend"
    >
      <Html
        html={
          line(
            cats,
            [
              {
                label: "On time",
                color: "#143b8c",
                values: r.trend.map((x) => x.on_time_pct || 0),
              },
            ],
            {
              fmt: (v) => `${Math.round(v)} %`,
            },
          ) + legend([["On-time %", "#143b8c"]])
        }
      />
    </Panel>
  );
}

export function Cus2({ tab, r, onDrill }) {
  if (tab === "bands") return <Bands r={r} />;
  if (tab === "topbottom")
    return (
      <>
        <Panel title="Top 10 — most on time" testid="pw-best">
          <Table rows={r.best} testid="pw-best-table" />
        </Panel>
        <Panel title="Bottom 10 — least on time" testid="pw-worst">
          <Table rows={r.worst} testid="pw-worst-table" />
        </Panel>
      </>
    );
  if (tab === "customers")
    return (
      <Panel title="Customers" sub="Regular first, then Family">
        <Table rows={r.customers} testid="pw-behaviour-table" />
      </Panel>
    );
  if (tab === "trend") return <Trend r={r} />;
  if (tab === "insights") return <Tells items={r.insights} />;
  return <Overview r={r} onDrill={onDrill} />;
}
