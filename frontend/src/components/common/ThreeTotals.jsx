import { inr } from "@/lib/format";

/** 3J REQ-440 — the three totals every booking record shows (old-model bookings mapped per REQ-419). */
export function ThreeTotals({ t, testId = "three-totals", dark, compact }) {
  if (!t) return null;
  const rows = [
    ["Total deal value", t.total_deal_value_paise, "deal"],
    ["Total agreement value", t.total_agreement_value_paise, "agreement"],
    ["Total P5 mode", t.total_p5_paise, "p5"],
  ];
  return (
    <div
      className={compact ? "flex flex-col text-xs" : "mt-3 flex flex-wrap gap-x-6 gap-y-1 text-sm"}
      data-testid={testId}
    >
      {rows.map(([l, v, k]) => (
        <span key={k} data-testid={`${testId}-${k}`}>
          <span className={dark ? "text-[#aab4c8]" : "text-txt-muted"}>{l} </span>
          <b className="font-mono">{inr((v || 0) / 100)}</b>
        </span>
      ))}
    </div>
  );
}
