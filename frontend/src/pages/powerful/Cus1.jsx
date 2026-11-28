import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { exact, inr } from "@/lib/pwcharts";
import { Cubes, Panel, Seg, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

export const CUS1_TABS = [
  ["overview", "Overview"],
  ["book", "Statement book"],
  ["customers", "Customers"],
  ["directory", "Directory"],
  ["insights", "Insights"],
];
const money = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });
const Tel = ({ v }) =>
  v ? (
    <a href={`tel:${v}`} onClick={(e) => e.stopPropagation()} data-testid={`pw-call-${v}`}>
      {v}
    </a>
  ) : (
    "—"
  );

function Overview({ r, onDrill }) {
  const t = r.totals;
  return (
    <>
      <Cubes
        onPick={(id) =>
          id === "family"
            ? onDrill({ by: "type", id: "Family", title: "Family customers" })
            : onDrill({ by: "all", id: null, title: "Every booking behind these customers" })
        }
        list={[
          { id: "customers", l: "Customers", v: t.customers, s: `${t.bookings} bookings` },
          { id: "active", l: "Active bookings", v: t.active },
          { id: "due", l: "Total due", v: inr(t.due), cls: "neg", s: "= FIN-1 Balance due" },
          {
            id: "advance",
            l: "Advance holders",
            v: t.advance_holders,
            s: `${inr(t.advance)} held · net ${inr(t.net)}`,
          },
          { id: "family", l: "Family customers", v: t.family, s: "listed after Regular" },
        ]}
      />
      <Blocks r={r} />
      <Ties r={r} />
    </>
  );
}

function Blocks({ r }) {
  return (
    <div className="pw-blocks" data-testid="pw-cus-blocks">
      {r.blocks.map((b) => (
        <div key={b.type} className="pw-panel" data-testid={`pw-block-${b.type}`}>
          <h3>{b.type} customers</h3>
          <div className="pw-kv">
            <span>Customers</span>
            <b>{b.customers}</b>
            <span>✓ Received</span>
            <b className="pos">{inr(b.received)}</b>
            <span>⚑ Due</span>
            <b className="neg">{inr(b.due)}</b>
            <span>Advance held</span>
            <b>{inr(b.advance)}</b>
          </div>
        </div>
      ))}
    </div>
  );
}

const Bar = ({ billed, recd, testid }) => (
  <div className="pw-plan" data-testid={testid} title={`${billed}% billed · ${recd}% received`}>
    <i style={{ width: `${Math.min(billed, 100)}%` }} />
    <b style={{ width: `${Math.min(recd, 100)}%` }} />
  </div>
);

function Card({ c, ao, onDrill }) {
  const nav = useNavigate();
  return (
    <div className="pw-panel pw-ccard" data-testid={`pw-card-${c.customer_id}`}>
      <div className="pw-ccard-h">
        <button
          className="pw-link"
          onClick={() => nav(`/customers/${c.customer_id}`)}
          data-testid={`pw-card-open-${c.customer_id}`}
        >
          {c.customer}
        </button>
        <span className="sub">
          {c.code} · {c.customer_type} · KYC {c.kyc === "Verified" ? "✓" : "✗"} {c.kyc}
        </span>
      </div>
      {c.bookings.map((b) => (
        <div key={b.booking_id} className="pw-cbk">
          <div className="sub">
            {b.project} · {b.tower} · {b.flat} · {b.booking} · Agreement {b.agreement}
          </div>
          <div className="pw-kv">
            {!ao && (
              <>
                <span>Total deal</span>
                <b>{inr(b.deal_value)}</b>
              </>
            )}
            <span>Agreement value (Account + GST)</span>
            <b>{inr(b.agreement_value)}</b>
            {!ao && (
              <>
                <span>P5 mode</span>
                <b>{inr(b.p5_mode)}</b>
                <span>P5 received / due</span>
                <b>
                  {inr(b.p5_received)} / {inr(b.p5_due)}
                </b>
              </>
            )}
            <span>Account received / due</span>
            <b>
              {inr(b.account_received)} / {inr(b.account_due)}
            </b>
            <span>Other charges received / due</span>
            <b>
              {inr(b.other_received)} / {inr(b.other_due)}
            </b>
          </div>
          <Bar
            billed={b.plan_billed_pct}
            recd={b.plan_received_pct}
            testid={`pw-plan-${b.booking}`}
          />
          <div className="sub">
            {b.plan_billed_pct}% of the plan billed · {b.plan_received_pct}% received
          </div>
        </div>
      ))}
      <button
        className="pw-tab"
        onClick={() =>
          onDrill({
            by: "customer",
            id: c.customer_id,
            title: `${c.customer} · bills and receipts`,
          })
        }
        data-testid={`pw-card-timeline-${c.customer_id}`}
      >
        Bills and receipts timeline
      </button>
    </div>
  );
}

