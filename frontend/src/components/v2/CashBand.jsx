import { ShieldAlert } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";

const TONE = {
  green: "border-emerald-600/30 bg-emerald-50 text-emerald-900",
  amber: "border-amber-500/40 bg-amber-50 text-amber-900",
  red: "border-red-600/40 bg-red-50 text-red-900",
};
const BAR = { green: "bg-emerald-600", amber: "bg-amber-500", red: "bg-red-600" };

// MC4 REQ-1062: Standard English companies only; KKT never fetches or shows it.
export function CashBand({ bookingId, band: given, refresh = 0, testId = "cash-band" }) {
  const { user } = useAuth();
  const on = user?.wording === "standard_english" && !given && bookingId;
  const { data } = useFetch(on ? `/bookings/${bookingId}/cash-band?r=${refresh}` : null);
  const b = given || data;
  if (user?.wording !== "standard_english" || !b?.enabled) return null;
  return (
    <div
      role="status"
      data-testid={testId}
      data-tone={b.tone}
      className={`rounded-xl border px-4 py-3 text-left text-sm ${TONE[b.tone]}`}
    >
      <p className="flex items-start gap-2 font-semibold" data-testid={`${testId}-line`}>
        <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
        <span>{b.line}</span>
      </p>
      <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-black/10" aria-hidden>
        <div
          className={`h-full ${BAR[b.tone]}`}
          style={{ width: `${Math.min(100, b.percent)}%` }}
        />
      </div>
      <p className="mt-2 text-xs opacity-80" data-testid={`${testId}-note`}>
        {b.note}
      </p>
    </div>
  );
}

export function CashNotice({ text }) {
  if (!text) return null;
  return (
    <p
      role="alert"
      data-testid="cash-limit-notice"
      className="rounded-xl border border-red-600/40 bg-red-50 px-4 py-3 text-left text-sm font-semibold text-red-900"
    >
      {text}
    </p>
  );
}
