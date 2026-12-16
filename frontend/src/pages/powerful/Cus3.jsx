import { useNavigate } from "react-router-dom";
import { Phone } from "lucide-react";
import { inr } from "@/lib/pwcharts";
import { Cubes, Panel, Tells, Ties } from "@/components/powerful/Shell";

export const CUS3_TABS = [
  ["now", "Call now"],
  ["week", "This week"],
  ["watch", "Watch"],
  ["promises", "Promises"],
  ["all", "All"],
];
const BAND = { now: "Call now", week: "This week", watch: "Watch" };
const day = (v) => (v ? String(v).slice(0, 10) : "—");

function CallCard({ c }) {
  const nav = useNavigate();
  return (
    <div className="pw-panel pw-call" data-testid={`pw-call-card-${c.booking}`}>
      <div className="pw-ccard-h">
        <button
          className="pw-link"
          onClick={() => nav(`/customers/${c.customer_id}`)}
          data-testid={`pw-call-open-${c.booking}`}
        >
          {c.customer}
        </button>
        <span className="sub">
          {c.flat} · {c.tower} · {c.band}
        </span>
        {c.phone && (
          <a className="pw-chip" href={`tel:${c.phone}`} data-testid={`pw-call-tel-${c.booking}`}>
            <Phone size={13} /> {c.phone}
          </a>
        )}
      </div>
      <div className="pw-kv">
        <span>⚑ Overdue</span>
        <b className="neg">{inr(c.overdue)}</b>
        <span>Due</span>
        <b>{inr(c.due)}</b>
        <span>Oldest bill</span>
        <b>{c.oldest_age ? `${c.oldest_age} days` : "—"}</b>
        <span>About</span>
        <b>{c.about}</b>
        <span>Promise note</span>
        <b>{c.promise_note || "—"}</b>
        <span>Last contact</span>
        <b>
          {c.last_contact ? `${day(c.last_contact)} · ${c.contact_note || ""}` : c.contact_note}
        </b>
        <span>Next follow-up</span>
        <b>{day(c.next_follow_up)}</b>
        <span>Sales person</span>
        <b>{c.sales}</b>
      </div>
      <button
        className="pw-tab"
        onClick={() => nav(`/bookings/${c.booking_id}?tab=ledger`)}
        data-testid={`pw-call-booking-${c.booking}`}
      >
        Open booking {c.booking}
      </button>
    </div>
  );
}

const List = ({ cards, empty }) =>
  cards.length ? (
    <div className="pw-calls">
      {cards.map((c) => (
        <CallCard key={c.booking_id} c={c} />
      ))}
    </div>
  ) : (
    <Panel title={empty} testid="pw-calls-empty" />
  );

const CUBE3 = {
  now: "Call now",
  week: "Due this week",
  watch: "Watch",
  promises: "Promise notes",
};

export function Cus3({ tab, r, onDrill }) {
  const t = r.totals;
  const head = (
    <Cubes
      onPick={(id) => CUBE3[id] && onDrill({ by: "cube", id, title: CUBE3[id] })}
      list={[
        { id: "now", l: "Call now", v: t.call_now, s: inr(t.call_now_amount), cls: "neg" },
        { id: "week", l: "This week", v: t.this_week, s: inr(t.this_week_amount) },
        { id: "watch", l: "Watch", v: t.watch },
        { id: "promises", l: "Promises noted", v: t.promises },
        { id: "missed", l: "Missed promises", v: "—", s: t.missed_promises },
      ]}
    />
  );
  if (tab === "promises")
    return (
      <>
        {head}
        <List cards={r.promises} empty="No promise notes recorded" />
      </>
    );
  if (tab === "insights") return <Tells items={r.insights} />;
  const cards = BAND[tab] ? r.cards.filter((c) => c.band === BAND[tab]) : r.cards;
  return (
    <>
      {head}
      <List cards={cards} empty={`Nobody in ${BAND[tab] || "the list"} today`} />
      {tab === "all" && <Tells items={r.insights} />}
      {tab === "all" && <Ties r={r} />}
    </>
  );
}
