import { useEffect, useMemo } from "react";
import { NativeSelect } from "@/components/common/EliteInputs";
import { Plus, Trash2, AlertTriangle, ChevronDown } from "lucide-react";
import { useMasterOptions } from "@/hooks/useList";
import { num2 } from "@/lib/format";
import { Combobox } from "@/components/common/Combobox";
import { Field } from "@/components/v2";
import { cn } from "@/lib/utils";
import { useRowKeys } from "@/hooks/useRowKeys";
import { Button } from "@/components/ui/button";

const newRoom = () => ({
  room_type_id: null,
  label: "",
  length_ft: "",
  width_ft: "",
  area_sqft: "",
});
const newArea = () => ({ area_type_id: null, value_sqft: "" });
const inp = "input !h-10";

function Rooms({ form, set, setForm }) {
  const rows = useRowKeys(form.rooms);
  const { options, items: roomTypes } = useMasterOptions("room-types");
  const total = form.rooms.reduce((s, r) => s + (Number(r.area_sqft) || 0), 0);
  const setRoom = (i, k, v) =>
    setForm((f) => ({
      ...f,
      rooms: f.rooms.map((r, idx) => {
        if (idx !== i) return r;
        const nr = { ...r, [k]: v };
        if (k === "length_ft" || k === "width_ft") {
          const L = Number(nr.length_ft),
            W = Number(nr.width_ft);
          nr.area_sqft = L > 0 && W > 0 ? Math.round(L * W * 100) / 100 : "";
        }
        if (k === "room_type_id" && !nr.label)
          nr.label = roomTypes.find((t) => t.id === v)?.name || "";
        return nr;
      }),
    }));
  return (
    <div data-testid="ft-rooms-section">
      <p className="label-xs mb-2">
        Rooms · {form.rooms.length}
        {total > 0 && (
          <span className="ml-2 normal-case text-txt-muted" data-testid="ft-rooms-total">
            total {num2(total)} sq ft
          </span>
        )}
      </p>
      <div className="space-y-2">
        {rows.map(({ k, row: r }, i) => (
          <div
            key={k}
            className="grid grid-cols-2 items-center gap-2 rounded-xl bg-white p-2 md:grid-cols-[1.3fr_1.2fr_72px_72px_88px_32px] md:bg-transparent md:p-0"
            data-testid={`ft-room-row-${i}`}
          >
            <Combobox
              options={options}
              value={r.room_type_id}
              onChange={(v) => setRoom(i, "room_type_id", v)}
              placeholder="Type"
              testId={`ft-room-${i}-type`}
            />
            <input
              className={inp}
              value={r.label}
              onChange={(e) => setRoom(i, "label", e.target.value)}
              placeholder="Master Bedroom"
              data-testid={`ft-room-${i}-label`}
            />
            {["length_ft", "width_ft"].map((f) => (
              <input
                key={f}
                className={inp}
                type="number"
                step="0.1"
                min={0}
                value={r[f]}
                onChange={(e) => setRoom(i, f, e.target.value)}
                placeholder={f === "length_ft" ? "L" : "W"}
                data-testid={`ft-room-${i}-${f === "length_ft" ? "length" : "width"}`}
              />
            ))}
            <input
              className={cn(inp, "text-right tabular-nums")}
              type="number"
              step="0.01"
              min={0}
              value={r.area_sqft}
              onChange={(e) => setRoom(i, "area_sqft", e.target.value)}
              data-testid={`ft-room-${i}-area`}
            />
            <button
              type="button"
              onClick={() =>
                set(
                  "rooms",
                  form.rooms.filter((_, idx) => idx !== i),
                )
              }
              className="grid h-10 w-8 place-items-center text-txt-muted hover:text-brick"
              aria-label="Remove room"
              data-testid={`ft-room-${i}-remove`}
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
      <Button
        type="button"
        variant="soft"
        size="compact"
        className="mt-2"
        onClick={() => set("rooms", [...form.rooms, newRoom()])}
        data-testid="ft-add-room-btn"
      >
        <Plus className="h-3.5 w-3.5" />
        Add room
      </Button>
    </div>
  );
}

function Areas({ form, set, onHierarchy }) {
  const rows = useRowKeys(form.areas);
  const { options: all, items: areaTypes } = useMasterOptions("area-types");
  const used = new Set(form.areas.map((a) => a.area_type_id)); // an older type's hidden area type still shows
  const options = all.filter(
    (o) => used.has(o.value) || !areaTypes.find((t) => t.id === o.value)?.hidden,
  );
  const setArea = (i, k, v) =>
    set(
      "areas",
      form.areas.map((a, idx) => (idx === i ? { ...a, [k]: v } : a)),
    );
  const by = (code) => {
    const at = areaTypes.find((t) => t.code === code);
    return Number(form.areas.find((a) => a.area_type_id === at?.id)?.value_sqft) || null;
  };
  const [carpet, builtup, sbu] = [by("CARPET"), by("BUILTUP"), by("SUPER_BUILTUP")];
  const dup =
    new Set(form.areas.map((a) => a.area_type_id).filter(Boolean)).size !==
    form.areas.filter((a) => a.area_type_id).length;
  const err =
    carpet && builtup && carpet > builtup
      ? "Carpet area cannot exceed built-up"
      : builtup && sbu && builtup > sbu
        ? "Built-up cannot exceed the largest area"
        : carpet && sbu && carpet > sbu
          ? "Carpet cannot exceed the largest area"
          : dup
            ? "Each area type may appear once"
            : null;
  useEffect(() => onHierarchy(err), [err, onHierarchy]);
  return (
    <div data-testid="ft-areas-section">
      <p className="label-xs mb-2">Carpet / built-up areas · {form.areas.length}</p>
      <div className="space-y-2">
        {rows.map(({ k, row: a }, i) => (
          <div
            key={k}
            className="grid grid-cols-[1fr_140px_32px] items-center gap-2"
            data-testid={`ft-area-row-${i}`}
          >
            <Combobox
              options={options}
              value={a.area_type_id}
              onChange={(v) => setArea(i, "area_type_id", v)}
              placeholder="Area type"
              testId={`ft-area-${i}-type`}
            />
            <input
              className={cn(inp, "text-right tabular-nums")}
              type="number"
              step="0.01"
              min={0}
              value={a.value_sqft}
              onChange={(e) => setArea(i, "value_sqft", e.target.value)}
              placeholder="sq ft"
              data-testid={`ft-area-${i}-value`}
            />
            <button
              type="button"
              onClick={() =>
                set(
                  "areas",
                  form.areas.filter((_, idx) => idx !== i),
                )
              }
              className="grid h-10 w-8 place-items-center text-txt-muted hover:text-brick"
              aria-label="Remove area"
              data-testid={`ft-area-${i}-remove`}
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
      <div className="mt-2 flex flex-wrap items-center gap-3">
        <Button
          type="button"
          variant="soft"
          size="compact"
          onClick={() => set("areas", [...form.areas, newArea()])}
          data-testid="ft-add-area-btn"
        >
          <Plus className="h-3.5 w-3.5" />
          Add area
        </Button>
        {err && (
          <span
            className="flex items-center gap-1.5 rounded-lg bg-brick-50 px-3 py-1.5 text-xs font-semibold text-brick"
            role="alert"
            data-testid="ft-hierarchy-error"
          >
            <AlertTriangle className="h-3.5 w-3.5" />
            {err}
          </span>
        )}
      </div>
    </div>
  );
}

function Specs({ form, set }) {
  const { items } = useMasterOptions("spec-items");
  const groups = useMemo(
    () =>
      items.reduce((a, s) => {
        (a[s.spec_category_name || "Specifications"] ||= []).push(s);
        return a;
      }, {}),
    [items],
  );
  if (!items.length) return null;
  const toggle = (id) =>
    set(
      "spec_item_ids",
      form.spec_item_ids.includes(id)
        ? form.spec_item_ids.filter((x) => x !== id)
        : [...form.spec_item_ids, id],
    );
  return (
    <div className="space-y-3" data-testid="ft-specs-section">
      {Object.entries(groups).map(([g, its]) => (
        <div key={g}>
          <p className="label-xs mb-1.5">{g}</p>
          <div className="flex flex-wrap gap-2">
            {its.map((s) => (
              <button
                type="button"
                key={s.id}
                onClick={() => toggle(s.id)}
                className={cn(
                  "rounded-full border px-3 py-1 text-xs font-semibold transition-colors",
                  form.spec_item_ids.includes(s.id)
                    ? "border-ink-950 bg-ink-950 text-warm-50"
                    : "border-warm-200 bg-white text-txt-secondary hover:border-gold",
                )}
                data-testid={`ft-spec-${s.id}`}
              >
                {s.name}
                {s.brand ? ` · ${s.brand}` : ""}
              </button>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

/** 3T REQ-694: rooms, carpet / built-up areas, facing, description and specs — all optional, collapsed. */
export function FlatTypeMore({ form, set, setForm, facings, onHierarchy }) {
  const n = form.rooms.length + form.areas.length;
  return (
    <details
      className="group rounded-2xl border border-warm-200 bg-warm-50/40 p-5"
      data-testid="ft-more"
    >
      <summary
        className="flex cursor-pointer list-none items-center justify-between font-semibold text-ink-950"
        data-testid="ft-more-toggle"
      >
        <span>
          More details (optional)
          {n > 0 && (
            <span className="ml-2 text-xs font-normal text-txt-muted">
              {form.rooms.length} rooms · {form.areas.length} areas
            </span>
          )}
        </span>
        <ChevronDown className="h-4 w-4 transition-transform group-open:rotate-180" />
      </summary>
      <div className="mt-4 space-y-6">
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <Field label="Facing">
            <NativeSelect
              className={inp}
              value={form.facing || ""}
              onChange={(e) => set("facing", e.target.value || null)}
              data-testid="ft-facing-select"
            >
              <option value="">Not set</option>
              {facings.map((f) => (
                <option key={f}>{f}</option>
              ))}
            </NativeSelect>
          </Field>
          <Field label="Description" className="col-span-2 md:col-span-3">
            <textarea
              className="input min-h-[40px] py-2"
              rows={1}
              value={form.description || ""}
              onChange={(e) => set("description", e.target.value)}
              data-testid="ft-description-input"
            />
          </Field>
        </div>
        <Rooms form={form} set={set} setForm={setForm} />
        <Areas form={form} set={set} onHierarchy={onHierarchy} />
        <Specs form={form} set={set} />
      </div>
    </details>
  );
}
