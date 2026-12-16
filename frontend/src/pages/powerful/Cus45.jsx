import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { exact, inr } from "@/lib/pwcharts";
import { Cubes, Panel, Seg, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";

export const CUS4_TABS = [
  ["overview", "Overview"],
  ["projects", "By project"],
  ["missing", "Missing items"],
  ["matrix", "Customers × documents"],
];
export const CUS5_TABS = [
  ["overview", "Overview"],
  ["cancellations", "Cancellations"],
  ["refunds", "Refunds"],
  ["transfers", "Transfers"],
  ["waivers", "Waivers"],
];
const money = (k, l, cls) => ({ k, l, r: true, f: (v) => exact(v), pf: (v) => inr(v, 2), cls });
const Defs = ({ r }) => (
  <Panel title="Definitions" testid="pw-defs">
    {r.definitions.map((d) => (
      <p key={d.term} className="sub">
        <b>{d.term}</b> — {d.text}
      </p>
    ))}
  </Panel>
);

function Book({ rows, cols, testid, keys, to }) {
  const nav = useNavigate();
  return (
    <RoyalTable testid={testid} cols={cols} rows={rows} keys={keys} onRow={(x) => nav(to(x))} />
  );
}

const CUBE4 = {
  pct: "Every booking's papers",
  kyc: "Bookings missing KYC",
  docs: "Bookings missing documents",
  days: "Incomplete bookings, days pending",
};
const CUBE5 = {
  cancel: "Cancellations",
  owed: "Refunds owed",
  paid: "Refunds paid",
  forfeit: "Forfeited",
  transfers: "Flat transfers",
  waivers: "Approved waivers",
};

export function Cus4({ tab, r, onDrill }) {
  const t = r.totals;
  const [item, setItem] = useState(r.by_item.find((x) => x.missing)?.item || r.items_list[0]);
  if (tab === "projects")
    return (
      <Panel title="By project" sub="Items present ÷ items required">
        <Book
          testid="pw-kyc-projects"
          rows={r.projects}
          keys={["complete_pct"]}
          to={() => "/reports/powerful/CUS-4?tab=matrix"}
          cols={[
            { k: "project", l: "Project" },
            { k: "bookings", l: "Bookings", r: true },
            { k: "complete", l: "Complete", r: true },
            { k: "complete_pct", l: "Complete %", r: true, f: (v) => `${v} %` },
          ]}
        />
      </Panel>
    );
  if (tab === "missing")
    return (
      <Panel title="Missing items" sub="Pick an item to see who still has to give it">
        <Seg
          name="item"
          opts={r.by_item.map((x) => [x.item, `${x.item} (${x.missing})`])}
          on={item}
          onPick={setItem}
        />
        <Book
          testid="pw-kyc-missing"
          rows={r.rows.filter((x) => x.missing.includes(item))}
          keys={["days_pending"]}
          to={(x) => `/customers/${x.customer_id}`}
          cols={[
            { k: "customer", l: "Customer" },
            { k: "flat", l: "Flat" },
            { k: "booking", l: "Booking" },
            { k: "days_pending", l: "Days pending", r: true },
          ]}
        />
      </Panel>
    );
  if (tab === "matrix")
    return (
      <Panel title="Customers × documents" sub="✓ present · ✗ missing · one row per booking">
        <Book
          testid="pw-kyc-matrix"
          rows={r.rows}
          keys={["complete_pct", "days_pending"]}
          to={(x) => `/bookings/${x.booking_id}?tab=documents`}
          cols={[
            { k: "customer", l: "Customer" },
            { k: "flat", l: "Flat" },
            ...r.items_list.map((it) => ({ k: "checks", l: it, f: (v) => v[it] || "—" })),
            { k: "complete_pct", l: "Complete", r: true, f: (v) => `${v} %` },
            { k: "days_pending", l: "Days pending", r: true },
          ]}
        />
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: CUBE4[id] })}
        list={[
          {
            id: "pct",
            l: "Complete %",
            v: `${t.complete_pct} %`,
            s: `${t.complete} of ${t.bookings} bookings`,
          },
          { id: "kyc", l: "Missing KYC", v: t.missing_kyc, cls: t.missing_kyc ? "neg" : "" },
          { id: "docs", l: "Missing documents", v: t.missing_docs },
          { id: "days", l: "Average days pending", v: t.avg_days_pending },
        ]}
      />
      <Tells items={r.insights} />
      <Ties r={r} />
      <Defs r={r} />
    </>
  );
}

