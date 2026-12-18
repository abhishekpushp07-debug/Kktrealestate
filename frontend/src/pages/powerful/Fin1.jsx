import { useState } from "react";
import { donut, exact, hStacked, inr, legend, mlabel, pct, waterfall } from "@/lib/pwcharts";
import { Cubes, Html, Panel, Seg, Tells } from "@/components/powerful/Shell";
import { ProjectBand, SegmentCard, TotalBand } from "@/components/powerful/SegmentCard";
import { RoyalTable } from "@/components/powerful/RoyalTable";
import { jdotHtml } from "@/components/powerful/theme";

export const FIN1_TABS = [
  ["overview", "Overview"],
  ["bytower", "By project & tower"],
  ["p5acc", "P5 vs Account"],
  ["table", "Table"],
  ["insights", "Insights"],
];
const groupBy = (a, f) => {
  const m = new Map();
  a.forEach((x) => m.set(f(x), [...(m.get(f(x)) || []), x]));
  return [...m.entries()];
};

function moneyCard(t, j, ao, M) {
  return {
    j,
    title: t.tower || t.project,
    sub: `${t.tower ? t.project + " · " : ""}${t.n} bookings`,
    ring: (t.received * 100) / (t.billed || 1),
    tiles: [
      ["Deal", inr(t.deal, 1)],
      ["Received", inr(t.received, 1), "pos"],
      ["Due", inr(t.due, 1), t.due ? "neg" : ""],
    ],
    bar: [
      [t.received, M.received, "Received"],
      [t.due, M.due, "Due"],
      [t.notbilled, M.notbilled, "Not billed"],
    ],
    chips: [
      ...(ao ? [] : [["P5", inr(t.p5, 1), "ch-p5"]]),
      ["Account", inr(t.account, 1), "ch-account"],
      ["Home loan", inr(t.loan, 1), "ch-loan"],
    ],
    more: [
      ["Bills raised", exact(t.billed)],
      ["Flat value received", exact(t.flat_received)],
      ["Other charges received", exact(t.other_received)],
      ["Not yet billed", exact(t.notbilled)],
      ["Advance held", exact(t.advance)],
      ["Waived", exact(t.waived)],
      ["% collected", pct(t.received, t.billed)],
      ["Bookings", String(t.n)],
    ],
  };
}

function Overview({ r, onDrill }) {
  const dealNote = (r.definitions || []).find((x) => x.term.startsWith("Total deal"))?.text;
  const t = r.totals,
    ms = r.months,
    [m1, m2] = ms ? ms.slice(-2) : [];
  const dl = (a, b) => ({
    dir: a > b ? "up" : a < b ? "dn" : "eq",
    text: `${a > b ? "▲" : a < b ? "▼" : "■"} ${inr(a)} this month · ${inr(b)} last month`,
  });
  return (
    <>
      <Cubes
        onPick={(id) =>
          id === "refunds"
            ? onDrill({
                by: "flow",
                id: "refund",
                title: "Cancelled bookings still awaiting a refund",
              })
            : onDrill({ by: "all", id: null, title: "Every booking behind these figures" })
        }
        list={[
          {
            id: "total-deal",
            l: "Total deal (incl. charges)",
            v: inr(t.deal),
            s: `${t.n} live bookings`,
            t: dealNote,
          },
          {
            id: "bills-raised",
            l: "Bills raised",
            v: inr(t.billed),
            s: pct(t.billed, t.deal, 0) + " of deal",
            d: ms && dl(m2.billed, m1.billed),
          },
          {
            id: "received",
            l: "Received",
            v: inr(t.received),
            cls: "pos",
            s: `flat ${inr(t.flat_received)} + other ${inr(t.other_received)}`,
            d: ms && dl(m2.paid, m1.paid),
          },
          {
            id: "balance-due",
            l: "Balance due",
            v: inr(t.due),
            cls: "neg",
            s: "customers still owe, share by share",
          },
          { id: "not-billed", l: "Not yet billed", v: inr(t.notbilled), s: "stages to come" },
          { id: "advance", l: "Advance held", v: inr(t.advance), s: `net position ${inr(t.net)}` },
          {
            id: "refunds",
            l: "Refunds owed",
            v: inr(t.refunds_owed),
            s: t.refunds_n
              ? `${t.refunds_n} cancelled bookings`
              : t.refunds_unsplit
                ? `${t.refunds_unsplit} refunds not split yet`
                : "nothing pending",
          },
        ]}
      />
      <Panel
        title="From the total deal to what is still due"
        sub="Every step is a ledger total"
        testid="pw-hero-overview"
      >
        <Html
          html={waterfall([
            { label: "Total deal (incl. charges)", value: t.deal, kind: "total", color: "#0f5c3d" },
            { label: "Not yet|billed", value: t.notbilled, kind: "minus", color: "#c9d2de" },
            { label: "Bills|raised", value: t.billed, kind: "sub", color: "#17694a" },
            { label: "Received", value: t.received, kind: "minus", color: "#2fa865" },
            { label: "Waived", value: t.waived, kind: "minus", color: "#d9b45a" },
            { label: "Net|position", value: t.net, kind: "sub", color: "#7a4a8c" },
            { label: "Advance|held", value: t.advance, kind: "plus", color: "#d9b45a" },
            { label: "Balance|due", value: t.due, kind: "sub", color: "#c0392b" },
          ])}
        />
        <div className="legend" data-testid="pw-net-position">
          <span>
            Net position (due − advance) {exact(t.net)} = Balance due {exact(t.due)} − Advance held{" "}
            {exact(t.advance)}
          </span>
        </div>
      </Panel>
    </>
  );
}

