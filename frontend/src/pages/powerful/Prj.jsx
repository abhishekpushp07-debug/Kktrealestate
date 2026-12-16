import { useNavigate } from "react-router-dom";
import {
  donut,
  exact,
  grouped,
  hbars,
  inr,
  legend,
  line,
  mlabel,
  stackedBars,
} from "@/lib/pwcharts";
import { Cubes, Html, Panel, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

// A4 PRJ-1…5 Powerful Projects · Amethyst & rose-gold
export const PRJ1_TABS = [
  ["overview", "Overview"],
  ["towers", "Towers"],
  ["actions", "Actions"],
  ["trend", "Trend"],
  ["insights", "Insights"],
];
export const PRJ2_TABS = [
  ["overview", "Overview"],
  ["towers", "Towers"],
  ["unbilled", "Unbilled"],
  ["stages", "Stages"],
  ["insights", "Insights"],
];
export const PRJ3_TABS = [
  ["overview", "Overview"],
  ["towers", "Towers"],
  ["timeline", "Timeline"],
  ["months", "Months"],
  ["table", "Table"],
];
export const PRJ4_TABS = [
  ["overview", "Overview"],
  ["measures", "Measures"],
  ["ranking", "Ranking"],
  ["table", "Table"],
  ["insights", "Insights"],
];
export const PRJ5_TABS = [
  ["overview", "Overview"],
  ["timeline", "Timeline"],
  ["delayed", "Delayed"],
  ["replanned", "Re-planned"],
  ["table", "Table"],
];

const AME = "#6b3fa0";
const ROSE = "#d8a48f";
const PLUM = "#3d1f5c";
const money = (k, l) => ({
  k,
  l,
  r: true,
  f: (v) => (v == null ? "—" : exact(v)),
  pf: (v) => (v == null ? "—" : inr(v, 2)),
});
const num = (k, l, suf = "") => ({
  k,
  l,
  r: true,
  f: (v) => (v == null ? "—" : `${Number(v).toLocaleString("en-IN")}${suf}`),
});
const txt = (k, l) => ({ k, l });
const PT = [txt("project", "Project"), txt("tower", "Tower")];
const tower = (r) => `/construction?block=${r.tower_id}`;

function Table({ rows, cols, testid, link = tower }) {
  const nav = useNavigate();
  return (
    <RoyalTable
      testid={testid}
      cols={cols}
      rows={rows.map((r, i) => ({
        ...r,
        tower_id: undefined,
        project_id: undefined,
        booking_id: undefined,
        id: i,
        _row: r,
      }))}
      onRow={(x) => nav(link(x._row))}
    />
  );
}

const Insights = ({ r }) => (
  <>
    <Tells items={r.insights} />
    <Ties r={r} />
    <Panel title="Definitions" testid="pw-defs">
      {r.definitions.map((d) => (
        <p key={d.term} className="sub">
          <b>{d.term}</b> — {d.text}
        </p>
      ))}
    </Panel>
  </>
);

function Facts({ facts, onDrill }) {
  return (
    <Panel title="Top 5 actions" sub="Each line opens its rows" testid="prj1-facts">
      <ol className="pw-facts">
        {facts.map((f) => (
          <li key={f.id}>
            <button
              type="button"
              className="pw-fact"
              data-zero={f.n === 0}
              onClick={() => onDrill({ by: "cube", id: f.id, title: f.text })}
              data-testid={`prj1-fact-${f.id}`}
            >
              {f.text}
            </button>
          </li>
        ))}
      </ol>
    </Panel>
  );
}

const TOWER_COLS = (ao) => [
  ...PT,
  num("sold_pct", "Sold %", " %"),
  money("value_sold", ao ? "Agreement value (Account)" : "₹ sold"),
  num("collected_pct", "Collected %", " %"),
  money("due", "Due"),
  num("construction_pct", "Construction %", " %"),
  txt("next_stage", "Next stage"),
];

export function Prj1({ tab, r, ao, onDrill }) {
  const t = r.totals;
  if (tab === "towers")
    return (
      <Panel title="Towers">
        <Table testid="prj1-towers" rows={r.towers} cols={TOWER_COLS(ao)} />
      </Panel>
    );
  if (tab === "actions") return <Facts facts={r.facts} onDrill={onDrill} />;
  if (tab === "trend")
    return (
      <Panel title="Collections, last 6 months" sub="Billed vs received, from the ledger">
        <Html
          testid="prj1-trend"
          html={
            line(
              r.trend.map((m) => mlabel(m.m)),
              [
                { label: "Billed", color: ROSE, values: r.trend.map((m) => m.billed) },
                { label: "Received", color: AME, values: r.trend.map((m) => m.paid) },
              ],
            ) +
            legend([
              ["Billed", ROSE],
              ["Received", AME],
            ])
          }
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={(id) =>
          id === "agreement" && onDrill({ by: "cube", id, title: "Agreement pending" })
        }
        list={[
          { id: "sold", l: "Sold %", v: `${t.sold_pct} %` },
          { id: "value", l: ao ? "Agreement value (Account)" : "₹ sold", v: inr(t.value_sold) },
          { id: "collected", l: "Collected %", v: `${t.collected_pct} %` },
          { id: "due", l: "Due", v: inr(t.due) },
          { id: "construction", l: "Construction %", v: `${t.construction_pct} %` },
          { id: "next", l: "Next stage", v: t.next_stage },
          { id: "agreement", l: "Agreement pending", v: t.agreement_pending },
        ]}
      />
      <Facts facts={r.facts} onDrill={onDrill} />
      <Panel title="Sold and unsold units">
        <Html
          testid="prj1-donut"
          html={donut(
            [
              { label: "Sold", value: t.sold, color: AME },
              { label: "Unsold", value: t.units - t.sold, color: ROSE },
            ],
            `${t.sold_pct} %`,
            "sold",
            (v) => v,
          )}
        />
      </Panel>
    </>
  );
}

function Dual({ rows }) {
  return (
    <div className="pw-dual" data-testid="prj2-dual">
      {rows.map((r) => (
        <div key={r.tower_id} className="pw-dual-r">
          <b>{r.tower}</b>
          <span className="pw-dual-bar" title={`Construction ${r.construction_pct} %`}>
            <i style={{ width: `${r.construction_pct}%`, background: PLUM }} />
          </span>
          <em>{r.construction_pct} % built</em>
          <span className="pw-dual-bar" title={`Billed ${r.billed_pct} %`}>
            <i style={{ width: `${r.billed_pct}%`, background: ROSE }} />
          </span>
          <em>{r.billed_pct} % billed</em>
        </div>
      ))}
    </div>
  );
}

const UNB_COLS = [
  txt("booking", "Booking"),
  txt("tower", "Tower"),
  txt("stage", "Stage"),
  txt("instalment", "Instalment"),
  money("amount", "Expected"),
];

export function Prj2({ tab, r, onDrill }) {
  const t = r.totals;
  const bk = (x) => `/bookings/${x.booking_id}`;
  if (tab === "towers")
    return (
      <Panel title="Towers">
        <Table
          testid="prj2-towers"
          rows={r.towers}
          cols={[
            ...PT,
            num("done", "Stages done"),
            num("construction_pct", "Construction %", " %"),
            num("billed_pct", "Billed %", " %"),
            money("billed", "Billed"),
            num("unbilled_n", "Unbilled"),
            money("unbilled", "₹ unbilled"),
          ]}
        />
      </Panel>
    );
  if (tab === "unbilled")
    return (
      <Panel title="Unbilled completed stages" sub="From the dues engine's own instalment state">
        {r.unbilled.length ? (
          <Table testid="prj2-unbilled" rows={r.unbilled} cols={UNB_COLS} link={bk} />
        ) : (
          <p className="sub" data-testid="prj2-all-billed">
            All billed ✓
          </p>
        )}
      </Panel>
    );
  if (tab === "stages")
    return (
      <Panel title="Completed stages and their bills">
        <Table
          testid="prj2-stages"
          rows={r.stages}
          cols={[
            txt("tower", "Tower"),
            txt("stage", "Stage"),
            txt("completed_on", "Completed"),
            num("bookings_billed", "Bookings billed"),
            money("billed", "Billed"),
            money("unbilled", "Unbilled"),
          ]}
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id: id === "billed" ? "done" : id, title: "Rows" })}
        list={[
          { id: "done", l: "Stages done", v: `${t.stages_done} of ${t.stages}` },
          { id: "billed", l: "Billed ₹", v: inr(t.billed) },
          { id: "unbilled", l: "Unbilled completed", v: t.unbilled_n === 0 ? "0 ✓" : t.unbilled_n },
          { id: "unbilled_amt", l: "₹ unbilled", v: t.unbilled ? inr(t.unbilled) : "All billed ✓" },
        ]}
      />
      {r.reconciling && (
        <p className="sub pw-recon" data-testid="prj2-reconciling">
          ⓘ {r.reconciling.text}
        </p>
      )}
      <Panel title="Construction vs billed, per tower">
        <Dual rows={r.towers} />
      </Panel>
    </>
  );
}

