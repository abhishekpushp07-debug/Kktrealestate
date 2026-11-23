import { useMemo } from "react";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";
import { CostEditor } from "@/pages/masters/FlatCost";

const NOT_SOLD_HERE = ["PARKING", "MAINT", "MAINT_DEPOSIT", "GST", "BOUNCE"];

/** 3P-F: the flat has no saved price → set it here with the SAME editor + endpoint as Masters → Flat cost & parking. */
export function SetFlatPrice({ flat, cost, onSaved }) {
  const { can } = useAuth();
  const { data: cts } = useFetch("/master/charge-types?page_size=100");
  const chargeTypes = useMemo(
    () =>
      (cts?.items || []).filter((c) => c.is_active !== false && !NOT_SOLD_HERE.includes(c.code)),
    [cts],
  );
  if (!flat || !cost || cost.ready || ["Booked", "Blocked", "Sold"].includes(flat.status))
    return null;
  const box = "mt-4 rounded-xl border border-amber/40 bg-amber2-50 px-4 py-3 text-sm";
  if (!cost.saleable_sqft)
    return (
      <p className={box} data-testid="wiz-price-no-area">
        Saleable area missing — set it on the flat type
      </p>
    );
  if (!can("masters.flat.edit"))
    return (
      <p className={box} data-testid="wiz-price-no-perm">
        This flat has no price yet. Ask Accounts or the Owner to set this flat&apos;s price.
      </p>
    );
  return (
    <div className="mt-4 space-y-2" data-testid="wiz-set-price">
      <p className="text-sm font-semibold">Set this flat&apos;s price</p>
      <p className="text-xs text-txt-muted">
        Saved to {flat.flat_number}&apos;s Flat cost record (the same as Masters → Flat cost &amp;
        parking).
      </p>
      <CostEditor flat={cost} chargeTypes={chargeTypes} canEdit onSaved={onSaved} />
    </div>
  );
}
