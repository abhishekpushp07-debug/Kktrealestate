import { useState } from "react";
import { donut, exact, inr, legend, stackedBars } from "@/lib/pwcharts";
import { addDays, businessToday } from "@/lib/businessDay";
import { DateInput } from "@/components/common/DateInput";
import { Cubes, Html, Panel, Seg, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

export const FIN2_TABS = [
  ["overview", "Overview"],
  ["daybook", "Day book"],
  ["bankwise", "Bank-wise"],
  ["cheques", "Cheques"],
  ["modes", "Modes"],
];
const MODE_COLORS = ["#0f5c3d", "#1d3557", "#c8733a", "#8a63d2", "#2fa865", "#d9b45a", "#a83a5e"];
const CUBE_DRILL = {
  collected: { by: "flow", id: "collected", title: "Every receipt collected in the period" },
  "vs-last": { by: "flow", id: "prev", title: "Receipts collected in the last period" },
  receipts: { by: "flow", id: "collected", title: "Receipts in the period" },
  avg: { by: "flow", id: "collected", title: "Receipts behind the average" },
  "in-hand": { by: "kind", id: "In hand", title: "Cheques in hand" },
  loan: { by: "mode", id: "LOAN_DISBURSEMENT", title: "Home-loan money" },
};
const money = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });

function presets() {
  const t = businessToday(),
    [y, m] = t.split("-").map(Number);
  const first = (yy, mm) => `${yy}-${String(mm).padStart(2, "0")}-01`;
  const lastOf = (yy, mm) => addDays(mm === 12 ? `${yy + 1}-01-01` : first(yy, mm + 1), -1);
  const pm = m === 1 ? [y - 1, 12] : [y, m - 1];
  const fy = m >= 4 ? y : y - 1;
  return {
    month: [first(y, m), t],
    last: [first(...pm), lastOf(...pm)],
    q3: [first(...(m > 2 ? [y, m - 2] : [y - 1, m + 10])), t],
    fy: [`${fy}-04-01`, t],
  };
}

// presets + a Custom From / To range on the shared date picker (REQ-747)
export function Period({ r, setFilters, filters }) {
  const P = presets();
  const preset = Object.keys(P).find((k) => P[k][0] === r.from_date && P[k][1] === r.to_date);
  const [custom, setCustom] = useState(!preset);
  const on = custom ? "custom" : preset || "custom";
  const pick = (k) => {
    if (k === "custom") return setCustom(true);
    setCustom(false);
    setFilters({ ...filters, from_date: P[k][0], to_date: P[k][1] });
  };
  const today = businessToday();
  return (
    <div className="pw-period" data-testid="pw-period">
      <Seg
        name="period"
        on={on}
        onPick={pick}
        opts={[
          ["month", "This month"],
          ["last", "Last month"],
          ["q3", "Last 3 months"],
          ["fy", "This FY"],
          ["custom", "Custom"],
        ]}
      />
      {on === "custom" ? (
        <div className="pw-range" data-testid="pw-range">
          <label>
            From
            <DateInput
              value={r.from_date}
              max={r.to_date}
              required
              onChange={(e) =>
                e.target.value &&
                setFilters({ ...filters, from_date: e.target.value, to_date: r.to_date })
              }
              data-testid="pw-range-from"
            />
          </label>
          <label>
            To
            <DateInput
              value={r.to_date}
              max={today}
              required
              onChange={(e) =>
                e.target.value &&
                setFilters({
                  ...filters,
                  to_date: e.target.value,
                  from_date: r.from_date > e.target.value ? e.target.value : r.from_date,
                })
              }
              data-testid="pw-range-to"
            />
          </label>
        </div>
      ) : (
        <span className="sub" data-testid="pw-period-label">
          {r.from_date} → {r.to_date}
        </span>
      )}
    </div>
  );
}

function bucket(day, g) {
  if (g === "day") return day.slice(5);
  if (g === "month") return day.slice(0, 7);
  const dow = new Date(`${day}T00:00:00Z`).getUTCDay();
  return "wk " + addDays(day, -((dow + 6) % 7)).slice(5);
}