const split = (ao) =>
  ao
    ? [{ label: "Account", color: AME, k: "account" }]
    : [
        { label: "Account", color: AME, k: "account" },
        { label: "P5", color: ROSE, k: "p5" },
      ];

function Timeline({ rows, ao }) {
  return (
    <div className="pw-tl" data-testid="prj3-timeline">
      {rows.map((t) => (
        <div key={t.tower_id} className="pw-tl-r">
          <b>{t.tower}</b>
          <div className="pw-tl-line">
            {t.stages.map((s) => (
              <span
                key={s.seq}
                className="pw-tl-s"
                title={`${s.stage} · ${s.planned || "Not yet scheduled"}`}
              >
                <i
                  style={{
                    width: 10 + Math.min(34, Math.sqrt(s.amount / 1e7) * 6),
                    height: 10 + Math.min(34, Math.sqrt(s.amount / 1e7) * 6),
                  }}
                />
                <small>{s.stage}</small>
                <em>{s.amount ? inr(ao ? s.account : s.amount, 1) : "—"}</em>
              </span>
            ))}
            {!t.stages.length && <em>All stages done</em>}
          </div>
        </div>
      ))}
    </div>
  );
}

export function Prj3({ tab, r, ao, onDrill }) {
  const t = r.totals;
  const cols = [
    ...PT,
    txt("next_stage", "Next stage"),
    txt("planned", "Planned"),
    num("bookings", "Bookings"),
    money("amount", "₹ to bill"),
    money("account", "Account"),
    ...(ao ? [] : [money("p5", "P5")]),
    num("agreement_pending", "Agreement pending"),
  ];
  if (tab === "towers")
    return (
      <Panel title="Next stage per tower">
        <Html
          testid="prj3-towers"
          html={
            stackedBars(
              r.table.map((x) => x.tower),
              split(ao).map((s) => ({ ...s, values: r.table.map((x) => x[s.k]) })),
              { top: true },
            ) + legend(split(ao).map((s) => [s.label, s.color]))
          }
        />
      </Panel>
    );
  if (tab === "timeline")
    return (
      <Panel title="Pending stages per tower" sub="Bubble size = ₹ to bill">
        <Timeline rows={r.timeline} ao={ao} />
      </Panel>
    );
  if (tab === "months")
    return (
      <Panel
        title="₹ to bill by month of planned date"
        sub="Stages with no planned date are never given one"
      >
        <Html
          testid="prj3-months"
          html={hbars(
            r.months.map((m) => [m.month.length === 7 ? mlabel(m.month) : m.month, m.amount]),
            AME,
            { L: 230 },
          )}
        />
      </Panel>
    );
  if (tab === "table")
    return (
      <Panel title="Next demands">
        <Table testid="prj3-table" rows={r.table} cols={cols} />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={(id) =>
          onDrill({ by: "cube", id: id === "later" ? "later" : "next", title: "Instalments" })
        }
        list={[
          { id: "next", l: "Towers with a next stage", v: t.towers_pending },
          { id: "next_amt", l: "₹ to bill on the next stage", v: inr(t.next_amount) },
          {
            id: "split",
            l: ao ? "Account share" : "Account / P5",
            v: ao ? inr(t.next_account) : `${inr(t.next_account, 1)} / ${inr(t.next_p5, 1)}`,
          },
          { id: "agreement", l: "Agreement pending", v: t.agreement_pending },
        ]}
      />
      <Panel title="Stage timeline">
        <Timeline rows={r.timeline} ao={ao} />
      </Panel>
    </>
  );
}

