import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { num2 } from "@/lib/format";
import { Button } from "@/components/ui/button";

/** 3T REQ-707…708: preview first, then fill only unbooked flats that have no saleable area (one audit entry). */
export function FillAreasButton({ blockId, onDone }) {
  const [plan, setPlan] = useState(null);
  const [busy, setBusy] = useState(false);
  const preview = async () => {
    setBusy(true);
    try {
      setPlan((await api.get(`/blocks/${blockId}/fill-areas`)).data);
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  const confirm = async () => {
    setBusy(true);
    try {
      const r = (await api.post(`/blocks/${blockId}/fill-areas`)).data;
      toast.success(`${r.filled} flats now have their saleable area`);
      setPlan(null);
      onDone?.();
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  if (!plan)
    return (
      <Button
        variant="soft"
        size="compact"
        disabled={busy}
        onClick={preview}
        data-testid="fill-areas-btn"
      >
        Fill missing saleable areas
      </Button>
    );
  return (
    <div
      className="w-full rounded-xl border border-amber/40 bg-amber2-50 px-4 py-3 text-sm"
      data-testid="fill-areas-preview"
    >
      <p className="font-semibold" data-testid="fill-areas-message">
        {plan.message}
      </p>
      {plan.flats.length > 0 && (
        <p className="mt-1 text-xs text-txt-muted" data-testid="fill-areas-list">
          {plan.flats
            .slice(0, 12)
            .map((f) => `${f.flat_number}: ${num2(f.area)} sq ft`)
            .join(" · ")}
          {plan.flats.length > 12 ? ` · +${plan.flats.length - 12} more` : ""}
        </p>
      )}
      <div className="mt-2 flex gap-2">
        <Button
          size="compact"
          className="bg-ink-950 hover:bg-ink-800"
          why={!plan.will_fill ? "No unbooked flat here is missing its area" : undefined}
          disabled={busy || !plan.will_fill}
          onClick={confirm}
          data-testid="fill-areas-confirm"
        >
          Fill {plan.will_fill} flats
        </Button>
        <Button
          variant="quiet"
          size="compact"
          onClick={() => setPlan(null)}
          data-testid="fill-areas-cancel"
        >
          Cancel
        </Button>
      </div>
    </div>
  );
}