function Overview({ r, onDrill }) {
  const t = r.totals;
  const [g, setG] = useState(r.days.length > 45 ? "month" : r.days.length > 14 ? "week" : "day");
  const modes = r.modes.map((m, i) => ({ ...m, color: MODE_COLORS[i % MODE_COLORS.length] }));
  const cats = [...new Set(r.series.map((s) => bucket(s.day, g)))];
  const series = modes.map((m) => ({
    label: m.mode,
    color: m.color,
    values: cats.map((c) =>
      r.series
        .filter((s) => bucket(s.day, g) === c)
        .reduce((a, s) => a + Math.max(s[m.mode_code] || 0, 0), 0),
    ),
  }));
  const ch = t.collected - t.prev;
  return (
    <>
      <Cubes
        onPick={(id) => onDrill(CUBE_DRILL[id])}
        list={[
          {
            id: "collected",
            l: "Collected",
            v: inr(t.collected),
            cls: "pos",
            s: `${r.from_date} → ${r.to_date}`,
          },
          {
            id: "vs-last",
            l: "Last period",
            v: inr(t.prev),
            s: `${r.prev_period[0]} → ${r.prev_period[1]}`,
            d: {
              dir: ch > 0 ? "up" : ch < 0 ? "dn" : "eq",
              text: `${ch >= 0 ? "▲" : "▼"} ${inr(Math.abs(ch))}`,
            },
          },
          { id: "receipts", l: "Receipts", v: String(t.receipts), s: "cleared in the period" },
          { id: "avg", l: "Average receipt", v: inr(t.avg) },
          {
            id: "in-hand",
            l: "Cheques in hand",
            v: inr(t.in_hand),
            s: `${t.in_hand_n} not yet cleared`,
          },
          { id: "loan", l: "Home-loan money", v: inr(t.loan) },
        ]}
      />
      <Panel
        title="Money in, by mode"
        sub="Tap a bar's day in the Day book for its receipts"
        testid="pw-hero-fin2"
      >
        <Seg
          name="grain"
          on={g}
          onPick={setG}
          opts={[
            ["day", "Day"],
            ["week", "Week"],
            ["month", "Month"],
          ]}
        />
        {cats.length ? (
          <Html
            html={
              stackedBars(cats, series, { top: true }) + legend(modes.map((m) => [m.mode, m.color]))
            }
          />
        ) : (
          <div className="sub">No money came in during this period.</div>
        )}
      </Panel>
    </>
  );
}

function DayBook({ r, onDrill }) {
  const [open, setOpen] = useState(r.days.length ? r.days[r.days.length - 1].day : null);
  const cols = [
    { k: "receipt", l: "Receipt" },
    { k: "customer", l: "Customer", f: (v, x) => `${v || "—"} · ${x.flat || ""}` },
    { k: "mode", l: "Mode" },
    { k: "bank", l: "Bank" },
    { k: "by", l: "Received by" },
    money("amount", "Amount", "pos"),
  ];
  return (
    <>
      {[...r.days].reverse().map((d) => (
        <Panel
          key={d.day}
          title={`${d.day} · ${exact(d.amount)}`}
          sub={`${d.n} receipts`}
          testid={`pw-day-${d.day}`}
        >
          <button
            type="button"
            className="pw-chip"
            onClick={() => setOpen(open === d.day ? null : d.day)}
            data-testid={`pw-day-toggle-${d.day}`}
          >
            {open === d.day ? "Hide receipts" : `Show ${d.n || ""} receipts`}
          </button>
          {open === d.day && (
            <RoyalTable
              testid={`pw-daybook-${d.day}`}
              cols={cols}
              keys={["mode", "bank", "amount"]}
              rows={r.receipts.filter((x) => x.day === d.day)}
              onRow={() => onDrill({ by: "day", id: d.day, title: `Receipts on ${d.day}` })}
            />
          )}
        </Panel>
      ))}
      <div className="pw-totband" data-testid="pw-daybook-total">
        <span className="tt">Period total = Σ days</span>
        <div>
          <small>Collected</small>
          <b className="pos">{exact(r.totals.collected)}</b>
        </div>
        <div>
          <small>Days</small>
          <b>{r.days.length}</b>
        </div>
        <div>
          <small>Receipts</small>
          <b>{r.totals.receipts}</b>
        </div>
      </div>
    </>
  );
}