const M4 = {
  sold_pct: "Sold %",
  value_sold: "₹ sold",
  avg_rate: "Average rate",
  collected_pct: "Collected %",
  due: "Due",
  construction_pct: "Construction %",
};
const fmt4 = (k, v) => (["value_sold", "due", "avg_rate"].includes(k) ? inr(v, 1) : `${v} %`);

export function Prj4({ tab, r, ao, onDrill }) {
  const label = (k) => (k === "value_sold" && ao ? "Agreement value (Account)" : M4[k]);
  if (tab === "measures")
    return (
      <>
        {r.measures.map((k) => (
          <Panel key={k} title={label(k)}>
            <Html
              testid={`prj4-m-${k}`}
              html={hbars(
                r.towers.map((x) => [x.tower, x[k]]),
                AME,
                { fmt: (v) => fmt4(k, v) },
              )}
            />
          </Panel>
        ))}
      </>
    );
  if (tab === "ranking")
    return (
      <Panel title="Ranking" sub="Ahead / behind against the towers' average">
        <div className="pw-rank" data-testid="prj4-ranking">
          {r.ranking.map((x, i) => (
            <div key={x.tower_id} className="pw-rank-r">
              <b>
                {i + 1}. {x.tower}
              </b>
              {r.measures.map((k) => (
                <span
                  key={k}
                  className={`pw-chip ${x.chips[k]}`}
                  title={`${label(k)}: ${fmt4(k, x[k])}`}
                >
                  {label(k)} · {x.chips[k]}
                </span>
              ))}
            </div>
          ))}
        </div>
      </Panel>
    );
  if (tab === "table")
    return (
      <>
        <Panel title="Towers">
          <Table
            testid="prj4-towers"
            rows={r.towers}
            cols={[
              ...PT,
              ...r.measures.map((k) =>
                ["value_sold", "due", "avg_rate"].includes(k)
                  ? money(k, label(k))
                  : num(k, label(k), " %"),
              ),
            ]}
          />
        </Panel>
        <Panel title="Projects">
          <Table
            testid="prj4-projects"
            rows={r.projects}
            link={() => "/projects"}
            cols={[
              txt("project", "Project"),
              ...r.measures.map((k) =>
                ["value_sold", "due", "avg_rate"].includes(k)
                  ? money(k, label(k))
                  : num(k, label(k), " %"),
              ),
            ]}
          />
        </Panel>
      </>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={() => onDrill({ by: "cube", id: "tower", title: "Towers" })}
        list={[
          { id: "towers", l: "Towers", v: r.totals.towers },
          { id: "projects", l: "Projects", v: r.totals.projects },
          {
            id: "value",
            l: ao ? "Agreement value (Account)" : "₹ sold",
            v: inr(r.totals.value_sold),
          },
          { id: "due", l: "Due", v: inr(r.totals.due) },
        ]}
      />
      <Panel title="Sold % vs construction %">
        <Html
          testid="prj4-hero"
          html={
            grouped(
              r.towers.map((x) => x.tower),
              [
                { label: "Sold %", color: AME, values: r.towers.map((x) => x.sold_pct) },
                {
                  label: "Construction %",
                  color: ROSE,
                  values: r.towers.map((x) => x.construction_pct),
                },
              ],
              { fmt: (v) => `${v}` },
            ) +
            legend([
              ["Sold %", AME],
              ["Construction %", ROSE],
            ])
          }
        />
      </Panel>
    </>
  );
}

