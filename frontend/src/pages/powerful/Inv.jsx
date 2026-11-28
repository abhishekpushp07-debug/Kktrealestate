import { lazy, Suspense, useState } from "react";
import { useNavigate } from "react-router-dom";
import { donut, exact, grouped, hbars, inr } from "@/lib/pwcharts";
import { useAuth } from "@/context/AuthContext";
import { Cubes, Html, Panel, Seg, Tells, Ties } from "@/components/powerful/Shell";
import { RoyalTable } from "@/components/powerful/RoyalTable";
import { StatusPanel } from "@/components/building/StatusPanel";
import { STATUS_META } from "@/components/building/lenses";

const BuildingView = lazy(() => import("@/pages/BuildingView"));

export const INV1_TABS = [
  ["overview", "Overview"],
  ["building", "Building"],
  ["towers", "Towers"],
  ["flats", "Flats"],
  ["insights", "Insights"],
];
export const INV2_TABS = [
  ["overview", "Overview"],
  ["tower", "By tower"],
  ["type", "By type & floor"],
  ["list", "Price list"],
  ["insights", "Insights"],
];
export const INV3_TABS = [
  ["overview", "Overview"],
  ["types", "Types"],
  ["rates", "Realised vs list"],
  ["table", "Table"],
  ["insights", "Insights"],
];
export const INV4_TABS = [
  ["overview", "Overview"],
  ["holds", "Holds"],
  ["blocked", "Blocked & Not for sale"],
  ["landowner", "Landowner"],
  ["timeline", "Timeline"],
];
export const INV5_TABS = [
  ["overview", "Overview"],
  ["type", "By type"],
  ["tower", "By tower"],
  ["slots", "Slots"],
  ["addons", "Add-ons"],
];

const TEAL = "#0c7c78";
const PEARL = "#cfd8d6";
const money = (k, l) => ({
  k,
  l,
  r: true,
  f: (v) => (v == null ? "—" : exact(v)),
  pf: (v) => (v == null ? "—" : inr(v, 2)),
});
const num = (k, l) => ({
  k,
  l,
  r: true,
  f: (v) => (v == null ? "—" : Number(v).toLocaleString("en-IN")),
});
const uniq = (rows, id) =>
  rows.map((r, i) => ({
    ...r,
    tower_id: undefined,
    project_id: undefined,
    booking_id: undefined,
    id: r[id] ?? i,
    _row: r,
  }));

function Table({ rows, cols, testid, id, keys, onRow }) {
  const nav = useNavigate();
  return (
    <RoyalTable
      testid={testid}
      cols={cols}
      rows={uniq(rows, id)}
      keys={keys}
      onRow={(x) => (onRow ? onRow(x._row) : x._row._d?.link && nav(x._row._d.link))}
    />
  );
}

const Defs = ({ r }) => (
  <Panel title="Definitions" testid="pw-defs">
    {r.definitions.map((d) => (
      <p key={d.term} className="sub">
        <b>{d.term}</b> — {d.text}
      </p>
    ))}
  </Panel>
);

const Insights = ({ r }) => (
  <>
    <Tells items={r.insights} />
    <Ties r={r} />
    <Defs r={r} />
  </>
);

function Board({ board }) {
  return (
    <div className="pw-board" data-testid="inv1-board">
      {board.projects.map((p) =>
        p.towers.map((t) => (
          <div key={`${p.name}-${t.name}`} className="pw-board-t">
            <b>{t.name}</b>
            {t.floors.map((fl) => (
              <div key={fl.floor} className="pw-board-f">
                <span>{fl.floor}</span>
                {fl.flats.map((f) => (
                  <i
                    key={f.flat}
                    title={`${f.flat} · ${f.status} · ${f.type}`}
                    style={{ background: STATUS_META[f.status]?.[0] }}
                  >
                    {STATUS_META[f.status]?.[1]}
                  </i>
                ))}
              </div>
            ))}
          </div>
        )),
      )}
    </div>
  );
}

