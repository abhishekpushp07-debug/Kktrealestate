import { useNavigate } from "react-router-dom";
import { donut, funnel, grouped, hbars, inr, legend, line, stackedBars } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";
import { DateInput } from "@/components/common/DateInput";
import { addDays, addMonths, businessToday, monthStart } from "@/lib/businessDay";

// A5 ENQ-1…5 Powerful Inquiries · Topaz & champagne
const tabs = (...t) => t.map((x) => [x.toLowerCase().replace(/[^a-z]+/g, "_"), x]);
export const ENQ1_TABS = tabs("Overview", "Funnel", "By project", "Period compare", "Insights");
export const ENQ2_TABS = tabs("Overview", "Sources", "Conversion", "Table", "Insights");
export const ENQ3_TABS = tabs("Overview", "Response", "Due & overdue", "Discipline", "Table");
export const ENQ4_TABS = tabs("Overview", "Weekly", "By project & person", "Register", "Insights");
export const ENQ5_TABS = tabs("Overview", "Pipeline", "Ageing", "Lost", "Lead register");

const TOPAZ = "#b8681a";
const DEEP = "#6e3d08";
const CHAMP = "#d9bf8c";
const GREY = "#9aa2b2";
const RED = "#b03a2e";
const n = (v) => (v == null ? "—" : Number(v).toLocaleString("en-IN"));
const num = (k, l, suf = "") => ({ k, l, r: true, f: (v) => (v == null ? "—" : `${n(v)}${suf}`) });
const money = (k, l) => ({ k, l, r: true, f: (v) => inr(v || 0, 2) });
const txt = (k, l) => ({ k, l });
const LEAD = [txt("lead_number", "Lead no."), txt("name", "Lead"), txt("phone", "Phone")];
const toLead = (x) => (x.lead_id ? `/leads/${x.lead_id}` : "/leads?tab=visits");

