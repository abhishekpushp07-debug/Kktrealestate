import { useState } from "react";
import { MasterEditNote } from "@/components/common/MasterEditNote";
import { AmountInput } from "@/components/common/AmountInput";
import { AlertTriangle } from "lucide-react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { inr, num2 } from "@/lib/format";
import { lumpSum } from "@/lib/money";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Field } from "@/components/v2";
import { Button } from "@/components/ui/button";
import { FlatTypeMore } from "./FlatTypeMore";

const FACINGS = ["N", "S", "E", "W", "NE", "NW", "SE", "SW"];
const codeOf = (name) =>
  name
    .toUpperCase()
    .replace(/[^A-Z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 30);
const blank = (v) => v === "" || v == null;

const initial = (item) =>
  item
    ? {
        ...item,
        rooms: (item.rooms || []).map((r) => ({ ...r })),
        areas: (item.areas || []).map((a) => ({ ...a })),
        spec_item_ids: item.spec_item_ids || [],
        // 3T REQ-699: an older type shows its old SBU area row as the saleable area
        default_saleable_sqft: item.default_saleable_sqft ?? item.saleable_sqft ?? "",
        price_mode: item.base_price && blank(item.base_rate_per_sqft) ? "fixed" : "rate",
      }
    : {
        name: "",
        code: "",
        bhk: 2,
        facing: null,
        description: "",
        rooms: [],
        areas: [],
        base_rate_per_sqft: "",
        base_price: "",
        default_saleable_sqft: "",
        price_mode: "rate",
        spec_item_ids: [],
      };

/** 3T REQ-692…702: Name, BHK, Saleable area and an optional price; everything else under "More details". */
export function FlatTypeForm({ item, open, onOpenChange, onSaved }) {
  const [form, setForm] = useState(() => initial(item));
  const [codeTouched, setCodeTouched] = useState(!!item);
  const [busy, setBusy] = useState(false);
  const [formErr, setFormErr] = useState(null);
  const [hierarchyError, setHierarchyError] = useState(null);
  const set = (k, v) => {
    setFormErr(null);
    setForm((f) => ({ ...f, [k]: v }));
  };
  const area = Number(form.default_saleable_sqft) || 0;
  const rateMode = form.price_mode === "rate";
  const lump = rateMode ? lumpSum(form.base_rate_per_sqft, area) : null;
  const perSqft = !rateMode && form.base_price && area ? Number(form.base_price) / area : null;
  // 3T REQ-700: an older type whose saved price is not rate × area
  const mismatch =
    item && item.base_price && !blank(item.base_rate_per_sqft) && rateMode && lump != null
      ? Math.round(Number(item.base_price)) !== lump
      : false;

  const submit = async (e) => {
    e.preventDefault();
    const areas = form.areas.filter((a) => a.area_type_id || a.value_sqft !== "");
    const rooms = form.rooms.filter((r) => r.room_type_id || r.label || r.length_ft || r.width_ft);
    const msg = !form.name.trim()
      ? "Enter the flat type name"
      : !(area > 0)
        ? "Enter the saleable area (sq ft)"
        : areas.some((a) => !a.area_type_id || a.value_sqft === "")
          ? "Each area row needs an area type and sq ft — or remove the row"
          : rooms.some((r) => !r.room_type_id || !r.label || !r.length_ft || !r.width_ft)
            ? "Each room needs a type, a label, length and width — or remove the room"
            : hierarchyError;
    setFormErr(msg);
    if (msg) return;
    setBusy(true);
    const payload = {
      version: item?.version,
      name: form.name.trim(),
      code: (form.code || codeOf(form.name)).toUpperCase(),
      bhk: Number(form.bhk),
      facing: form.facing || null,
      description: form.description || null,
      spec_item_ids: form.spec_item_ids,
      rooms: rooms.map((r) => ({
        room_type_id: r.room_type_id,
        label: r.label,
        length_ft: Number(r.length_ft),
        width_ft: Number(r.width_ft),
        area_sqft: Number(r.area_sqft) || null,
      })),
      areas: areas.map((a) => ({ area_type_id: a.area_type_id, value_sqft: Number(a.value_sqft) })),
      default_saleable_sqft: area,
      base_rate_per_sqft:
        rateMode && !blank(form.base_rate_per_sqft) ? Number(form.base_rate_per_sqft) : null,
      base_price: !rateMode && !blank(form.base_price) ? Number(form.base_price) : null,
    };
    try {
      item
        ? await api.patch(`/master/flat-types/${item.id}`, payload)
        : await api.post("/master/flat-types", payload);
      toast.success(
        item
          ? `Existing flats keep their area and price. New flats will use ${num2(area)} sq ft.`
          : "Flat type created",
      );
      onSaved();
      onOpenChange(false);
    } catch (err) {
      setFormErr(errMsg(err));
    } finally {
      setBusy(false);
    }
  };
  const inp = "input !h-10";
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent
        className="v2 w-full overflow-y-auto bg-warm-50 sm:max-w-3xl"
        data-testid="flat-type-form-sheet"
      >
        <SheetHeader>
          <p className="label">Flat type</p>
          <SheetTitle className="font-display text-2xl">
            {item ? `Edit ${item.name}` : "New flat type"}
          </SheetTitle>
        </SheetHeader>
        <MasterEditNote item={item} />
        <form onSubmit={submit} noValidate className="mt-6 space-y-6">
          <section
            className="rounded-2xl border border-warm-200 bg-warm-50/40 p-5"
            data-testid="ft-main-section"
          >
            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              <Field label="Name" required className="col-span-2">
                <input
                  className={inp}
                  value={form.name}
                  onChange={(e) => {
                    const v = e.target.value;
                    setForm((f) => ({ ...f, name: v, code: codeTouched ? f.code : codeOf(v) }));
                  }}
                  placeholder="2BHK East"
                  data-testid="ft-name-input"
                />
              </Field>
              <Field label="Code" hint="Filled from the name">
                <input
                  className={inp}
                  value={form.code}
                  onChange={(e) => {
                    setCodeTouched(true);
                    set("code", e.target.value.toUpperCase());
                  }}
                  data-testid="ft-code-input"
                />
              </Field>
              <Field label="BHK" required>
                <input
                  className={inp}
                  type="number"
                  step="0.5"
                  min={0}
                  value={form.bhk}
                  onChange={(e) => set("bhk", e.target.value)}
                  data-testid="ft-bhk-input"
                />
              </Field>
              <Field label="Saleable area (sq ft)" required className="col-span-2">
                <input
                  className={inp}
                  type="number"
                  min={0}
                  step="0.01"
                  value={form.default_saleable_sqft}
                  onChange={(e) => set("default_saleable_sqft", e.target.value)}
                  placeholder="1250"
                  data-testid="ft-saleable-input"
                />
              </Field>
              <Field label="Price (optional)" className="col-span-2">
                <div className="flex gap-2" data-testid="ft-price-mode">
                  {[
                    ["rate", "Rate per sq ft"],
                    ["fixed", "Fixed amount"],
                  ].map(([k, l]) => (
                    <button
                      key={k}
                      type="button"
                      onClick={() => set("price_mode", k)}
                      className={
                        "h-10 flex-1 rounded-lg border px-3 text-sm font-semibold transition-colors " +
                        (form.price_mode === k
                          ? "border-ink-950 bg-ink-950 text-warm-50"
                          : "border-warm-200 bg-white text-txt-secondary hover:border-gold")
                      }
                      data-testid={`ft-price-mode-${k}`}
                    >
                      {l}
                    </button>
                  ))}
                </div>
              </Field>
              <Field
                label={rateMode ? "Rate ₹ per sq ft" : "Fixed amount ₹"}
                className="col-span-2"
              >
                {rateMode ? (
                  <input
                    className={inp}
                    type="number"
                    min={0}
                    step="0.01"
                    value={form.base_rate_per_sqft ?? ""}
                    onChange={(e) => set("base_rate_per_sqft", e.target.value)}
                    data-testid="ft-rate-input"
                  />
                ) : (
                  <AmountInput
                    className={inp}
                    min={0}
                    value={form.base_price ?? ""}
                    onChange={(e) => set("base_price", e.target.value)}
                    data-testid="ft-price-input"
                  />
                )}
              </Field>
              <div className="col-span-2 flex items-end" data-testid="ft-lump-sum">
                {rateMode && lump != null && (
                  <p className="text-sm text-ink-950">
                    Lump sum <b className="font-display text-lg tabular-nums">{inr(lump)}</b>{" "}
                    <span className="text-txt-muted">(rate × saleable area)</span>
                  </p>
                )}
                {rateMode && !blank(form.base_rate_per_sqft) && !area && (
                  <p className="text-sm text-brick">Add the saleable area to calculate</p>
                )}
                {perSqft != null && (
                  <p className="text-sm text-txt-secondary" data-testid="ft-per-sqft">
                    ≈ {inr(perSqft)} per sq ft
                  </p>
                )}
              </div>
            </div>
            {mismatch && (
              <p
                className="mt-4 flex items-center gap-1.5 rounded-lg bg-amber2-50 px-3 py-2 text-sm text-ink-950"
                role="alert"
                data-testid="ft-price-mismatch"
              >
                <AlertTriangle className="h-4 w-4 text-amber" />
                Saved price {inr(item.base_price)} differs from rate × area {inr(lump)}. Saving will
                use {inr(lump)}.
              </p>
            )}
          </section>
          <FlatTypeMore
            form={form}
            set={set}
            setForm={setForm}
            facings={FACINGS}
            onHierarchy={setHierarchyError}
          />
          <div
            className={
              "sticky bottom-0 -mx-6 flex items-center justify-between gap-4 border-t " +
              "border-warm-200 bg-warm-50/95 px-6 py-4 backdrop-blur"
            }
          >
            {formErr ? (
              <p className="text-sm font-semibold text-brick" data-testid="ft-form-error">
                {formErr}
              </p>
            ) : (
              <span />
            )}
            <Button type="submit" disabled={busy} variant="primary" data-testid="ft-form-submit">
              {item ? "Save changes" : "Create flat type"}
            </Button>
          </div>
        </form>
      </SheetContent>
    </Sheet>
  );
}