export function Cus5({ tab, r, ao, onDrill }) {
  const t = r.totals;
  const bk = (x) => `/bookings/${x.booking_id}`;
  if (tab === "cancellations")
    return (
      <Panel
        title="Cancellations"
        sub={ao ? "Cancellation amounts are not split by share in the record" : ""}
      >
        <Book
          testid="pw-cancellations"
          rows={r.cancellations}
          keys={["date", "reason"]}
          to={bk}
          cols={[
            { k: "booking", l: "Booking" },
            { k: "customer", l: "Customer" },
            { k: "date", l: "Date" },
            { k: "reason", l: "Reason" },
            ...(ao
              ? []
              : [
                  money("deal", "Deal"),
                  money("received", "Received"),
                  money("forfeited", "Forfeited"),
                  money("refund_owed", "Refund owed", "neg"),
                  money("refund_paid", "Refund paid", "pos"),
                ]),
            { k: "by", l: "Cancelled by" },
          ]}
        />
      </Panel>
    );
  if (tab === "refunds")
    return (
      <Panel title="Refunds" sub={ao ? "The Account part of each refund" : ""}>
        <Book
          testid="pw-refunds"
          rows={r.refunds}
          keys={["status", "amount"]}
          to={(x) => `${bk(x)}?tab=refunds`}
          cols={[
            { k: "number", l: "Refund no." },
            { k: "booking", l: "Booking" },
            { k: "customer", l: "Customer" },
            { k: "kind", l: "Type" },
            { k: "status", l: "Status" },
            money("amount", "Amount"),
            { k: "due_by", l: "Due by", f: (v) => v || "—" },
            { k: "paid_date", l: "Paid on", f: (v) => v || "—" },
            { k: "approved_by", l: "Approved by" },
          ]}
        />
      </Panel>
    );
  if (tab === "transfers")
    return (
      <Panel title="Flat transfers" sub="Flat transfer (same customer)">
        <Book
          testid="pw-transfers"
          rows={r.transfers}
          keys={["move"]}
          to={bk}
          cols={[
            { k: "label", l: "What" },
            { k: "booking", l: "Booking" },
            { k: "customer", l: "Customer" },
            { k: "date", l: "Date" },
            { k: "move", l: "From → to flat" },
            { k: "reason", l: "Reason" },
            { k: "by", l: "By" },
          ]}
        />
      </Panel>
    );
  if (tab === "waivers")
    return r.waivers_visible ? (
      <Panel title="Waivers" sub="Every waiver request with its state">
        <Book
          testid="pw-waivers"
          rows={r.waivers}
          keys={["amount", "status"]}
          to={(x) => `${bk(x)}?tab=bills`}
          cols={[
            { k: "number", l: "Waiver no." },
            { k: "cn", l: "Credit note" },
            { k: "booking", l: "Booking" },
            money("amount", "Amount"),
            { k: "reason", l: "Reason" },
            { k: "status", l: "Status" },
            { k: "requested_by", l: "Requested by" },
            { k: "approved_by", l: "Approved by" },
          ]}
        />
      </Panel>
    ) : (
      <Panel title="Waivers need the waiver-register permission" testid="pw-waivers-locked" />
    );
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: CUBE5[id] })}
        list={[
          { id: "cancel", l: "Cancellations", v: t.cancellations },
          { id: "owed", l: "Refunds owed", v: inr(t.refunds_owed), cls: "neg" },
          { id: "paid", l: "Refunds paid", v: inr(t.refunds_paid), cls: "pos" },
          ...(ao ? [] : [{ id: "forfeit", l: "Forfeited", v: inr(t.forfeited) }]),
          { id: "transfers", l: "Flat transfers", v: t.transfers },
          ...(t.waivers == null
            ? []
            : [{ id: "waivers", l: "Waivers ₹", v: inr(t.waivers), s: `${t.waivers_n} approved` }]),
        ]}
      />
      <Tells items={r.insights} />
      <Ties r={r} />
      <Defs r={r} />
    </>
  );
}
