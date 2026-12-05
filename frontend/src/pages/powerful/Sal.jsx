import { useNavigate } from "react-router-dom";
import { grouped, hbars, inr, legend, line, stackedBars } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

// A6 SAL-1…5 Powerful Sales & Bookings · Rose & gold
const tabs = (...t) => t.map((x) => [x.toLowerCase().replace(/[^a-z]+/g, "_"), x]);
export const SAL1_TABS = tabs("Overview", "Monthly", "Register", "Agreements", "Insights");
export const SAL2_TABS = tabs("Overview", "Monthly", "By project & type", "Velocity", "Table");
export const SAL3_TABS = tabs(
  "Overview",
  "Discounts",
  "By reason & person",
  "Price changes",
  "Table",
);
export const SAL3_TABS_AO = tabs("Price changes");
export const SAL4_TABS = tabs("Overview", "People", "Conversion", "Collections", "Table");
export const SAL5_TABS = tabs("Overview", "At risk", "Watch", "Healthy", "Table");

const ROSE = "#a3304f";
const DEEP = "#5c1a2e";
const GOLD = "#c9a24a";
const RED = "#a8322a";
const AMBER = "#b7791f";
const GREEN = "#2f7a4f";
const n = (v) => (v == null ? "—" : Number(v).toLocaleString("en-IN"));
const num = (k, l, suf = "") => ({ k, l, r: true, f: (v) => (v == null ? "—" : `${n(v)}${suf}`) });
const money = (k, l) => ({ k, l, r: true, f: (v) => (v == null ? "—" : inr(v || 0, 2)) });
const txt = (k, l) => ({ k, l });
const BK = [txt("booking_number", "Booking"), txt("customer_name", "Customer")];
const toBooking = (x) => `/bookings/${x.booking_id}`;