export function Inv1({ tab, r, onDrill, filters }) {
  const t = r.totals;
  if (tab === "building")
    return (
      <Suspense fallback={<div className="pw-panel">Loading…</div>}>
        <BuildingView projectId={filters.projects[0] || r.towers[0]?.project_id} />
      </Suspense>
    );
  if (tab === "towers")
    return (
      <Panel title="Tower × status" sub="Counts and % of each tower">
        <Table
          testid="inv1-towers"
          rows={r.towers}
          id="tower_id"
          onRow={(x) => onDrill({ by: "tower", id: x.tower_id, title: x.tower })}
          cols={[
            { k: "tower", l: "Tower" },
            num("total", "Total"),
            ...["Available", "Hold", "Booked", "Sold", "Blocked", "Not for sale"].map((s) => ({
              k: s,
              l: s,
              r: true,
              f: (v, x) => `${v} · ${x.pct[s]}%`,
            })),
          ]}
        />
      </Panel>
    );
  if (tab === "flats")
    return (
      <Panel title="Flats" sub="Every flat in your view">
        <Table
          testid="inv1-flats"
          rows={r.rows}
          id="flat_id"
          cols={[
            { k: "flat_code", l: "Flat" },
            { k: "flat_type", l: "Type" },
            num("area", "Area sq ft"),
            { k: "status", l: "Status" },
            { k: "category", l: "Owner share" },
          ]}
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: id })}
        list={[
          ["total", "Total"],
          ["available", "Available"],
          ["hold", "Hold"],
          ["booked", "Booked"],
          ["sold", "Sold"],
          ["blocked", "Blocked"],
          ["not_for_sale", "Not for sale"],
          ["landowner", "Landowner"],
        ].map(([id, l]) => ({ id, l, v: t[id] }))}
      />
      <Panel title="Status board" sub="Every flat by tower and floor, in its status colour">
        <Board board={r.board} />
      </Panel>
      <Panel title="Status mix">
        <Html
          testid="inv1-donut"
          html={donut(
            r.donut.map((d) => ({
              label: d.status,
              value: d.n,
              color: STATUS_META[d.status]?.[0],
            })),
            t.total,
            "flats",
            (v) => v,
          )}
        />
      </Panel>
    </>
  );
}

const bars = (list, f = (v) => inr(v, 1)) =>
  hbars(
    list.map((g) => [g.key, g.value]),
    TEAL,
    { fmt: f },
  );

export function Inv2({ tab, r, onDrill }) {
  const t = r.totals;
  const [by, setBy] = useState("type");
  if (tab === "tower")
    return (
      <Panel title="Unsold value by tower">
        <Html testid="inv2-tower" html={bars(r.bars.tower)} />
      </Panel>
    );
  if (tab === "type")
    return (
      <Panel title="Unsold value by type, floor band and facing">
        <Seg
          name="by"
          opts={[
            ["type", "BHK"],
            ["floor", "Floor band"],
            ["facing", "Facing"],
            ["project", "Project"],
          ]}
          on={by}
          onPick={setBy}
        />
        <Html testid="inv2-by" html={bars(r.bars[by])} />
      </Panel>
    );
  if (tab === "list")
    return (
      <Panel title="Price list" sub="Unsold flats with the price breakdown">
        <Table
          testid="inv2-list"
          rows={r.rows}
          id="flat_id"
          keys={["price", "area", "days_unsold"]}
          cols={[
            { k: "flat_code", l: "Flat" },
            { k: "flat_type", l: "Type" },
            num("area", "Area sq ft"),
            { k: "status", l: "Status" },
            money("flat_value", "Flat value"),
            money("parking", "Parking"),
            money("maintenance", "Maintenance"),
            money("other_costs", "Other costs"),
            money("price", "List price"),
            num("days_unsold", "Days unsold"),
          ]}
        />
      </Panel>
    );
  if (tab === "insights") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: "Unsold flats" })}
        list={[
          { id: "units", l: "Unsold units", v: t.units },
          { id: "area", l: "Sq ft", v: t.area.toLocaleString("en-IN") },
          { id: "value", l: "Value at list price", v: inr(t.value) },
          { id: "rate", l: "Average ₹/sq ft", v: inr(t.avg_rate, 0) },
          { id: "days", l: "Average days unsold", v: t.avg_days },
        ]}
      />
      <Panel title="Value by project">
        <Html testid="inv2-hero" html={bars(r.bars.project)} />
      </Panel>
      <Panel title="Days unsold">
        <Html
          testid="inv2-days"
          html={hbars(
            r.bands.map((b) => [b.band, b.n]),
            PEARL,
            { fmt: (v) => v },
          )}
        />
      </Panel>
    </>
  );
}