const ROWS5 = [
  ...PT,
  txt("stage", "Stage"),
  txt("state", "State"),
  txt("baseline", "Baseline"),
  txt("planned", "Planned"),
  txt("actual", "Actual"),
  num("delay_days", "Delay days"),
  txt("replanned", "Re-planned"),
  money("waiting", "₹ waiting"),
];

function Bars5({ rows }) {
  const towers = [...new Set(rows.map((r) => r.tower))];
  return (
    <div className="pw-tl" data-testid="prj5-timeline">
      {towers.map((tw) => (
        <div key={tw} className="pw-tl-r">
          <b>{tw}</b>
          <div className="pw-tl-line">
            {rows
              .filter((r) => r.tower === tw)
              .map((r) => (
                <span
                  key={r.stage}
                  className="pw-ms"
                  data-state={r.state}
                  title={`${r.stage} · ${r.state}${r.delay_days ? ` · ${r.delay_days} days` : ""}${r.replanned ? ` · ${r.replanned}` : ""}`}
                >
                  <small>{r.stage}</small>
                  <em>{r.baseline || (r.actual ? "No planned date" : "Not yet scheduled")}</em>
                  <em>{r.actual ? `done ${r.actual.slice(0, 10)}` : r.state}</em>
                </span>
              ))}
          </div>
        </div>
      ))}
    </div>
  );
}