function Table({ rows, cols, testid, link = toBooking }) {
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
const has = (r, k) => r.totals[k] !== undefined;

function Monthly({ rows, testid, title }) {
  const lab = rows.map((m) => m.month.slice(2));
  return (
    <Panel title={title} sub="Bars: bookings · line: ₹">
      <Html
        testid={testid}
        html={
          grouped(lab, [{ label: "Bookings", color: ROSE, values: rows.map((m) => m.units) }], {
            w: 720,
          }) +
          line(lab, [{ label: "₹", color: GOLD, values: rows.map((m) => m.value) }], {
            fmt: (v) => inr(v, 0),
            w: 720,
          }) +
          legend([
            ["Bookings", ROSE],
            ["₹", GOLD],
          ])
        }
      />
    </Panel>
  );
}

const REG_COLS = (p5) => [
  ...BK,
  txt("booking_date", "Booked"),
  txt("project", "Project"),
  txt("flat", "Flat"),
  txt("flat_type", "Type"),
  money("value", p5 ? "₹ booked" : "Agreement value (Account share)"),
  ...(p5 ? [money("list_value", "List value"), money("discount", "Discount")] : []),
  txt("agreement_state", "Agreement"),
  txt("booking_status", "Status"),
  txt("sales_person", "Sales person"),
];

export function Sal1({ tab, r, onDrill }) {
  const t = r.totals;
  const p5 = has(r, "list_value");
  if (tab === "monthly")
    return <Monthly rows={r.monthly} testid="sal1-monthly" title="Bookings per month" />;
  if (tab === "register")
    return (
      <Panel title="Booking register" sub="Every booking; a row opens it">
        <Table testid="sal1-register" rows={r.register} cols={REG_COLS(p5)} />
      </Panel>
    );
  if (tab === "agreements")
    return (
      <Panel
        title="Agreements pending"
        sub={
          t.avg_days_to_sign == null ? "" : `Signed ones took ${t.avg_days_to_sign} days on average`
        }
      >
        {r.pending.length ? (
          <Table
            testid="sal1-pending"
            rows={r.pending}
            cols={[
              ...BK,
              txt("booking_date", "Booked"),
              num("days_pending", "Days pending"),
              txt("sales_person", "Sales person"),
            ]}
          />
        ) : (
          <p className="sub" data-testid="sal1-all-signed">
            Every live booking has its agreement signed.
          </p>
        )}
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={pick(
          onDrill,
          (id) =>
            ({ bookings: "Bookings", cancelled: "Cancelled", pending: "Agreement pending" })[id] ||
            id,
        )}
        list={[
          { id: "bookings", l: "Bookings", v: n(t.bookings), s: `${n(t.this_month)} this month` },
          { id: "bookings", l: p5 ? "₹ booked" : "₹ booked (Agreement value)", v: inr(t.booked) },
          { id: "bookings", l: "Average ticket", v: inr(t.avg_ticket) },
          {
            id: "pending",
            l: "Agreement signed %",
            v: `${t.signed_pct} %`,
            s: `${n(t.pending)} pending`,
          },
          { id: "cancelled", l: "Cancelled", v: n(t.cancelled) },
        ]}
      />
      <Monthly rows={r.monthly} testid="sal1-hero" title="Monthly bookings" />
    </>
  );
}

export function Sal2({ tab, r, onDrill }) {
  const t = r.totals;
  const p5 = has(r, "avg_rate");
  if (tab === "monthly")
    return <Monthly rows={r.trend} testid="sal2-trend" title="Last 12 months" />;
  if (tab === "by_project_type")
    return (
      <Panel title="By project and flat type">
        <Table
          testid="sal2-by"
          link={null}
          rows={r.by_project_type}
          cols={[
            txt("project", "Project"),
            txt("flat_type", "Type"),
            num("bookings", "Units"),
            money("value", "₹"),
            num("area", "Area sq ft"),
            ...(p5 ? [money("avg_rate", "Average rate")] : []),
          ]}
        />
      </Panel>
    );
  if (tab === "velocity")
    return r.velocity ? (
      <Panel
        title="Velocity per tower"
        sub="Units per month = last 6 months ÷ 6 (the classic rule)"
      >
        <Html
          testid="sal2-velocity-bars"
          html={hbars(
            r.velocity.map((v) => [`${v.project} · ${v.tower}`, v.months_left || 0]),
            ROSE,
            { fmt: (v) => `${v} months`, L: 200 },
          )}
        />
        <Table
          testid="sal2-velocity"
          link={null}
          rows={r.velocity}
          cols={[
            txt("project", "Project"),
            txt("tower", "Tower"),
            num("flats", "Flats"),
            num("unsold", "Unsold"),
            num("m3", "Last 3 m"),
            num("m6", "Last 6 m"),
            num("m12", "Last 12 m"),
            num("per_month", "Per month"),
            num("months_left", "Months left"),
          ]}
        />
      </Panel>
    ) : (
      <p className="sub" data-testid="sal2-velocity-hidden">
        Velocity needs the inventory report permission.
      </p>
    );
  if (tab === "table")
    return (
      <Panel title="Month × project × type (the classic sales-summary grain)">
        <Table
          testid="sal2-table"
          link={null}
          rows={r.summary}
          cols={[
            txt("month", "Month"),
            txt("project", "Project"),
            txt("flat_type", "Type"),
            num("bookings", "Units"),
            money("value", "₹"),
            num("area", "Area sq ft"),
            ...(p5 ? [money("avg_rate", "Average rate")] : []),
          ]}
        />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={pick(onDrill, () => "Booked this month")}
        list={[
          { id: "month", l: "Units this month", v: n(t.units_month) },
          { id: "month", l: "₹ this month", v: inr(t.value_month) },
          { id: "per", l: "Units per month", v: n(t.per_month), s: "last 6 months ÷ 6" },
          {
            id: "left",
            l: "Months of stock left",
            v: n(t.months_left),
            s: `${n(t.unsold)} unsold`,
          },
          ...(p5 ? [{ id: "rate", l: "Average rate", v: `${inr(t.avg_rate, 0)}/sq ft` }] : []),
        ]}
      />
      <Monthly rows={r.trend} testid="sal2-hero" title="12-month trend" />
    </>
  );
}

function PriceChanges({ r }) {
  return (
    <Panel
      title="Price changes"
      sub="Rate cards in activation order, change vs the card before (per flat type)"
    >
      {r.price_changes.map((c) => (
        <div key={c.id} className="pw-rc" data-testid={`sal3-card-${c.id}`}>
          <p>
            <b>{c.project}</b> · {c.name} · activated {c.activated_on}
            {c.applied_on
              ? ` · applied ${c.applied_on} to ${n(c.applied_count)} flats`
              : " · not applied"}{" "}
            · {c.status}
          </p>
          <Table
            testid={`sal3-rates-${c.id}`}
            link={null}
            rows={c.rates}
            cols={[
              txt("flat_type", "Type"),
              { k: "rate", l: "Rate / sq ft", r: true, f: (v) => (v == null ? "—" : `₹${n(v)}`) },
              {
                k: "change",
                l: "Change",
                r: true,
                f: (v) => (v == null ? "first card" : `${v > 0 ? "+" : ""}₹${n(v)}`),
              },
              {
                k: "change_pct",
                l: "Change %",
                r: true,
                f: (v) => (v == null ? "—" : `${v > 0 ? "+" : ""}${v} %`),
              },
            ]}
          />
        </div>
      ))}
    </Panel>
  );
}

const DISC_COLS = [
  ...BK,
  txt("booking_date", "Booked"),
  txt("sales_person", "Sales person"),
  money("list", "List"),
  money("agreed", "Agreed"),
  money("discount", "Discount"),
  num("pct", "Discount %", " %"),
  txt("reason", "Reason"),
  txt("recorded_by", "Recorded by"),
  txt("later_changes", "Later changes"),
];

export function Sal3({ tab, r, onDrill }) {
  const t = r.totals;
  if (!r.discounts || tab === "price_changes") return <PriceChanges r={r} />;
  if (tab === "discounts")
    return (
      <Panel title="Discounts" sub="List − agreed; recorded by the person who entered it">
        <Table
          testid="sal3-discounts"
          rows={r.discounts.filter((x) => x.discount > 0)}
          cols={DISC_COLS}
        />
      </Panel>
    );
  if (tab === "by_reason_person") {
    const part = (by) => r.groups.filter((g) => g.by === by);
    return (
      <>
        {["Reason", "Sales person"].map((by) => (
          <Panel key={by} title={`Discount by ${by.toLowerCase()}`}>
            <Html
              testid={`sal3-by-${by === "Reason" ? "reason" : "person"}`}
              html={hbars(
                part(by).map((g) => [g.group, g.discount]),
                ROSE,
                { fmt: (v) => inr(v), L: 190 },
              )}
            />
          </Panel>
        ))}
      </>
    );
  }
  if (tab === "table")
    return (
      <Panel title="Discount register">
        <Table testid="sal3-table" rows={r.discounts} cols={DISC_COLS} />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={pick(onDrill, () => "Bookings with a discount")}
        list={[
          { id: "discount", l: "Discount ₹", v: inr(t.discount) },
          { id: "discount", l: "Average discount %", v: `${t.avg_pct} %` },
          {
            id: "discount",
            l: "Bookings with discount",
            v: n(t.with_discount),
            s: `of ${n(t.bookings)}`,
          },
          { id: "changes", l: "Rate-card changes", v: n(t.rate_changes), s: `${n(t.cards)} cards` },
        ]}
      />
      <Insights r={r} />
    </>
  );
}

const PEOPLE = (p5) => [
  txt("sales_person", "Sales person"),
  num("bookings", "Bookings"),
  money("booked", p5 ? "₹ booked" : "Agreement value (Account share)"),
  ...(p5 ? [num("avg_discount_pct", "Avg discount %", " %")] : []),
  num("cancelled", "Cancelled"),
  num("leads", "Leads"),
  num("conv_pct", "Leads → booked %", " %"),
  money("received", p5 ? "Received ₹" : "Received ₹ (Account)"),
];

export function Sal4({ tab, r, onDrill }) {
  const t = r.totals;
  const p = r.people;
  const p5 = p.some((x) => x.avg_discount_pct !== undefined);
  const names = p.map((x) => x.sales_person);
  if (tab === "people")
    return (
      <Panel title="Bookings and ₹ booked per person">
        <Html
          testid="sal4-people"
          html={hbars(
            p.map((x) => [x.sales_person, x.booked]),
            ROSE,
            { fmt: (v) => inr(v), L: 170 },
          )}
        />
      </Panel>
    );
  if (tab === "conversion")
    return (
      <Panel title="Leads → booked per person" sub="From the ENQ-5 team pipeline">
        <Html
          testid="sal4-conv"
          html={
            stackedBars(
              names,
              [
                { label: "Booked", color: ROSE, values: p.map((x) => x.leads_booked) },
                {
                  label: "Not booked",
                  color: GOLD,
                  values: p.map((x) => x.leads - x.leads_booked),
                },
              ],
              { fmt: n, top: true },
            ) +
            legend([
              ["Booked", ROSE],
              ["Not booked", GOLD],
            ])
          }
        />
      </Panel>
    );
  if (tab === "collections")
    return (
      <Panel
        title="Received on their bookings"
        sub={p5 ? "Cleared receipts in the period" : "Account share"}
      >
        <Html
          testid="sal4-coll"
          html={hbars(
            p.map((x) => [x.sales_person, x.received]),
            DEEP,
            { fmt: (v) => inr(v), L: 170 },
          )}
        />
      </Panel>
    );
  if (tab === "table")
    return (
      <Panel title="Sales team">
        <Table testid="sal4-table" link={null} rows={p} cols={PEOPLE(p5)} />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={pick(onDrill, () => "People")}
        list={[
          { id: "people", l: "Top seller", v: t.top },
          { id: "people", l: "Bookings", v: n(t.bookings), s: `${n(t.cancelled)} cancelled` },
          { id: "people", l: p5 ? "₹ booked" : "₹ booked (Agreement value)", v: inr(t.booked) },
          { id: "people", l: "Leads → booked %", v: `${t.conv_pct} %` },
          { id: "people", l: "Received ₹", v: inr(t.received) },
        ]}
      />
      <Insights r={r} />
    </>
  );
}

const HEALTH_COLS = [
  ...BK,
  txt("project", "Project"),
  txt("flat", "Flat"),
  txt("health", "Health"),
  txt("why", "Why"),
  num("days_overdue", "Days overdue"),
  txt("agreement_state", "Agreement"),
  txt("kyc", "KYC"),
];

export function Sal5({ tab, r, onDrill }) {
  const t = r.totals;
  const band = { at_risk: "At risk", watch: "Watch", healthy: "Healthy" }[tab];
  if (band)
    return (
      <Panel title={band} sub="A row opens the booking">
        <Table
          testid={`sal5-${tab}`}
          rows={r.rows.filter((x) => x.health === band)}
          cols={HEALTH_COLS}
        />
      </Panel>
    );
  if (tab === "table")
    return (
      <Panel title="Every live booking">
        <Table testid="sal5-table" rows={r.rows} cols={HEALTH_COLS} />
      </Panel>
    );
  const lab = r.bands.map((b) => `${b.project} · ${b.tower}`);
  return (
    <>
      <Cubes
        onPick={pick(
          onDrill,
          (id) => ({ healthy: "Healthy", watch: "Watch", at_risk: "At risk" })[id] || id,
        )}
        list={[
          { id: "healthy", l: "Healthy", v: n(t.healthy) },
          { id: "watch", l: "Watch", v: n(t.watch) },
          { id: "at_risk", l: "At risk", v: n(t.at_risk) },
          { id: "agreement_pending", l: "Agreement pending", v: n(t.agreement_pending) },
          { id: "kyc_incomplete", l: "KYC incomplete", v: n(t.kyc_incomplete) },
        ]}
      />
      <Panel title="Health per tower">
        <Html
          testid="sal5-bands"
          html={
            stackedBars(
              lab,
              [
                { label: "Healthy", color: GREEN, values: r.bands.map((b) => b.Healthy) },
                { label: "Watch", color: AMBER, values: r.bands.map((b) => b.Watch) },
                { label: "At risk", color: RED, values: r.bands.map((b) => b["At risk"]) },
              ],
              { fmt: n, top: true },
            ) +
            legend([
              ["Healthy", GREEN],
              ["Watch", AMBER],
              ["At risk", RED],
            ])
          }
        />
      </Panel>
      <Insights r={r} />
    </>
  );
}
