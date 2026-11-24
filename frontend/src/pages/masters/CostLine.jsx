import { inr } from "@/lib/format";
import { mulRound } from "@/lib/money";
import { AmountInput } from "@/components/common/AmountInput";
import { Input } from "@/components/ui/input";

/** Same rule as the server's price_model.line_amount: per sq ft → rate × area to the rupee (half-up). */
export const lineTotal = (l, area) => {
  if (!l) return 0;
  if (l.mode === "per_sqft")
    return area && l.rate !== "" && l.rate != null ? mulRound(l.rate, area) : 0;
  return Math.round(Number(l.amount) || 0);
};

const NO_AREA = "Add the saleable area to calculate";

/** One cost line: Per sq ft ⇄ Fixed amount. Typing the rate fills the total; typing the total fills the rate (2 decimals). */
export function CostLineEditor({ n, title, sub, line, area, ro, onChange, testId, compact, gst }) {
  const l = line || { mode: "fixed" };
  const total = lineTotal(l, area);
  const waiting = l.mode === "per_sqft" && !area && l.rate !== "" && l.rate != null; // 3T REQ-716: never ₹0
  const typeTotal = (v) => onChange({ ...l, mode: "fixed", amount: v });
  const typeRate = (v) => onChange({ ...l, mode: "per_sqft", rate: v });
  const body = (
    <div className="flex flex-wrap items-center gap-2">
      <label className="text-xs text-txt-muted">
        Per sq ft ₹
        <Input
          type="number"
          min="0"
          step="0.01"
          className="mt-0.5 !h-9 w-28"
          disabled={ro}
          value={
            l.mode === "per_sqft" ? (l.rate ?? "") : area && total ? (total / area).toFixed(2) : ""
          }
          onChange={(e) => typeRate(e.target.value)}
          data-testid={`${testId}-rate`}
        />
      </label>
      <label className="text-xs text-txt-muted">
        Fixed amount ₹
        <AmountInput
          className="input mt-0.5 !h-9 w-36"
          disabled={ro}
          value={l.mode === "fixed" ? (l.amount ?? "") : total ? String(total) : ""}
          onChange={(e) => typeTotal(e.target.value)}
          data-testid={`${testId}-amount`}
        />
      </label>
      <span className="text-xs text-txt-muted" data-testid={`${testId}-mode`}>
        {l.mode === "per_sqft"
          ? area && total
            ? `₹${l.rate}/sq ft × ${area} sq ft = ${inr(total)}`
            : "stored per sq ft"
          : "stored as a fixed amount"}
      </span>
      {gst && (
        <label
          className="flex items-center gap-1.5 text-xs text-txt-muted"
          data-testid={`${testId}-gst`}
        >
          <input
            type="checkbox"
            disabled={ro}
            checked={!!l.gst_on}
            onChange={(e) => onChange({ ...l, gst_on: e.target.checked })}
            data-testid={`${testId}-gst-on`}
          />
          GST at booking
          {l.gst_on && (
            <Input
              type="number"
              min="0"
              max="28"
              step="0.5"
              className="!h-7 w-16"
              disabled={ro}
              value={l.gst_percent ?? 18}
              onChange={(e) =>
                onChange({
                  ...l,
                  gst_percent: e.target.value === "" ? null : Number(e.target.value),
                })
              }
              data-testid={`${testId}-gst-rate`}
            />
          )}
          {l.gst_on && "%"}
        </label>
      )}
      {!area && l.mode === "per_sqft" && (
        <span className="text-xs text-brick" data-testid={`${testId}-no-area`}>
          {NO_AREA}
        </span>
      )}
    </div>
  );
  if (compact) return body;
  return (
    <div className="rounded-xl border border-line p-4" data-testid={testId}>
      <div className="mb-2 flex items-baseline justify-between">
        <p className="font-semibold text-ink-950">
          {n} {title}{" "}
          {sub && <span className="ml-2 text-xs font-normal text-txt-muted">{sub}</span>}
        </p>
        <span className="font-mono text-sm" data-testid={`${testId}-total`}>
          {waiting ? NO_AREA : inr(total)}
        </span>
      </div>
      {body}
    </div>
  );
}
