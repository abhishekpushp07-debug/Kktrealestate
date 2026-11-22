import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { inr, inrShort } from "@/lib/format";
import { Drill } from "@/components/universal/Drill";

export const PAL = ["#14213D", "#B8954A", "#1F6F5C", "#D9C08A", "#8A7A55", "#5B6B8C", "#B03A2E"];
const STATUS = {
  Available: "#1F6F5C",
  Booked: "#14213D",
  Hold: "#D9A13B",
  Family: "#B8954A",
  "Landowner / blocked": "#8A7A55",
};
// JRN-282: one money scale for the whole view (set by the page before its sections render)
let SCALE = null;
export const setScale = (s) => {
  SCALE = s || null;
};
const UNIT = { cr: [1e9, "Cr"], l: [1e7, "L"] };
const scaled = (p) =>
  `${p < 0 ? "-" : ""}₹${(Math.abs(p) / UNIT[SCALE][0]).toLocaleString("en-IN", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })} ${UNIT[SCALE][1]}`;
export const rs = (p) => (UNIT[SCALE] ? scaled(p || 0) : inr((p || 0) / 100));
const short = (p) =>
  UNIT[SCALE] ? scaled(p || 0) : SCALE === "exact" ? rs(p) : inrShort((p || 0) / 100);

function Change({ k }) {
  if (k.prev == null) return null;
  const up = k.change > 0;
  const amt =
    k.kind === "money" ? short(Math.abs(k.change)) : Math.abs(k.change).toLocaleString("en-IN");
  return (
    <span
      className={`u-chg ${up ? "u-chg-up" : k.change < 0 ? "u-chg-down" : ""}`}
      title={`Compared with ${k.vs}`}
      data-testid={`u-kpi-chg-${k.key}`}
    >
      {up ? "▲" : k.change < 0 ? "▼" : "="} {amt} ({Math.abs(k.change_pct)} %) vs {k.vs}
    </span>
  );
}
const mon = (ym) =>
  ym?.length === 7
    ? new Date(`${ym}-01T00:00:00`).toLocaleString("en-IN", { month: "short", year: "numeric" })
    : ym;

export function Card({ id, title, children, extra }) {
  return (
    <section className="u-card" data-testid={`u-section-${id}`}>
      <h3>
        <span className="u-gem" />
        <span className="flex-1">{title}</span>
        {extra}
      </h3>
      {children}
    </section>
  );
}

export function Insights({ items, id }) {
  if (!items?.length) return null;
  return (
    <ul className="u-ins mb-4 text-sm" data-testid={`u-insights-${id}`}>
      {items.map((s) => (
        <li key={s}>{s}</li>
      ))}
    </ul>
  );
}

export function Kpis({ kpis, f }) {
  const [open, setOpen] = useState(null);
  return (
    <div className="u-kpis" data-testid="u-kpis">
      {kpis.map((k, i) => {
        const body = (
          <>
            <small>{k.label}</small>
            <b className={i === 0 ? "u-sparkle" : ""}>
              {k.kind === "money" ? short(k.value) : k.value.toLocaleString("en-IN")}
            </b>
            {k.sub && <em>{k.sub}</em>}
            <Change k={k} />
          </>
        );
        return k.kind === "money" ? (
          <button
            type="button"
            className="u-kpi u-kpi-link"
            key={k.key}
            title="Open the rows behind this figure"
            onClick={() => setOpen(k.key)}
            data-testid={`u-kpi-${k.key}`}
          >
            {body}
          </button>
        ) : (
          <div className="u-kpi" key={k.key} data-testid={`u-kpi-${k.key}`}>
            {body}
          </div>
        );
      })}
      <Drill kpi={open} f={f} onClose={() => setOpen(null)} />
    </div>
  );
}

