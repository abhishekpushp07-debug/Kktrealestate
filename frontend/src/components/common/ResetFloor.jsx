import { History } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { fmtDate } from "@/lib/format";

// LR2a: after a Launch reset, activity lists open on "since the reset"; "Show older" reveals the rest (display only).
export function useResetFloor(sp, setSp, explicitFrom) {
  const { user } = useAuth();
  const at = user?.launch_reset_at;
  const older = sp.get("older") === "1";
  const floor = at && !older && !explicitFrom ? at : undefined;
  const toggle = (v) => {
    const n = new URLSearchParams(sp);
    if (v) n.set("older", "1");
    else n.delete("older");
    setSp(n, { replace: true });
  };
  const chip =
    at && !explicitFrom ? (
      <ResetChip at={at} older={older} onOlder={() => toggle(true)} onSince={() => toggle(false)} />
    ) : null;
  return { floor, chip };
}

function ResetChip({ at, older, onOlder, onSince }) {
  return (
    <div
      className="inline-flex flex-wrap items-center gap-2 rounded-full border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs text-amber-900"
      data-testid="reset-floor-chip"
    >
      <History size={14} />
      {older ? (
        <>
          <span>Showing all history, also before the launch reset on {fmtDate(at)}</span>
          <button
            type="button"
            className="font-semibold underline"
            onClick={onSince}
            data-testid="reset-floor-since"
          >
            Since reset only
          </button>
        </>
      ) : (
        <>
          <span data-testid="reset-floor-label">Since launch reset on {fmtDate(at)}</span>
          <span aria-hidden>·</span>
          <button
            type="button"
            className="font-semibold underline"
            onClick={onOlder}
            data-testid="reset-floor-show-older"
          >
            Show older
          </button>
        </>
      )}
    </div>
  );
}
