import { Link } from "react-router-dom";
import { Lock } from "lucide-react";
import { inr } from "@/lib/format";
import { useFetch } from "@/hooks/useList";

/** 3J REQ-386: cost is edited only in Masters → Flat cost & parking; everywhere else it is read-only. */
export function FlatCostReadOnly({ flatId, projectId }) {
  const { data } = useFetch(flatId ? `/flat-cost/${flatId}` : null, [flatId]);
  const t = data?.totals;
  return (
    <div className="mt-6 rounded-xl border border-line p-4" data-testid="flat-cost-readonly">
      <div className="mb-2 flex items-center justify-between">
        <p className="flex items-center gap-1.5 font-semibold text-ink-950">
          <Lock className="h-3.5 w-3.5" /> Flat cost
        </p>
        <Link
          to={`/masters/flat-cost?project=${projectId}&flat=${flatId}`}
          className="text-sm text-[var(--accent)] underline"
          data-testid="flat-cost-open-link"
        >
          Edit in Flat cost
        </Link>
      </div>
      {t ? (
        [
          ["Flat", t.flat],
          ["Parking", t.parking],
          ["Maintenance", t.maintenance],
          ["Other costs", t.others_total],
        ].map(([l, v]) => (
          <div
            key={l}
            className="flex justify-between py-0.5 text-sm"
            data-testid={`flat-cost-ro-${l.toLowerCase().replace(" ", "-")}`}
          >
            <span className="text-txt-secondary">{l}</span>
            <span className="font-mono">{inr(v)}</span>
          </div>
        ))
      ) : (
        <p className="text-sm text-brick" data-testid="flat-cost-ro-not-set">
          Cost not set
        </p>
      )}
      {data && (
        <p className="mt-2 text-xs text-txt-muted" data-testid="flat-cost-ro-ready">
          {data.locked
            ? data.locked_reason
            : data.ready
              ? "Ready for booking"
              : "Not ready for booking"}
        </p>
      )}
    </div>
  );
}
