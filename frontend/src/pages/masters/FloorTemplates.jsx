import { useEffect, useState } from "react";
import { NativeSelect } from "@/components/common/EliteInputs";
import { Plus, Trash2 } from "lucide-react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useCatalogues } from "@/hooks/useCatalogues";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/v2/Select";
import { TemplateList } from "./TemplateList";
import { useRowKeys } from "@/hooks/useRowKeys";

const FACINGS = ["", "N", "S", "E", "W", "NE", "NW", "SE", "SW"];
const sq = (n) => new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 }).format(n);

/** One flat on the floor: its type + area; facing and corner sit under "More". */
function FlatRowLine({ i, r, ft, onSet, onRemove, canRemove }) {
  return (
    <div
      className="rounded-lg border border-warm-200 bg-white px-3 py-2"
      data-testid={`ft-row-${i + 1}`}
    >
      <div className="flex flex-wrap items-center gap-2">
        <span className="w-6 text-xs font-bold text-txt-secondary">{i + 1}</span>
        <span className="font-semibold text-ink-950">{ft?.label || "?"}</span>
        <span className="text-xs text-txt-muted" data-testid={`ft-row-area-${i + 1}`}>
          {ft?.meta?.saleable_sqft
            ? `${sq(ft.meta.saleable_sqft)} sq ft`
            : "no saleable area on this type"}
        </span>
        <details className="ml-auto text-xs">
          <summary className="cursor-pointer text-txt-muted" data-testid={`ft-row-more-${i + 1}`}>
            More{r.facing ? ` · ${r.facing}` : ""}
            {r.is_corner ? " · corner" : ""}
          </summary>
          <div className="mt-1 flex items-center gap-2">
            <NativeSelect
              className="input !h-8 !w-auto text-xs"
              value={r.facing || ""}
              onChange={(e) => onSet("facing", e.target.value)}
              data-testid={`ft-row-facing-${i + 1}`}
            >
              {FACINGS.map((f) => (
                <option key={f} value={f}>
                  {f || "Facing"}
                </option>
              ))}
            </NativeSelect>
            <label className="flex items-center gap-1">
              <input
                type="checkbox"
                checked={!!r.is_corner}
                onChange={(e) => onSet("is_corner", e.target.checked)}
                data-testid={`ft-row-corner-${i + 1}`}
              />
              Corner
            </label>
          </div>
        </details>
        <button
          type="button"
          className="rounded p-1 text-brick hover:bg-warm-50 disabled:opacity-30"
          onClick={onRemove}
          disabled={!canRemove}
          aria-label="Remove flat"
          data-testid={`ft-row-remove-${i + 1}`}
        >
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}

/** 3T REQ-704…705: "Add N × type" in one step, each type's saleable area beside it, live flats · sq ft summary. */
export function FloorTemplateForm({ item, onClose, onSaved }) {
  const { opts } = useCatalogues();
  const ftOpts = opts("flat_types");
  const [name, setName] = useState(item.name || "");
  const [rows, setRows] = useState(item.positions?.length ? item.positions : []);
  const [pick, setPick] = useState("");
  const [count, setCount] = useState(1);
  const [useDefaults, setUseDefaults] = useState(item.use_type_defaults ?? true);
  const keyed = useRowKeys(rows);
  const [err, setErr] = useState(null);
  const byId = (id) => ftOpts.find((o) => o.value === id);
  const setRow = (i, k, v) => setRows((a) => a.map((r, j) => (j === i ? { ...r, [k]: v } : r)));
  const add = () => {
    const n = Math.max(1, Math.min(50 - rows.length, Number(count) || 1));
    setRows((a) => [
      ...a,
      ...Array.from({ length: n }, () => ({ flat_type_id: pick, facing: "" })),
    ]);
  };
  const totalSqft = rows.reduce(
    (s, r) => s + (Number(byId(r.flat_type_id)?.meta?.saleable_sqft) || 0),
    0,
  );
  const counts = rows.reduce((m, r) => {
    const l = byId(r.flat_type_id)?.label || "?";
    m[l] = (m[l] || 0) + 1;
    return m;
  }, {});
  const valid = name.trim() && rows.length && rows.every((r) => r.flat_type_id);
  const save = async () => {
    setErr(null);
    const body = {
      name: name.trim(),
      use_type_defaults: useDefaults,
      positions: rows.map((r, i) => ({
        pos: i + 1,
        flat_type_id: r.flat_type_id,
        facing: r.facing || null,
        is_corner: !!r.is_corner,
      })),
      ...(item.id ? { version: item.version } : {}),
    };
    try {
      const r = item.id
        ? await api.patch(`/floor-templates/${item.id}`, body)
        : await api.post("/floor-templates", body);
      toast.success(`Floor template "${r.data.name}" saved`);
      onSaved(r.data);
    } catch (e) {
      setErr(errMsg(e));
    }
  };
  return (
    <div className="card space-y-4 !p-5" data-testid="floor-template-form">
      <label className="block text-sm md:w-1/2">
        <span className="label-xs">Template name *</span>
        <Input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="e.g. Typical 4-flat floor"
          data-testid="ft-name"
        />
      </label>
      <div>
        <p className="label-xs mb-1">Add flats to this floor</p>
        <div className="flex flex-wrap items-center gap-2" data-testid="ft-add-bar">
          <Input
            type="number"
            min={1}
            max={50}
            value={count}
            onChange={(e) => setCount(e.target.value)}
            className="!h-10 w-20"
            data-testid="ft-add-count"
          />
          <span className="text-sm text-txt-muted">×</span>
          <div className="min-w-[200px] flex-1">
            <Select
              options={ftOpts.map((o) => ({
                ...o,
                sub: o.meta?.saleable_sqft ? `${sq(o.meta.saleable_sqft)} sq ft` : "no area",
              }))}
              value={pick}
              onChange={setPick}
              allowAdd={false}
              clearable={false}
              placeholder="Flat type…"
              testId="ft-add-type"
            />
          </div>
          <Button
            size="sm"
            variant="outline"
            why={
              !pick
                ? "Pick a flat type first"
                : rows.length >= 50
                  ? "A floor holds up to 50 flats"
                  : undefined
            }
            disabled={!pick || rows.length >= 50}
            onClick={add}
            data-testid="ft-add-row"
          >
            <Plus className="mr-1 h-3.5 w-3.5" />
            Add {Number(count) || 1} × {byId(pick)?.label || "type"}
          </Button>
        </div>
      </div>
      <div className="space-y-2" data-testid="ft-rows">
        {keyed.map(({ k, row: r }, i) => (
          <FlatRowLine
            key={k}
            i={i}
            r={r}
            ft={byId(r.flat_type_id)}
            onSet={(f, v) => setRow(i, f, v)}
            onRemove={() => setRows((a) => a.filter((_, j) => j !== i))}
            canRemove={rows.length > 1}
          />
        ))}
      </div>
      <p className="rounded-lg bg-warm-50 px-3 py-2 text-sm" data-testid="ft-preview">
        <b data-testid="ft-summary">
          {rows.length} flats · {sq(totalSqft)} sq ft total
        </b>
        {rows.length > 0 && (
          <span className="text-txt-muted">
            {" "}
            ·{" "}
            {Object.entries(counts)
              .map(([l, c]) => `${c}×${l}`)
              .join(", ")}
          </span>
        )}
      </p>
      <label className="flex items-start gap-2 text-sm">
        <input
          type="checkbox"
          checked={useDefaults}
          onChange={(e) => setUseDefaults(e.target.checked)}
          className="mt-1"
          data-testid="ft-use-defaults"
        />
        <span>
          Fill the rate from the flat type when applying
          <span className="block text-xs text-txt-muted">
            Every flat always gets its type&apos;s saleable area. Untick to set rates per flat.
          </span>
        </span>
      </label>
      {err && (
        <p className="rounded-md bg-brick-50 px-3 py-2 text-sm text-brick" data-testid="ft-error">
          {err}
        </p>
      )}
      <div className="flex gap-2">
        <Button
          className="bg-ink-950 hover:bg-ink-800"
          why={!valid ? "Type a name and add at least one flat" : undefined}
          disabled={!valid}
          onClick={save}
          data-testid="ft-save"
        >
          Save template
        </Button>
        <Button variant="outline" onClick={onClose} data-testid="ft-cancel">
          Cancel
        </Button>
      </div>
    </div>
  );
}

export default function FloorTemplates() {
  const { can } = useAuth();
  const [items, setItems] = useState(null);
  const load = () =>
    api
      .get("/floor-templates", { params: { include_inactive: true } })
      .then((r) => setItems(r.data.items))
      .catch((e) => toast.error(errMsg(e)));
  useEffect(() => {
    load();
  }, []);
  return (
    <TemplateList
      title="Floor Templates"
      subtitle="One floor's flat mix. Pick it per floor on the Project → Structure tab, or inside a Tower Template."
      items={items}
      testId="floor-templates"
      perm={{
        create: can("masters.floor_plan.create"),
        edit: can("masters.floor_plan.edit"),
        del: can("masters.floor_plan.delete"),
      }}
      onDelete={(t) => api.delete(`/floor-templates/${t.id}`)}
      onRestore={(t) => api.post(`/floor-templates/${t.id}/restore`)}
      reload={load}
      Form={FloorTemplateForm}
      render={(t) => (
        <p className="text-xs text-txt-secondary">
          {t.preview}
          {t.use_type_defaults ? " · fills area & rate from type" : ""}
        </p>
      )}
    />
  );
}