function Book({ r, ao, onDrill }) {
  const [q, setQ] = useState("");
  const [n, setN] = useState(20);
  const list = useMemo(
    () => r.customers.filter((c) => (c.customer || "").toLowerCase().includes(q.toLowerCase())),
    [r.customers, q],
  );
  let last = null;
  return (
    <>
      <input
        className="pw-search"
        placeholder="Find a customer"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        data-testid="pw-book-search"
      />
      {list.slice(0, n).map((c) => {
        const head = c.customer_type !== last;
        last = c.customer_type;
        return (
          <div key={c.customer_id}>
            {head && <h3 className="pw-blockh">{c.customer_type} customers</h3>}
            <Card c={c} ao={ao} onDrill={onDrill} />
          </div>
        );
      })}
      {list.length > n && (
        <button className="pw-tab" onClick={() => setN(n + 20)} data-testid="pw-book-more">
          Show 20 more of {list.length - n}
        </button>
      )}
    </>
  );
}

function Customers({ r, ao }) {
  const nav = useNavigate();
  const [t, setT] = useState("Regular");
  const rows = r.customers.filter((c) => c.customer_type === t);
  const b = r.blocks.find((x) => x.type === t);
  const cols = [
    { k: "customer", l: "Customer" },
    { k: "bookings", l: "Bookings", r: true, f: (v) => v.length },
    money("billed", "Billed"),
    money("received", "✓ Received", "pos"),
    ...(ao ? [] : [money("p5", "P5")]),
    money("account", "Account"),
    money("due", "⚑ Due", "neg"),
    money("advance", "Advance"),
    { k: "kyc", l: "KYC" },
  ];
  return (
    <Panel title="Customers" sub="Regular first, then Family — each block with its own totals">
      <Seg
        name="type"
        opts={r.blocks.map((x) => [x.type, `${x.type} (${x.customers})`])}
        on={t}
        onPick={setT}
      />
      <RoyalTable
        testid="pw-cus-table"
        cols={cols}
        rows={rows}
        keys={["received", "due", "advance"]}
        total={b && { ...b, customer: `${t} total`, bookings: [], kyc: "" }}
        onRow={(x) => nav(`/customers/${x.customer_id}`)}
      />
    </Panel>
  );
}

function Directory({ r }) {
  const nav = useNavigate();
  const cols = [
    { k: "customer", l: "Name" },
    { k: "phone", l: "Phone", f: (v) => <Tel v={v} /> },
    { k: "email", l: "Email", f: (v) => v || "—" },
    { k: "kyc", l: "KYC" },
    { k: "co_applicants", l: "Co-applicants", f: (v) => (v.length ? v.join(", ") : "—") },
    { k: "city", l: "City", f: (v) => v || "—" },
    { k: "source", l: "Source", f: (v) => v || "—" },
    { k: "sales", l: "Sales person" },
    { k: "bookings", l: "Bookings", f: (v) => v.map((b) => b.flat).join(", ") },
  ];
  return (
    <Panel title="Directory" sub="Tap a phone number to call">
      <RoyalTable
        testid="pw-directory"
        cols={cols}
        rows={r.customers}
        keys={["phone", "kyc", "bookings"]}
        onRow={(x) => nav(`/customers/${x.customer_id}`)}
      />
    </Panel>
  );
}

export function Cus1({ tab, r, ao, onDrill }) {
  if (tab === "book") return <Book r={r} ao={ao} onDrill={onDrill} />;
  if (tab === "customers") return <Customers r={r} ao={ao} />;
  if (tab === "directory") return <Directory r={r} />;
  if (tab === "insights")
    return (
      <>
        <Tells items={r.insights} />
        <Panel title="Definitions" testid="pw-defs">
          {r.definitions.map((d) => (
            <p key={d.term} className="sub">
              <b>{d.term}</b> — {d.text}
            </p>
          ))}
        </Panel>
      </>
    );
  return <Overview r={r} onDrill={onDrill} />;
}