function ByTower({ r, J, ao, onDrill }) {
  const [g, setG] = useState("tower");
  const M = J.meaning,
    card = (t, j, i, by, id) => (
      <SegmentCard
        key={id}
        i={i}
        c={moneyCard(t, j, ao, M)}
        testid={`pw-card-${by}-${id}`}
        onOpen={() => onDrill({ by, id, title: t.tower ? `${t.project} · ${t.tower}` : t.project })}
      />
    );
  const sum = (ts, k) => ts.reduce((a, t) => a + t[k], 0);
  return (
    <>
      <Seg
        name="group"
        on={g}
        onPick={setG}
        opts={[
          ["project", "Project"],
          ["tower", "Tower"],
          ["customer", "Customer"],
          ["month", "Month"],
        ]}
      />
      {g === "tower" &&
        groupBy(r.towers, (t) => t.project_id).map(([pid, ts]) => (
          <div key={pid}>
            <ProjectBand j={J.project(pid)} name={ts[0].project} n={ts.length} />
            <div className="pw-carousel">
              {ts.map((t, i) => card(t, J.tower(t.tower_id), i, "tower", t.tower_id))}
            </div>
            <TotalBand
              j={J.project(pid)}
              title={`All towers · ${ts[0].project}`}
              items={[
                ["Deal", inr(sum(ts, "deal"))],
                ["Received", inr(sum(ts, "received"))],
                ["Due", inr(sum(ts, "due"))],
              ]}
            />
          </div>
        ))}
      {g === "project" && (
        <div className="pw-cards">
          {r.projects.map((p, i) => card(p, J.project(p.project_id), i, "project", p.project_id))}
        </div>
      )}
      {g === "customer" && (
        <div className="pw-cards">
          {r.top_due.map((b, i) => (
            <SegmentCard
              key={b.booking_id}
              i={i}
              testid={`pw-card-customer-${b.booking}`}
              c={{
                ...moneyCard({ ...b, n: 1 }, J.tower(b.tower_id), ao, M),
                title: b.customer,
                sub: `${b.flat} · ${b.project} · ${b.tower}`,
              }}
            />
          ))}
        </div>
      )}
      {g === "month" &&
        (r.months ? (
          <div className="pw-cards">
            {[...r.months].reverse().map((m, i) => (
              <SegmentCard
                key={m.m}
                i={i}
                testid={`pw-card-month-${m.m}`}
                c={{
                  title: mlabel(m.m),
                  sub: "bills raised vs money in",
                  ring: (m.paid * 100) / (m.billed || 1),
                  tiles: [
                    ["Billed", inr(m.billed, 1)],
                    ["Received", inr(m.paid, 1), "pos"],
                    ["Net", inr(m.billed - m.paid, 1), m.billed > m.paid ? "neg" : "pos"],
                  ],
                }}
              />
            ))}
          </div>
        ) : (
          <div className="pw-panel">Month movement is not available on the Account-only view.</div>
        ))}
      <TotalBand
        title="All projects"
        items={[
          ["Deal", inr(r.totals.deal)],
          ["Received", inr(r.totals.received)],
          ["Due", inr(r.totals.due)],
        ]}
      />
    </>
  );
}