export function Table({ head, rows, money = [], total, id, links, sticky }) {
  return (
    <div className="max-h-[460px] overflow-auto">
      <table className={`u-table ${sticky ? "u-sticky2" : ""}`} data-testid={`u-table-${id}`}>
        <thead>
          <tr>
            {head.map((h) => (
              <th key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={`${links?.[i] || ""}|${r.join("|")}`}>
              {r.map((v, j) => (
                <td key={head[j]} className={j < 2 ? "l" : ""}>
                  {j === 0 && links?.[i] ? (
                    <Link to={links[i]} className="underline decoration-dotted">
                      {v}
                    </Link>
                  ) : money.includes(j) ? (
                    rs(v)
                  ) : (
                    (v ?? "—")
                  )}
                </td>
              ))}
            </tr>
          ))}
          {total && (
            <tr className="tot">
              {total.map((v, j) => (
                <td key={head[j]}>{money.includes(j) ? rs(v) : v}</td>
              ))}
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

const CH = [
  "Booking",
  "Customer",
  "Flat",
  "Deal value",
  "Bills raised",
  "Received",
  "Balance due",
  "Advance",
  "Days",
];
export const custRow = (r) => [
  r.booking_number,
  r.customer_name,
  `${r.tower} ${r.flat}`,
  r.total_deal_value,
  r.bills_raised,
  (r.cash_received || 0) + (r.account_received || 0),
  r.total_due,
  r.advance_total,
  r.days_overdue || 0,
];
const BAND = [
  ["band_90p", "90+ days"],
  ["band_61_90", "61–90 days"],
  ["band_31_60", "31–60 days"],
  ["band_0_30", "0–30 days"],
];
const band = (r) => (BAND.find(([k]) => (r[k] || 0) > 0) || [null, "—"])[1];
const DH = [
  "Booking",
  "Customer",
  "Phone",
  "Flat",
  "Band",
  "Last payment",
  "Next due",
  "Bills raised",
  "Received P5",
  "Received Account",
  "Balance due",
  "Due P5",
  "Due Account",
  "Days",
];
/** JRN-292: the dues list on screen — who to call, how late, and the P5 / Account split. */
export function DuesTable({ rows, id }) {
  return (
    <Table
      id={id}
      head={DH}
      sticky
      rows={rows.map((r) => [
        r.booking_number,
        r.customer_name,
        r.phone,
        `${r.tower} ${r.flat}`,
        band(r),
        r.last_payment,
        r.next_due_date,
        r.bills_raised,
        r.cash_received,
        r.account_received,
        r.total_due,
        r.cash_dues,
        r.account_dues,
        r.days_overdue || 0,
      ])}
      money={[7, 8, 9, 10, 11, 12]}
      links={rows.map((r) => `/bookings/${r.booking_id}`)}
    />
  );
}

const CSH = [
  "Project",
  "Tower",
  "Flats",
  "Sold",
  "Left",
  "Area sold (sq ft)",
  "Progress %",
  "Deal value",
  "Bills raised",
  "Received P5",
  "Received Account",
  "Received Home loan",
  "Received",
  "Balance due",
  "Refunds owed",
];
const csRow = (t) => [
  t.project,
  t.tower,
  t.flats,
  (t.sold_regular || 0) + (t.sold_family || 0),
  t.remaining,
  (t.area_sqft || 0).toLocaleString("en-IN"),
  t.progress_pct == null ? "—" : `${t.progress_pct} %`,
  t.total_deal_value,
  t.bills_raised,
  t.cash_received,
  t.account_self,
  t.home_loan,
  t.received,
  t.total_due,
  t.refunds_owed || 0,
];
/** JRN-290: the company summary tower table with area, progress, the three receipt lanes and refunds owed. */
export function CsTowerTable({ x }) {
  const tot = x.rows.reduce((a, t) => a + (t.refunds_owed || 0), 0);
  return (
    <Table
      id="cs-towers"
      head={CSH}
      sticky
      rows={x.rows.map(csRow)}
      money={[7, 8, 9, 10, 11, 12, 13, 14]}
      total={csRow({
        ...x.total,
        project: "Total",
        tower: "",
        progress_pct: null,
        refunds_owed: tot,
      })}
    />
  );
}

export function CustTable({ rows, id }) {
  return (
    <Table
      id={id}
      head={CH}
      rows={rows.map(custRow)}
      money={[3, 4, 5, 6, 7]}
      links={rows.map((r) => `/bookings/${r.booking_id}`)}
    />
  );
}

function Donut({ data, k, v }) {
  return (
    <ResponsiveContainer width="100%" height={230}>
      <PieChart>
        <Pie
          data={data}
          dataKey={v}
          nameKey={k}
          innerRadius={58}
          outerRadius={92}
          paddingAngle={1.5}
        >
          {data.map((d, i) => (
            <Cell key={d[k]} fill={STATUS[d[k]] || PAL[i % PAL.length]} stroke="var(--u-card)" />
          ))}
        </Pie>
        <Tooltip />
        <Legend iconType="diamond" wrapperStyle={{ fontSize: 12 }} />
      </PieChart>
    </ResponsiveContainer>
  );
}

function Stacked({ data, x, keys, fmt = short }) {
  return (
    <ResponsiveContainer width="100%" height={250}>
      <BarChart data={data} margin={{ left: 12 }}>
        <XAxis dataKey={x} tick={{ fontSize: 11 }} tickFormatter={mon} />
        <YAxis tick={{ fontSize: 11 }} tickFormatter={fmt} width={70} />
        <Tooltip formatter={(v) => rs(v)} labelFormatter={mon} />
        {keys.length > 1 && <Legend iconType="diamond" wrapperStyle={{ fontSize: 12 }} />}
        {keys.map((k, i) => (
          <Bar
            key={k}
            dataKey={k}
            stackId="a"
            fill={PAL[i % PAL.length]}
            radius={i === keys.length - 1 ? [3, 3, 0, 0] : 0}
          />
        ))}
      </BarChart>
    </ResponsiveContainer>
  );
}

function Heat({ rows }) {
  const bands = ["0–30 days", "31–60 days", "61–90 days", "90+ days"];
  const max = Math.max(1, ...rows.flatMap((r) => bands.map((b) => r[b])));
  return (
    <table className="u-table" data-testid="u-heat">
      <thead>
        <tr>
          <th>Tower</th>
          {bands.map((b) => (
            <th key={b}>{b}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.tower}>
            <td>{r.tower}</td>
            {bands.map((b, i) => (
              <td
                key={b}
                style={{
                  background: r[b]
                    ? `rgba(${i > 1 ? "176,58,46" : "184,149,74"},${0.12 + (0.6 * r[b]) / max})`
                    : undefined,
                }}
              >
                {r[b] ? short(r[b]) : "—"}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function StackGrid({ grid }) {
  const [t, setT] = useState(0);
  const g = grid[t];
  if (!g) return null;
  return (
    <div data-testid="u-stack-grid">
      <div className="mb-3 flex flex-wrap gap-2">
        {grid.map((x, i) => (
          <button
            key={x.tower}
            type="button"
            className="u-chip"
            data-on={i === t}
            onClick={() => setT(i)}
            data-testid={`u-grid-tower-${i}`}
          >
            {x.tower}
          </button>
        ))}
      </div>
      <div className="u-grid">
        {g.flats.map((f) => (
          <span
            key={f.flat}
            className="u-flat"
            style={{ background: STATUS[f.status] || "#999" }}
            title={`${f.flat} · ${f.status}`}
          >
            {f.flat}
          </span>
        ))}
      </div>
    </div>
  );
}

const T_HEAD = [
  "Project",
  "Tower",
  "Flats",
  "Regular",
  "Family",
  "Left",
  "Deal value",
  "Bills raised",
  "Received",
  "Balance due",
  "Advance",
];
export const towerRow = (t) => [
  t.project,
  t.tower,
  t.flats,
  t.sold_regular,
  t.sold_family,
  t.remaining,
  t.total_deal_value,
  t.bills_raised,
  t.received,
  t.total_due,
  t.advance_total,
];
export function TowerTable({ x }) {
  return (
    <>
      <Table
        id="towers"
        head={T_HEAD}
        rows={x.rows.map(towerRow)}
        money={[6, 7, 8, 9, 10]}
        total={towerRow(x.total)}
      />
      {x.collapsed && <p className="mt-2 text-xs text-[var(--u-muted)]">{x.collapsed}</p>}
    </>
  );
}

export function LinesTable({ lines }) {
  return (
    <Table
      id="lines"
      head={["", "Bookings", "Deal value", "Bills raised", "Received", "Balance due", "Advance"]}
      rows={Object.entries(lines).map(([k, v]) => [
        k,
        v.units,
        v.total_deal_value,
        v.bills_raised,
        v.received,
        v.total_due,
        v.advance_total,
      ])}
      money={[2, 3, 4, 5, 6]}
    />
  );
}

export function Section({ k, x, label, f }) {
  switch (k) {
    case "exec":
      return (
        <Card id={k} title={label}>
          <Insights items={x.insights} id={k} />
          <Kpis kpis={x.kpis} f={f} />
          <div className="mt-4">
            <LinesTable lines={x.lines} />
          </div>
        </Card>
      );
    case "money":
      return (
        <Card id={k} title={label} extra={<b className="u-sparkle tabular">{short(x.total)}</b>}>
          <Insights items={x.insights} id={k} />
          <div className="grid gap-6 lg:grid-cols-2">
            <Stacked data={x.waterfall} x="step" keys={["value"]} />
            <Donut data={x.sources.filter((s) => s.value > 0)} k="source" v="value" />
          </div>
        </Card>
      );
    case "loan":
      return (
        <Card id={k} title={label}>
          <Table
            id="loans"
            head={["Bank", "Account", "Sanction", "Rate %"]}
            rows={x.loans.map((l) => [l.bank, l.account_no, l.sanction, l.rate])}
            money={[2]}
          />
          <div className="mt-3">
            <Table
              id="disb"
              head={["Date", "Tower", "Amount"]}
              rows={x.disbursements.map((d) => [d.date, d.tower, d.amount])}
              money={[2]}
            />
          </div>
        </Card>
      );
    case "inventory":
      return (
        <Card
          id={k}
          title={label}
          extra={<span className="text-xs">unsold {short(x.unsold_value)}</span>}
        >
          <div className="grid gap-6 lg:grid-cols-2">
            <Donut data={x.donut} k="status" v="count" />
            <Table
              id="bhk"
              head={["Type", "Flats", "Sold"]}
              rows={x.bhk.map((b) => [b.type, b.flats, b.sold])}
            />
          </div>
          <p className="my-3 text-sm">
            Area sold {x.area_sold.toLocaleString("en-IN")} sq ft · realised {rs(x.rate_per_sqft)}{" "}
            per sq ft
          </p>
          <StackGrid grid={x.grid} />
        </Card>
      );
    case "collections":
      return (
        <Card id={k} title={label}>
          <Stacked
            data={x.months.slice(-12)}
            x="month"
            keys={["P5 mode", "Account", "Home loan"]}
          />
          <Table
            id="methods"
            head={["Method", "Receipts", "Amount"]}
            rows={x.methods.map((m) => [m.method, m.count, m.amount])}
            money={[2]}
          />
        </Card>
      );
    case "dues":
      return (
        <Card id={k} title={label}>
          <Heat rows={x.heat} />
          <p className="mb-2 mt-5 text-sm font-semibold">Top 20 balances due</p>
          <CustTable rows={x.top} id="top-dues" />
        </Card>
      );
    case "advances":
      return (
        <Card id={k} title={label}>
          <CustTable rows={x.advances.slice(0, 100)} id="advances" />
          <p className="mb-2 mt-5 text-sm font-semibold">Refunds owed</p>
          <Table
            id="refunds"
            head={["Booking", "Customer", "Owed"]}
            rows={x.refunds.map((r) => [r.booking_number, r.customer_name, r.owed])}
            money={[2]}
          />
        </Card>
      );
    case "towers":
      return (
        <Card id={k} title={label}>
          <TowerTable x={x} />
        </Card>
      );
    case "customers":
      return (
        <Card id={k} title={label}>
          <LinesTable lines={x.lines} />
          <p className="mb-2 mt-5 text-sm font-semibold">Regular customers · {x.regular.length}</p>
          <CustTable rows={x.regular} id="regular" />
          {x.family.length > 0 && (
            <>
              <p className="mb-2 mt-5 text-sm font-semibold">Family · {x.family.length}</p>
              <CustTable rows={x.family} id="family" />
            </>
          )}
        </Card>
      );
    case "definitions":
      return (
        <Card id={k} title={label}>
          <dl className="grid gap-2 text-sm md:grid-cols-2">
            {x.items.map(([a, d]) => (
              <div key={a}>
                <dt className="font-semibold">{a}</dt>
                <dd className="text-[var(--u-muted)]">{d}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-3 text-xs text-[var(--u-muted)]">
            Not offered yet: {x.not_offered.join(", ")}.
          </p>
        </Card>
      );
    default:
      return null;
  }
}