export function Inv3({ tab, r, ao, onDrill }) {
  const t = r.totals;
  const cats = r.types.map((x) => x.type);
  if (tab === "rates" && !ao)
    return (
      <Panel title="Realised vs list ₹/sq ft">
        <Html
          testid="inv3-rates"
          html={grouped(
            cats,
            [
              { values: r.types.map((x) => x.list_rate), color: PEARL },
              { values: r.types.map((x) => x.realised_rate), color: TEAL },
            ],
            { fmt: (v) => inr(v, 0) },
          )}
        />
      </Panel>
    );
  if (tab === "table" || tab === "types")
    return (
      <Panel title="Flat types">
        <Table
          testid="inv3-types"
          rows={r.types}
          id="type"
          onRow={(x) => onDrill({ by: "type", id: x.type, title: x.type })}
          cols={[
            { k: "type", l: "Type" },
            num("units", "Units"),
            num("sold", "Sold"),
            { k: "sold_pct", l: "Sold %", r: true, f: (v) => `${v} %` },
            num("area_sold", "Area sold"),
            money("list_rate", "List ₹/sq ft"),
            ...(ao
              ? []
              : [money("realised_rate", "Realised ₹/sq ft"), money("discount", "Discount")]),
          ]}
        />
      </Panel>
    );
  if (tab === "insights" || tab === "rates") return <Insights r={r} />;
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: "Bookings" })}
        list={[
          { id: "types", l: "Types", v: t.types },
          { id: "sold", l: "Sold", v: t.sold },
          ...(ao
            ? []
            : [
                { id: "rate", l: "Average realised ₹/sq ft", v: inr(t.avg_realised_rate, 0) },
                { id: "discount", l: "Average discount", v: inr(t.avg_discount) },
              ]),
        ]}
      />
      <Panel title="Sold vs unsold per type">
        <Html
          testid="inv3-hero"
          html={grouped(cats, [
            { values: r.types.map((x) => x.sold), color: TEAL },
            { values: r.types.map((x) => x.unsold), color: PEARL },
          ])}
        />
      </Panel>
    </>
  );
}