function P5Acc({ r, ao }) {
  const t = r.totals,
    tw = r.towers;
  if (ao)
    return (
      <div className="pw-ao" data-testid="pw-account-only">
        You see the Account share only: received {exact(t.received)} = Account {exact(t.account)} +
        other charges {exact(t.other_received)}.
      </div>
    );
  return (
    <div className="pw-two">
      <Panel title="Received, by share" testid="pw-hero-p5acc">
        <Html
          html={donut(
            [
              { label: "P5", value: t.p5, color: "#2a2116" },
              { label: "Account", value: t.account, color: "#1d3557" },
              { label: "Other charges", value: t.other_received, color: "#8a63d2" },
            ],
            inr(t.received),
            "received",
          )}
        />
      </Panel>
      <Panel title="Share per tower">
        <Html
          html={
            hStacked(
              tw.map((x) => x.tower),
              [
                { label: "P5", color: "#2a2116", values: tw.map((x) => x.p5) },
                { label: "Account", color: "#1d3557", values: tw.map((x) => x.account) },
                { label: "Other", color: "#8a63d2", values: tw.map((x) => x.other_received) },
              ],
              { L: 110 },
            ) +
            legend([
              ["P5", "#2a2116"],
              ["Account", "#1d3557"],
              ["Other charges", "#8a63d2"],
            ])
          }
        />
      </Panel>
    </div>
  );
}

function Table({ r, J, onDrill }) {
  const m = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });
  const rows = r.towers.map((t) => ({
    ...t,
    name: `${t.project} · ${t.tower}`,
    pc: pct(t.received, t.billed),
  }));
  const cols = [
    {
      k: "name",
      l: "Project · Tower",
      f: (v, x) =>
        x.tower_id ? (
          <span dangerouslySetInnerHTML={{ __html: jdotHtml(J.tower(x.tower_id)) + v }} />
        ) : (
          v
        ),
    },
    m("deal", "Total deal (incl. charges)"),
    m("received", "✓ Received", "pos"),
    m("due", "⚑ Balance due", "neg"),
    { k: "n", l: "Bookings", r: true },
    m("billed", "Bills raised"),
    m("flat_received", "Flat value recd"),
    m("other_received", "Other charges recd"),
    m("advance", "Advance"),
    m("notbilled", "Not yet billed"),
    { k: "pc", l: "% collected", r: true },
  ];
  return (
    <Panel
      title="Project → tower"
      sub="Tap a row for its bookings · totals band = the whole selection"
      testid="pw-table-panel"
    >
      <RoyalTable
        testid="pw-table"
        cols={cols}
        rows={rows}
        total={{ ...r.totals, name: "Total", pc: pct(r.totals.received, r.totals.billed) }}
        onRow={(x) => onDrill({ by: "tower", id: x.tower_id, title: x.name })}
      />
    </Panel>
  );
}

function Insights({ r }) {
  return (
    <>
      <Tells items={r.insights} />
      <Panel title="Ledger tie-out" testid="pw-ties">
        {r.ties.map((x) => (
          <div
            key={x.check}
            style={{
              display: "flex",
              justifyContent: "space-between",
              gap: 8,
              padding: "6px 0",
              borderBottom: "1px dashed #ece4d3",
              fontSize: 13.5,
            }}
          >
            <span>{x.check}</span>
            <b className={x.ok ? "pos" : "neg"}>
              {x.a == null ? "" : exact(x.a) + " · "}
              {x.ok ? "Ties ✓" : "Differs"}
            </b>
          </div>
        ))}
      </Panel>
    </>
  );
}

export function Fin1({ tab, r, J, ao, onDrill }) {
  if (tab === "bytower") return <ByTower r={r} J={J} ao={ao} onDrill={onDrill} />;
  if (tab === "p5acc") return <P5Acc r={r} ao={ao} />;
  if (tab === "table") return <Table r={r} J={J} onDrill={onDrill} />;
  if (tab === "insights") return <Insights r={r} />;
  return <Overview r={r} onDrill={onDrill} />;
}
