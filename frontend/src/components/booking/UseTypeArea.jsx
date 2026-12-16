import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const fmt = (a) => Number(a).toLocaleString("en-IN");

/** 3T REQ-712…713: no saleable area → one click copies the flat type's; no area anywhere → type it here. */
export function UseTypeArea({ flat, cost, onSaved, className }) {
  const { can } = useAuth();
  const [busy, setBusy] = useState(false);
  const [typed, setTyped] = useState("");
  const area = cost?.type_saleable_sqft;
  const typeName = cost?.flat_type_name || flat.flat_type_code;
  const save = async (v) => {
    setBusy(true);
    try {
      const { version } = (await api.get(`/flats/${flat.id}`)).data; // the flats PATCH needs the current version
      await api.patch(`/flats/${flat.id}`, { saleable_sqft: Number(v), version });
      toast.success(`${flat.flat_number}: saleable area set to ${fmt(v)} sq ft`);
      onSaved?.();
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  if (!can("masters.flat.edit"))
    return (
      <p className={className} data-testid="wiz-price-no-area">
        This flat has no saleable area yet — ask Accounts or the Owner to set it.
      </p>
    );
  if (area)
    return (
      <div className={className} data-testid="wiz-price-no-area">
        <p>This flat has no saleable area yet.</p>
        <Button
          size="compact"
          className="mt-2 bg-ink-950 hover:bg-ink-800"
          disabled={busy}
          onClick={() => save(area)}
          data-testid="wiz-use-type-area"
        >
          Use {fmt(area)} sq ft from flat type {typeName}
        </Button>
      </div>
    );
  return (
    <div className={className} data-testid="wiz-price-no-area">
      <p>This flat and its flat type have no saleable area yet.</p>
      <div className="mt-2 flex flex-wrap items-end gap-2">
        <label className="text-xs text-txt-muted">
          Saleable area (sq ft)
          <Input
            type="number"
            min="0"
            step="0.01"
            className="mt-0.5 !h-9 w-36"
            value={typed}
            onChange={(e) => setTyped(e.target.value)}
            data-testid="wiz-area-input"
          />
        </label>
        <Button
          size="compact"
          className="bg-ink-950 hover:bg-ink-800"
          why={!(Number(typed) > 0) ? "Type the saleable area first" : undefined}
          disabled={busy || !(Number(typed) > 0)}
          onClick={() => save(typed)}
          data-testid="wiz-area-save"
        >
          Save area to {flat.flat_number}
        </Button>
      </div>
    </div>
  );
}