function BankWise({ r, onDrill }) {
  const rows = r.banks.map((b) => ({ ...b, key: `${b.bank} · ${b.mode}` }));
  const cols = [
    { k: "key", l: "Bank · mode" },
    { k: "n", l: "Receipts", r: true },
    money("amount", "Received", "pos"),
    money("in_hand", "Cheques in hand"),
  ];
  const tot = rows.reduce((a, b) => a + b.amount, 0);
  return (
    <Panel
      title="Bank-wise receipts"
      sub="Same figures as the classic Bank-wise Receipts report"
      testid="pw-bankwise"
    >
      <RoyalTable
        testid="pw-bank-table"
        cols={cols}
        rows={rows}
        total={{
          key: "All banks",
          n: rows.reduce((a, b) => a + b.n, 0),
          amount: tot,
          in_hand: r.totals.in_hand,
        }}
        onRow={(x) => onDrill({ by: "bank", id: x.bank, title: x.bank })}
      />
      <div className="pw-totband" data-testid="pw-bank-cash">
        <span className="tt">
          {r.account_only ? "Banks = Collected" : "Banks + P5 mode = Collected"}
        </span>
        <div>
          <small>Banks</small>
          <b>{exact(tot)}</b>
        </div>
        {!r.account_only && (
          <div>
            <small>P5 mode</small>
            <b>{exact(r.totals.cash)}</b>
          </div>
        )}
        <div>
          <small>Collected</small>
          <b className="pos">{exact(r.totals.collected)}</b>
        </div>
      </div>
    </Panel>
  );
}

function Cheques({ r }) {
  const cols = [
    { k: "receipt", l: "Receipt" },
    { k: "customer", l: "Customer", f: (v, x) => `${v || "—"} · ${x.flat || ""}` },
    { k: "day", l: "Date" },
    { k: "bank", l: "Bank" },
    money("amount", "Amount"),
  ];
  const block = (title, list, id, sub) => (
    <Panel title={title} sub={sub} testid={`pw-cheques-${id}`}>
      {list.length ? (
        <RoyalTable
          testid={`pw-cheque-table-${id}`}
          cols={cols}
          rows={list}
          keys={["day", "bank", "amount"]}
        />
      ) : (
        <div className="sub">None in this period.</div>
      )}
    </Panel>
  );
  return (
    <>
      {block(
        "Cheques in hand",
        r.in_hand,
        "hand",
        `${exact(r.totals.in_hand)} · not counted as collected`,
      )}
      {block(
        "Bounced cheques",
        r.bounced,
        "bounced",
        `${exact(r.totals.bounced)} · never counted as collected`,
      )}
    </>
  );
}

function Modes({ r, onDrill }) {
  const modes = r.modes.map((m, i) => ({ ...m, color: MODE_COLORS[i % MODE_COLORS.length] }));
  return (
    <div className="pw-two">
      <Panel title="Collected, by mode" testid="pw-hero-modes">
        <Html
          html={donut(
            modes.map((m) => ({ label: m.mode, value: Math.max(m.amount, 0), color: m.color })),
            inr(r.totals.collected),
            "collected",
          )}
        />
      </Panel>
      <Panel title="Modes">
        <RoyalTable
          testid="pw-mode-table"
          cols={[
            { k: "mode", l: "Mode" },
            { k: "n", l: "Receipts", r: true },
            money("amount", "Collected", "pos"),
          ]}
          rows={modes}
          total={{ mode: "Total", n: r.totals.receipts, amount: r.totals.collected }}
          onRow={(x) => onDrill({ by: "mode", id: x.mode_code, title: x.mode })}
        />
      </Panel>
    </div>
  );
}

export function Fin2({ tab, r, onDrill, filters, setFilters }) {
  const body =
    tab === "daybook" ? (
      <DayBook r={r} onDrill={onDrill} />
    ) : tab === "bankwise" ? (
      <BankWise r={r} onDrill={onDrill} />
    ) : tab === "cheques" ? (
      <Cheques r={r} />
    ) : tab === "modes" ? (
      <Modes r={r} onDrill={onDrill} />
    ) : (
      <>
        <Overview r={r} onDrill={onDrill} />
        <Tells items={r.insights} />
        <Ties r={r} />
      </>
    );
  return (
    <>
      <Period r={r} filters={filters} setFilters={setFilters} />
      {body}
    </>
  );
}