export function Inv4({ tab, r, onDrill }) {
  const t = r.totals;
  const { can } = useAuth();
  const [panel, setPanel] = useState(null);
  const may =
    can("inventory.hold.create") || can("inventory.hold.release") || can("inventory.block.set");
  const open = may ? (x) => setPanel({ id: x.flat_id, flat_number: x.flat }) : undefined;
  const status = (
    <StatusPanel
      flats={panel ? [panel] : []}
      open={Boolean(panel)}
      onClose={() => setPanel(null)}
    />
  );
  const flat = [
    { k: "flat_code", l: "Flat" },
    { k: "status", l: "Status" },
  ];
  if (tab === "holds")
    return (
      <Panel title="Holds" sub={may ? "Tap a row to change its status" : undefined}>
        <Table
          testid="inv4-holds"
          rows={r.holds}
          id="flat_id"
          onRow={open}
          cols={[
            { k: "flat_code", l: "Flat" },
            { k: "held_by", l: "Held by" },
            { k: "customer_name", l: "For" },
            { k: "since", l: "Since" },
            { k: "expires_on", l: "Expires" },
            { k: "reason", l: "Reason" },
          ]}
        />
        {status}
      </Panel>
    );
  if (tab === "blocked")
    return (
      <Panel title="Blocked & Not for sale">
        <Table testid="inv4-blocked" rows={r.blocked} id="flat_id" onRow={open} cols={flat} />
        {status}
      </Panel>
    );
  if (tab === "landowner")
    return (
      <Panel title="Landowner units">
        <Table testid="inv4-landowner" rows={r.landowner} id="flat_id" cols={flat} />
      </Panel>
    );
  if (tab === "timeline")
    return (
      <>
        <Panel title="Hold expiry timeline">
          {r.timeline.length ? (
            <Html
              testid="inv4-timeline"
              html={hbars(
                r.timeline.map((x) => [x.day, x.n]),
                TEAL,
                { fmt: (v) => v },
              )}
            />
          ) : (
            <p className="sub">No flats are on hold.</p>
          )}
        </Panel>
        <Insights r={r} />
      </>
    );
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: id })}
        list={[
          ["hold", "On hold", t.on_hold],
          ["expiring", "Expiring in 7 days", t.expiring_7d],
          ["blocked", "Blocked", t.blocked],
          ["nfs", "Not for sale", t.not_for_sale],
          ["landowner", "Landowner", t.landowner],
        ].map(([id, l, v]) => ({ id, l, v }))}
      />
      <Panel title="Hold reasons">
        {r.reasons.length ? (
          <Html
            testid="inv4-reasons"
            html={hbars(
              r.reasons.map((x) => [x.reason, x.n]),
              TEAL,
              { fmt: (v) => v },
            )}
          />
        ) : (
          <p className="sub">No flats are on hold.</p>
        )}
      </Panel>
    </>
  );
}

export function Inv5({ tab, r, onDrill }) {
  const t = r.totals;
  if (tab === "type")
    return (
      <Panel title="Allotted vs free by type">
        <Html
          testid="inv5-type"
          html={grouped(
            r.by_type.map((x) => x.type),
            [
              { values: r.by_type.map((x) => x.allotted), color: TEAL },
              { values: r.by_type.map((x) => x.free), color: PEARL },
            ],
          )}
        />
      </Panel>
    );
  if (tab === "tower")
    return (
      <Panel title="Parking per tower">
        <Html
          testid="inv5-tower"
          html={hbars(
            r.by_tower.map((x) => [x.tower, x.slots]),
            TEAL,
            { fmt: (v) => v },
          )}
        />
      </Panel>
    );
  if (tab === "slots")
    return (
      <Panel title="Slots">
        <Table
          testid="inv5-slots"
          rows={r.rows}
          id="slot_id"
          cols={[
            { k: "number", l: "Slot" },
            { k: "type", l: "Type" },
            { k: "tower", l: "Tower" },
            { k: "status", l: "Status" },
            { k: "allotted_to", l: "Allotted to" },
            money("price", "Value"),
          ]}
        />
      </Panel>
    );
  if (tab === "addons")
    return (
      <Panel title="Add-ons" sub="Other charges on live bookings">
        {r.addons.length ? (
          <Table
            testid="inv5-addons"
            rows={r.addons}
            id="charge"
            cols={[{ k: "charge", l: "Charge" }, num("n", "Bookings"), money("amount", "Amount")]}
          />
        ) : (
          <p className="sub" data-testid="inv5-no-addons">
            No add-ons recorded
          </p>
        )}
      </Panel>
    );
  return (
    <>
      <Cubes
        onPick={(id) => onDrill({ by: "cube", id, title: id })}
        list={[
          { id: "slots", l: "Slots", v: t.slots },
          { id: "allotted", l: "Allotted", v: t.allotted },
          { id: "free", l: "Free", v: t.free },
          { id: "blocked", l: "Blocked", v: t.blocked },
          { id: "value", l: "Value", v: inr(t.value) },
        ]}
      />
      <Panel title="Allotted vs free by type">
        <Html
          testid="inv5-hero"
          html={grouped(
            r.by_type.map((x) => x.type),
            [
              { values: r.by_type.map((x) => x.allotted), color: TEAL },
              { values: r.by_type.map((x) => x.free), color: PEARL },
            ],
          )}
        />
      </Panel>
      <Insights r={r} />
    </>
  );
}
