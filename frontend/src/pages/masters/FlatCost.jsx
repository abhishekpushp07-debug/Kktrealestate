import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Lock, Plus, X } from "lucide-react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { inr, num2 } from "@/lib/format";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";
import { Card } from "@/components/v2";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { CostLineEditor, lineTotal, roundedNote } from "@/pages/masters/CostLine";
import { ApplyMany } from "@/pages/masters/ApplyMany";

const EMPTY = {
  flat: { mode: "per_sqft" },
  parking: { mode: "fixed" },
  maintenance: { mode: "per_sqft" },
  others: [],
};

function Filters({ projectId, setProjectId, blockId, setBlockId, floor, setFloor }) {
  const { data: projects } = useFetch("/projects?page_size=50");
  const { data: blocks } = useFetch(
    projectId ? `/blocks?project_id=${projectId}&page_size=50` : null,
    [projectId],
  );
  return (
    <div className="grid max-w-3xl grid-cols-[1fr_1fr_120px] gap-2" data-testid="fc-filters">
      <select
        className="input !h-9"
        value={projectId || ""}
        onChange={(e) => {
          setProjectId(e.target.value);
          setBlockId("");
        }}
        data-testid="fc-project"
      >
        <option value="">Project…</option>
        {(projects?.items || []).map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </select>
      <select
        className="input !h-9"
        value={blockId}
        onChange={(e) => setBlockId(e.target.value)}
        data-testid="fc-tower"
      >
        <option value="">All towers</option>
        {(blocks?.items || []).map((b) => (
          <option key={b.id} value={b.id}>
            {b.name}
          </option>
        ))}
      </select>
      <Input
        className="!h-9 w-28"
        type="number"
        placeholder="Floor"
        value={floor}
        onChange={(e) => setFloor(e.target.value)}
        data-testid="fc-floor"
      />
    </div>
  );
}

function ParkingTab({ data, reload, canEdit }) {
  const [pick, setPick] = useState({});
  const attach = async (flatId) => {
    try {
      await api.post(`/parking/${pick[flatId]}/attach`, { flat_id: flatId });
      setPick((p) => ({ ...p, [flatId]: "" }));
      reload();
    } catch (e) {
      toast.error(errMsg(e));
      reload();
    }
  };
  const detach = async (slotId) => {
    try {
      await api.post(`/parking/${slotId}/detach`, {});
      reload();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_260px]" data-testid="fc-parking-tab">
      <table className="w-full text-sm" data-testid="fc-parking-table">
        <thead>
          <tr className="text-left text-txt-muted">
            <th className="py-2">Flat</th>
            <th>Saleable area</th>
            <th>Parking</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {(data?.items || []).map((f) => (
            <tr
              key={f.id}
              className="border-t border-line"
              data-testid={`fc-park-row-${f.flat_number}`}
            >
              <td className="py-2 font-semibold">
                {f.block_name} · {f.flat_number}
              </td>
              <td>{f.saleable_sqft ? `${num2(f.saleable_sqft)} sq ft` : "—"}</td>
              <td className="flex flex-wrap gap-1 py-2">
                {f.parking_slots.length ? (
                  f.parking_slots.map((s) => (
                    <span
                      key={s.id}
                      className="pill inline-flex items-center gap-1"
                      data-testid={`fc-chip-${s.number}`}
                    >
                      {s.number}
                      {canEdit && !f.locked && (
                        <button
                          type="button"
                          onClick={() => detach(s.id)}
                          aria-label={`Detach ${s.number}`}
                          data-testid={`fc-detach-${s.number}`}
                        >
                          <X className="h-3 w-3" />
                        </button>
                      )}
                    </span>
                  ))
                ) : (
                  <span className="text-txt-muted" data-testid={`fc-no-parking-${f.flat_number}`}>
                    No parking
                  </span>
                )}
              </td>
              <td className="text-right">
                {f.locked ? (
                  <Lock className="ml-auto h-3.5 w-3.5 text-txt-muted" />
                ) : (
                  canEdit && (
                    <span className="inline-flex gap-1">
                      <select
                        className="input !h-8 w-32 text-xs"
                        value={pick[f.id] || ""}
                        onChange={(e) => setPick((p) => ({ ...p, [f.id]: e.target.value }))}
                        data-testid={`fc-attach-pick-${f.flat_number}`}
                      >
                        <option value="">Free slot…</option>
                        {(data?.free_parking || []).map((s) => (
                          <option key={s.id} value={s.id}>
                            {s.number}
                          </option>
                        ))}
                      </select>
                      <Button
                        size="compact"
                        variant="quiet"
                        why={!pick[f.id] ? "Pick a parking slot first" : undefined}
                        disabled={!pick[f.id]}
                        onClick={() => attach(f.id)}
                        data-testid={`fc-attach-${f.flat_number}`}
                      >
                        Attach
                      </Button>
                    </span>
                  )
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Card className="!p-4" testId="fc-free-parking">
        <p className="label">Free parking ({(data?.free_parking || []).length})</p>
        <div className="mt-2 flex flex-wrap gap-1">
          {(data?.free_parking || []).map((s) => (
            <span key={s.id} className="pill" data-testid={`fc-free-${s.number}`}>
              {s.number}
            </span>
          ))}
        </div>
      </Card>
    </div>
  );
}

export function CostEditor({ flat, chargeTypes, canEdit, onSaved, stacked = false }) {
  const [c, setC] = useState(EMPTY);
  useEffect(
    () =>
      setC(
        flat?.cost
          ? {
              ...EMPTY,
              ...flat.cost,
              parking: flat.cost.parking || EMPTY.parking,
              maintenance: flat.cost.maintenance || EMPTY.maintenance,
            }
          : EMPTY,
      ),
    [flat],
  );
  const area = flat?.saleable_sqft || 0;
  const rounding = flat?.rounding;
  const ro = !canEdit || flat?.locked;
  const t = {
    flat: lineTotal(c.flat, area, rounding),
    parking: lineTotal(c.parking, area),
    maintenance: lineTotal(c.maintenance, area),
    others: (c.others || []).reduce((s, o) => s + lineTotal(o, area), 0),
  };
  const save = async () => {
    try {
      const withGst = (l) =>
        l
          ? {
              ...clean(l),
              gst_on: !!l.gst_on,
              gst_percent: l.gst_on ? (l.gst_percent ?? null) : null,
            }
          : null;
      const clean = (l) =>
        l
          ? {
              mode: l.mode,
              rate: l.mode === "per_sqft" ? Number(l.rate) || 0 : null,
              amount: l.mode === "fixed" ? Math.round(Number(l.amount) || 0) : null,
            }
          : null;
      await api.put(`/flat-cost/${flat.id}`, {
        flat: clean(c.flat),
        parking: withGst(c.parking),
        maintenance: withGst(c.maintenance),
        others: (c.others || [])
          .filter((o) => o.charge_type_id)
          .map((o) => ({ charge_type_id: o.charge_type_id, ...withGst(o) })),
        version: flat.version,
      });
      toast.success(`Cost saved for ${flat.flat_number}`);
      onSaved();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  if (!flat)
    return (
      <p className="text-sm text-txt-muted" data-testid="fc-pick-flat">
        Pick a flat on the left.
      </p>
    );
  const set = (k) => (v) => setC((p) => ({ ...p, [k]: v }));
  return (
    <div
      className={cn("grid gap-5", !stacked && "xl:grid-cols-[minmax(0,1fr)_260px]")}
      data-testid="fc-editor"
    >
      <div className="space-y-4">
        <p className="text-sm text-txt-secondary" data-testid="fc-flat-head">
          {flat.block_name} · floor {flat.floor} ·{" "}
          <b className="text-ink-950">{flat.flat_number}</b> ·{" "}
          {flat.flat_type_name || flat.flat_type_code || "—"} · saleable{" "}
          <b className="text-ink-950">{area ? `${num2(area)} sq ft` : "not set"}</b>
        </p>
        {flat.locked && (
          <p className="notice text-sm" data-testid="fc-locked">
            {flat.locked_reason}
          </p>
        )}
        {!ro && flat.old_rate && (
          <p className="notice flex flex-wrap items-center gap-2 text-sm" data-testid="fc-old-rate">
            Old rate <b className="text-ink-950">₹{num2(flat.old_rate)} per sq ft</b>
            <button
              type="button"
              className="btn-secondary btn-sm"
              onClick={() => set("flat")({ mode: "per_sqft", rate: flat.old_rate, amount: null })}
              data-testid="fc-old-rate-use"
            >
              Use it
            </button>
            <span className="text-txt-muted">
              Fills the flat rate — nothing is saved until you press Save.
            </span>
          </p>
        )}
        <CostLineEditor
          n="1"
          title="Flat rate"
          line={c.flat}
          area={area}
          ro={ro}
          onChange={set("flat")}
          testId="fc-flat"
          rounding={rounding}
        />
        <CostLineEditor
          n="2"
          title="Parking"
          line={c.parking}
          area={area}
          ro={ro}
          onChange={set("parking")}
          testId="fc-parking"
          gst
          sub={(flat.parking_slots || []).map((s) => s.number).join(", ") || "No parking attached"}
        />
        <CostLineEditor
          n="3"
          title="Maintenance"
          line={c.maintenance}
          area={area}
          ro={ro}
          onChange={set("maintenance")}
          testId="fc-maintenance"
          gst
        />
        <div className="rounded-xl border border-line p-4" data-testid="fc-others">
          <p className="font-semibold text-ink-950">4 Other costs</p>
          {(c.others || []).map((o, i) => (
            // eslint-disable-next-line react/no-array-index-key -- unsaved editable rows have no id yet
            <div key={i} className="mt-2 flex flex-wrap items-start gap-2">
              <select
                className="input !h-9 w-52"
                value={o.charge_type_id || ""}
                disabled={ro}
                onChange={(e) =>
                  setC((p) => ({
                    ...p,
                    others: p.others.map((x, j) =>
                      j === i ? { ...x, charge_type_id: e.target.value } : x,
                    ),
                  }))
                }
                data-testid={`fc-other-type-${i}`}
              >
                <option value="">Charge type…</option>
                {chargeTypes.map((ct) => (
                  <option key={ct.id} value={ct.id}>
                    {ct.name} · {(ct.default_demand_timing || "on_booking").replace("_", " ")}
                  </option>
                ))}
              </select>
              <CostLineEditor
                compact
                line={o}
                area={area}
                ro={ro}
                onChange={(v) =>
                  setC((p) => ({
                    ...p,
                    others: p.others.map((x, j) => (j === i ? { ...x, ...v } : x)),
                  }))
                }
                testId={`fc-other-${i}`}
                gst
              />
              {!ro && (
                <button
                  type="button"
                  onClick={() =>
                    setC((p) => ({ ...p, others: p.others.filter((_, j) => j !== i) }))
                  }
                  aria-label="Remove other cost"
                  data-testid={`fc-other-del-${i}`}
                >
                  <X className="mt-2 h-4 w-4" />
                </button>
              )}
            </div>
          ))}
          {!ro && (
            <Button
              size="compact"
              variant="quiet"
              className="mt-2"
              onClick={() =>
                setC((p) => ({ ...p, others: [...(p.others || []), { mode: "fixed" }] }))
              }
              data-testid="fc-other-add"
            >
              <Plus className="h-3.5 w-3.5" /> Add other cost
            </Button>
          )}
        </div>
      </div>
      <Card className="h-fit !p-4" testId="fc-summary">
        {[
          ["Flat", t.flat],
          ["Parking", t.parking],
          ["Maintenance", t.maintenance],
          ["Other costs", t.others],
        ].map(([l, v]) => (
          <div
            key={l}
            className="flex justify-between py-1 text-sm"
            data-testid={`fc-sum-${l.toLowerCase().replace(" ", "-")}`}
          >
            <span>{l}</span>
            <span className="font-mono">
              {!area && l === "Flat" && !v ? "Add the saleable area to calculate" : inr(v)}
            </span>
          </div>
        ))}
        <div
          className="mt-2 flex justify-between border-t border-line pt-2 font-semibold"
          data-testid="fc-sum-total"
        >
          <span>Total</span>
          <span className="font-mono">{inr(t.flat + t.parking + t.maintenance + t.others)}</span>
        </div>
        {roundedNote(lineTotal(c.flat, area), t.flat, rounding) && (
          <p className="mt-1 text-xs text-txt-muted" data-testid="fc-sum-rounded">
            Flat: {roundedNote(lineTotal(c.flat, area), t.flat, rounding)}
          </p>
        )}
        <p
          className={cn("mt-3 text-sm", flat.ready ? "text-moss" : "text-brick")}
          data-testid="fc-ready"
        >
          {flat.ready ? "Ready for booking" : "Cost not set"}
        </p>
        {!ro && (
          <Button className="mt-3 w-full" onClick={save} data-testid="fc-save">
            Save cost
          </Button>
        )}
      </Card>
    </div>
  );
}

export default function FlatCost() {
  const { can } = useAuth();
  const canEdit = can("masters.flat.edit");
  const [sp] = useSearchParams();
  const [tab, setTab] = useState(sp.get("tab") === "parking" ? "parking" : "cost");
  const [projectId, setProjectId] = useState(sp.get("project") || "");
  const [blockId, setBlockId] = useState("");
  const [floor, setFloor] = useState("");
  const [sel, setSel] = useState(sp.get("flat") || null);
  const q = projectId
    ? `/flat-cost?project_id=${projectId}${blockId ? `&block_id=${blockId}` : ""}${floor !== "" ? `&floor=${floor}` : ""}`
    : null;
  const { data, reload } = useFetch(q, [q]);
  const { data: one, reload: reloadOne } = useFetch(sel ? `/flat-cost/${sel}` : null, [sel]);
  const { data: cts } = useFetch("/master/charge-types?page_size=100");
  const chargeTypes = useMemo(
    () =>
      (cts?.items || []).filter(
        (c) =>
          c.is_active !== false &&
          !["PARKING", "MAINT", "MAINT_DEPOSIT", "GST", "BOUNCE"].includes(c.code),
      ),
    [cts],
  );
  useEffect(() => {
    if (one?.project_id && !projectId) setProjectId(one.project_id);
  }, [one, projectId]);
  return (
    <div className="space-y-6" data-testid="flat-cost-page">
      <header>
        <h1 className="e-title" data-testid="page-title">
          flat cost &amp; parking.
        </h1>
        <p className="mt-2 text-sm text-txt-secondary">
          The one place a flat's cost and its parking are set. Bookings take it from here, locked.
        </p>
      </header>
      <div className="flex gap-2" role="tablist">
        {[
          ["cost", "Flat cost"],
          ["parking", "Parking & flats"],
        ].map(([k, l]) => (
          <button
            key={k}
            role="tab"
            aria-selected={tab === k}
            className={cn("pill", tab === k && "border-gold bg-gold-light text-[var(--accent)]")}
            onClick={() => setTab(k)}
            data-testid={`fc-tab-${k}`}
          >
            {l}
          </button>
        ))}
        {!canEdit && (
          <span className="ml-auto text-sm text-txt-muted" data-testid="fc-read-only">
            Read-only
          </span>
        )}
      </div>
      <Filters
        projectId={projectId}
        setProjectId={setProjectId}
        blockId={blockId}
        setBlockId={setBlockId}
        floor={floor}
        setFloor={setFloor}
      />
      {tab === "parking" ? (
        <ParkingTab data={data} reload={reload} canEdit={canEdit} />
      ) : (
        <div className="grid gap-6 lg:grid-cols-[240px_minmax(0,1fr)]">
          <Card className="max-h-[70vh] overflow-y-auto !p-3" testId="fc-flat-list">
            <p className="label mb-2" data-testid="fc-cost-not-set">
              Cost not set: {data?.cost_not_set ?? "—"}
            </p>
            {canEdit && data?.items?.length > 0 && (
              <ApplyMany flats={data.items} chargeTypes={chargeTypes} onDone={reload} />
            )}
            {(data?.items || []).map((f) => (
              <button
                key={f.id}
                type="button"
                onClick={() => setSel(f.id)}
                className={cn(
                  "flex w-full justify-between rounded-lg px-2 py-1.5 text-left text-sm",
                  sel === f.id && "bg-gold-light",
                )}
                data-testid={`fc-flat-${f.flat_number}`}
              >
                <span>
                  {f.block_name} · {f.flat_number}
                </span>
                <span className={cn("text-xs", f.ready ? "text-moss" : "text-txt-muted")}>
                  {f.locked ? "Booked" : f.ready ? "Ready" : "Cost not set"}
                </span>
              </button>
            ))}
          </Card>
          <CostEditor
            flat={one}
            chargeTypes={chargeTypes}
            canEdit={canEdit}
            onSaved={() => {
              reloadOne();
              reload();
            }}
          />
        </div>
      )}
    </div>
  );
}