function Table({ rows, cols, testid, link = toLead }) {
  const nav = useNavigate();
  return (
    <RoyalTable
      testid={testid}
      cols={cols}
      rows={rows.map((r, i) => ({ ...r, id: i, _row: r }))}
      onRow={link ? (x) => nav(link(x._row)) : undefined}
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

const pick = (onDrill, title) => (id) => onDrill({ by: "cube", id, title: title(id) });

export function Enq1({ tab, r, onDrill }) {
  const t = r.totals;
  const hero = (
    <Panel title="Inquiry funnel" sub="Each step counts leads that reached it; Lost sits aside">
      <Html
        testid="enq1-funnel"
        html={funnel(
          r.steps.map((s) => ({ s: s.label, n: s.reached })),
          "#8a4a0b",
          "#5a3006",
          t.lost,
          { solid: true },
        )}
      />
    </Panel>
  );
  if (tab === "funnel")
    return (
      <>
        {hero}
        <Panel title="Steps">
          <Table
            testid="enq1-steps"
            link={null}
            rows={r.steps}
            cols={[
              txt("label", "Step"),
              num("reached", "Reached"),
              num("pct", "% of inquiries", " %"),
              num("step_pct", "From previous step", " %"),
              num("now", "Now in stage"),
            ]}
          />
        </Panel>
      </>
    );
  if (tab === "by_project")
    return (
      <Panel title="Step counts by project">
        <Table
          testid="enq1-projects"
          link={null}
          rows={r.projects}
          cols={[
            txt("project", "Project"),
            num("inquiries", "Inquiries"),
            num("Contacted", "Contacted"),
            num("Visit done", "Visit done"),
            num("Negotiation", "Negotiation"),
            num("Booked", "Booked"),
            num("lost", "Lost"),
          ]}
        />
      </Panel>
    );
  if (tab === "period_compare")
    return (
      <Panel title="This period vs the period before" sub="Same length, back to back">
        <Html
          testid="enq1-compare"
          html={
            grouped(
              ["Inquiries", "Booked", "Lost"],
              r.compare.map((c, i) => ({
                label: `${c.period} (${c.from} → ${c.to})`,
                color: i ? CHAMP : TOPAZ,
                values: [c.inquiries, c.booked, c.lost],
              })),
            ) +
            legend(r.compare.map((c, i) => [`${c.period} ${c.from} → ${c.to}`, i ? CHAMP : TOPAZ]))
          }
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={pick(onDrill, (id) => (id === "inquiries" ? "Inquiries" : `Reached ${id}`))}
        list={[
          {
            id: "inquiries",
            l: "Inquiries",
            v: n(t.inquiries),
            s: `${n(t.this_month)} this month`,
          },
          { id: "Contacted", l: "Contacted %", v: `${t.contacted_pct} %` },
          { id: "Site Visit Done", l: "Visit %", v: `${t.visit_pct} %` },
          { id: "Converted", l: "Booked %", v: `${t.booked_pct} %` },
          { id: "Lost", l: "Lost %", v: `${t.lost_pct} %` },
        ]}
      />
      {hero}
    </>
  );
}

const SRC_COLS = [
  txt("source", "Source"),
  num("leads", "Inquiries"),
  num("visited", "Visited"),
  num("converted", "Bookings"),
  num("lost", "Lost"),
  num("conversion_pct", "Conversion %", " %"),
  money("booking_value", "₹ booked"),
];

export function Enq2({ tab, r, onDrill }) {
  const t = r.totals;
  const s = r.sources;
  if (tab === "sources")
    return (
      <Panel
        title="Per source: inquiries → visits → bookings"
        sub="₹ booked is the agreement value"
      >
        <Html
          testid="enq2-bars"
          html={
            grouped(
              s.map((x) => x.source),
              [
                { label: "Inquiries", color: CHAMP, values: s.map((x) => x.leads) },
                { label: "Visited", color: TOPAZ, values: s.map((x) => x.visited) },
                { label: "Bookings", color: DEEP, values: s.map((x) => x.converted) },
              ],
              { w: 720 },
            ) +
            legend([
              ["Inquiries", CHAMP],
              ["Visited", TOPAZ],
              ["Bookings", DEEP],
            ])
          }
        />
        <Html
          testid="enq2-value"
          html={hbars(
            s.map((x) => [x.source, x.booking_value]),
            TOPAZ,
          )}
        />
      </Panel>
    );
  if (tab === "conversion")
    return (
      <Panel title="Bookings by source">
        <Html
          testid="enq2-donut"
          html={donut(
            s.map((x, i) => ({
              label: x.source,
              value: x.converted,
              color: [TOPAZ, DEEP, CHAMP, "#8a5a2b", "#e0a458", "#5c4a32", GREY][i % 7],
            })),
            n(t.bookings),
            "bookings",
            (v) => n(v),
          )}
        />
      </Panel>
    );
  if (tab === "table")
    return (
      <Panel title="Sources">
        <Table testid="enq2-table" link={null} rows={s} cols={SRC_COLS} />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <Cubes
      onPick={(id) =>
        id === "best" && t.best !== "—" && onDrill({ by: "cube", id: t.best, title: t.best })
      }
      list={[
        { id: "best", l: "Best source", v: t.best, s: `${n(t.best_bookings)} bookings` },
        { id: "bookings", l: "Bookings", v: n(t.bookings), s: `across ${n(t.sources)} sources` },
        { id: "booked_value", l: "₹ booked", v: inr(t.booked_value) },
        { id: "leads", l: "Inquiries", v: n(t.leads) },
      ]}
    />
  );
}

const DUE_COLS = [
  ...LEAD,
  txt("owner", "Sales person"),
  txt("next_follow_up", "Due"),
  num("follow_up_days_late", "Days overdue"),
  txt("last_note", "Last note"),
];

export function Enq3({ tab, r, onDrill }) {
  const t = r.totals;
  if (tab === "response")
    return (
      <Panel title="First reply" sub="Enquiry → first stage after New (classic bands)">
        <Html
          testid="enq3-bands"
          html={hbars(
            r.bands.map((b) => [b.band, b.n]),
            TOPAZ,
            { fmt: n },
          )}
        />
      </Panel>
    );
  if (tab === "due_overdue")
    return (
      <Panel title="Due today and overdue" sub="As of now">
        <Table testid="enq3-due" rows={r.due} cols={DUE_COLS} />
      </Panel>
    );
  if (tab === "discipline")
    return (
      <Panel
        title="On time vs late, per sales person"
        sub="A follow-up is on time when logged by the date promised before it"
      >
        {r.people.length ? (
          <Html
            testid="enq3-people"
            html={
              stackedBars(
                r.people.map((p) => p.owner),
                [
                  { label: "On time", color: TOPAZ, values: r.people.map((p) => p.on_time) },
                  { label: "Late", color: RED, values: r.people.map((p) => p.late) },
                ],
                { fmt: n, top: true },
              ) +
              legend([
                ["On time", TOPAZ],
                ["Late", RED],
              ])
            }
          />
        ) : (
          <p className="sub" data-testid="enq3-no-logs">
            No follow-up has been logged against an earlier promise yet.
          </p>
        )}
      </Panel>
    );
  if (tab === "table")
    return (
      <Panel title="Logged follow-ups">
        <Table
          testid="enq3-table"
          rows={r.discipline}
          cols={[
            txt("lead_number", "Lead no."),
            txt("name", "Lead"),
            txt("owner", "Sales person"),
            txt("promised", "Promised"),
            txt("logged", "Logged"),
            txt("result", "Result"),
          ]}
        />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={pick(
          onDrill,
          (id) => ({ today: "Due today", overdue: "Overdue", missed: "Missed" })[id] || id,
        )}
        list={[
          {
            id: "median",
            l: "Median first reply",
            v: t.median_h == null ? "—" : `${t.median_h} h`,
            s: `${n(t.responded)} replied`,
          },
          { id: "today", l: "Due today", v: n(t.due_today) },
          { id: "overdue", l: "Overdue", v: n(t.overdue) },
          { id: "missed", l: "Missed", v: n(t.missed), s: "open leads, follow-up overdue" },
          {
            id: "on_time",
            l: "On-time %",
            v: `${t.on_time_pct} %`,
            s: `${n(t.on_time)} of ${n(t.logged)}`,
          },
        ]}
      />
      <Insights r={r} />
    </>
  );
}

export function Enq4({ tab, r, onDrill }) {
  const t = r.totals;
  const w = r.weekly;
  if (tab === "weekly")
    return (
      <Panel title="Visits per week" sub="Bars: visits · line: visit → booking %">
        <Html
          testid="enq4-weekly"
          html={
            grouped(
              w.map((x) => x.week.slice(5)),
              [{ label: "Visits", color: TOPAZ, values: w.map((x) => x.visits) }],
              { w: 720 },
            ) +
            line(
              w.map((x) => x.week.slice(5)),
              [{ label: "Visit → booking %", color: DEEP, values: w.map((x) => x.conversion_pct) }],
              { fmt: (v) => `${Math.round(v)} %`, w: 720 },
            ) +
            legend([
              ["Visits", TOPAZ],
              ["Visit → booking %", DEEP],
            ])
          }
        />
      </Panel>
    );
  if (tab === "by_project_person")
    return (
      <Panel title="By project and sales person">
        <Table
          testid="enq4-groups"
          link={null}
          rows={r.groups}
          cols={[
            txt("project", "Project"),
            txt("owner", "Sales person"),
            num("visits", "Visits"),
            num("completed", "Completed"),
            num("no_show", "No-show"),
            num("converted", "Booked"),
            num("conversion_pct", "Visit → booking %", " %"),
          ]}
        />
      </Panel>
    );
  if (tab === "register")
    return (
      <Panel title="Visit register">
        <Table
          testid="enq4-register"
          rows={r.visits}
          cols={[
            txt("visit_number", "Visit"),
            txt("date", "Date"),
            txt("name", "Visitor"),
            txt("project", "Project"),
            txt("status", "Status"),
            txt("outcome", "Outcome"),
            txt("owner", "Sales person"),
            txt("converted", "Booked"),
          ]}
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <Cubes
      onPick={pick(onDrill, (id) => id)}
      list={[
        { id: "visits", l: "Visits", v: n(t.visits) },
        { id: "completed", l: "Completed", v: n(t.completed) },
        { id: "no-show", l: "No-show", v: n(t.no_show) },
        {
          id: "converted",
          l: "Visit → booking %",
          v: `${t.conversion_pct} %`,
          s: `${n(t.converted)} booked`,
        },
        { id: "repeat", l: "Repeat visits", v: n(t.repeat), s: "leads with 2+ visits" },
      ]}
    />
  );
}

const STACK = [
  ["new", "New", CHAMP],
  ["contacted", "Contacted", "#e0a458"],
  ["visit_scheduled", "Visit booked", TOPAZ],
  ["visit_done", "Visited", "#8a5a2b"],
  ["negotiation", "Negotiating", DEEP],
];

export function Enq5({ tab, r, onDrill }) {
  const t = r.totals;
  if (tab === "pipeline")
    return (
      <Panel title="Open leads per person, by stage">
        <Html
          testid="enq5-stack"
          html={
            stackedBars(
              r.team.map((p) => p.owner),
              STACK.map(([k, label, color]) => ({ label, color, values: r.team.map((p) => p[k]) })),
              { fmt: n, top: true },
            ) + legend(STACK.map(([, l, c]) => [l, c]))
          }
        />
        <Table
          testid="enq5-team"
          link={null}
          rows={r.team}
          cols={[
            txt("owner", "Sales person"),
            num("open", "Open"),
            num("fu_overdue", "Follow-ups overdue"),
            num("visits_next_7", "Visits next 7 d"),
            num("converted", "Booked"),
            num("lost", "Lost"),
          ]}
        />
      </Panel>
    );
  if (tab === "ageing")
    return (
      <Panel title="Open leads by age" sub={`${n(t.idle_30)} untouched for over 30 days`}>
        <Html
          testid="enq5-bands"
          html={hbars(
            r.bands.map((b) => [b.band, b.n]),
            TOPAZ,
            { fmt: n },
          )}
        />
      </Panel>
    );
  if (tab === "lost")
    return (
      <Panel title="Why leads were lost">
        <Html
          testid="enq5-reasons"
          html={hbars(
            r.reasons.map((b) => [b.reason, b.n]),
            RED,
            { fmt: n, L: 190 },
          )}
        />
        <Table
          testid="enq5-lost"
          rows={r.lost_rows}
          cols={[
            ...LEAD,
            txt("lost_reason", "Reason"),
            txt("lost_on", "Lost on"),
            txt("owner", "Sales person"),
          ]}
        />
      </Panel>
    );
  if (tab === "lead_register")
    return (
      <Panel title="Lead register" sub="Every lead; a row opens the lead">
        <Table
          testid="enq5-register"
          rows={r.register}
          cols={[
            ...LEAD,
            txt("project", "Project"),
            txt("source", "Source"),
            txt("owner", "Sales person"),
            txt("status", "Stage"),
            txt("created_on", "Enquiry"),
            num("age_days", "Age (days)"),
            txt("next_follow_up", "Next follow-up"),
          ]}
        />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={pick(onDrill, (id) => id)}
        list={[
          { id: "open", l: "Open leads", v: n(t.open) },
          { id: "pipeline", l: "Pipeline value (stated budgets)", v: inr(t.pipeline_value) },
          { id: "booked", l: "Booked", v: n(t.booked) },
          { id: "lost", l: "Lost", v: n(t.lost) },
          { id: "age", l: "Average age", v: `${t.avg_age} days` },
        ]}
      />
      <Insights r={r} />
    </>
  );
}

export function EnqPeriod({ filters, setFilters }) {
  const today = businessToday();
  const m0 = monthStart(today);
  const l0 = addMonths(m0.slice(0, 7), -1) + "-01";
  const l1 = addDays(m0, -1);
  const set = (a, b) => setFilters({ ...filters, from_date: a, to_date: b });
  return (
    <div className="pw-fl" style={{ flexWrap: "wrap", gap: 8 }} data-testid="enq-period">
      <span className="sub">Enquiry period</span>
      <button className="pw-fbtn" onClick={() => set(null, null)} data-testid="enq-period-all">
        All
      </button>
      <button className="pw-fbtn" onClick={() => set(m0, today)} data-testid="enq-period-month">
        This month
      </button>
      <button className="pw-fbtn" onClick={() => set(l0, l1)} data-testid="enq-period-last">
        Last month
      </button>
      <span className="enq-date">
        <DateInput
          value={filters.from_date || ""}
          max={filters.to_date || today}
          onChange={(e) => set(e.target.value || null, filters.to_date)}
          data-testid="enq-period-from"
        />
      </span>
      <span className="enq-date">
        <DateInput
          value={filters.to_date || ""}
          max={today}
          onChange={(e) => set(filters.from_date, e.target.value || null)}
          data-testid="enq-period-to"
        />
      </span>
    </div>
  );
}