export function Prj5({ tab, r, onDrill }) {
  const t = r.totals;
  if (tab === "timeline")
    return (
      <Panel title="Planned vs actual, per tower">
        <Bars5 rows={r.rows} />
      </Panel>
    );
  if (tab === "delayed")
    return (
      <Panel title="Delayed and running late">
        {r.delayed.length ? (
          <Table testid="prj5-delayed" rows={r.delayed} cols={ROWS5} />
        ) : (
          <p className="sub">No stage is late ✓</p>
        )}
      </Panel>
    );
  if (tab === "replanned")
    return (
      <Panel title="Re-planned stages" sub="Baseline = the first planned date in the audit log">
        {r.replanned.length ? (
          <Table testid="prj5-replanned" rows={r.replanned} cols={ROWS5} />
        ) : (
          <p className="sub">No stage has been re-planned.</p>
        )}
      </Panel>
    );
  if (tab === "table")
    return (
      <>
        <Panel title="All stages">
          <Table testid="prj5-table" rows={r.rows} cols={ROWS5} />
        </Panel>
        <Insights r={r} />
      </>
    );
  return (
    <>
      <Cubes
        onPick={(id) =>
          onDrill({
            by: "cube",
            id: ["avg", "waiting"].includes(id) ? "late" : id,
            title: "Stages",
          })
        }
        list={[
          { id: "ontime", l: "On time", v: t.on_time },
          { id: "delayed", l: "Delayed", v: t.delayed },
          { id: "late", l: "Running late", v: t.running_late },
          { id: "avg", l: "Average delay days", v: t.avg_delay },
          { id: "waiting", l: "₹ waiting on delay", v: inr(t.waiting) },
        ]}
      />
      <Panel
        title="Milestones"
        sub={`${t.not_scheduled} stages not yet scheduled · ${t.replanned} re-planned`}
      >
        <Bars5 rows={r.rows} />
      </Panel>
    </>
  );
}
