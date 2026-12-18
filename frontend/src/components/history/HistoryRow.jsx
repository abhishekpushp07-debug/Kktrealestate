import { ChevronRight, LogIn, LogOut, ShieldAlert } from "lucide-react";

const TONE = {
  created: "bg-emerald-50 text-emerald-800",
  deleted: "bg-red-50 text-red-800",
  voided: "bg-red-50 text-red-800",
  cancelled: "bg-amber-50 text-amber-800",
  status: "bg-amber-50 text-amber-800",
  permission: "bg-indigo-50 text-indigo-800",
  login: "bg-sky-50 text-sky-800",
};

export const personTag = (p = {}) => [p.name, p.role, p.phone, p.code].filter(Boolean).join(" · ");

function LoginIcon({ row }) {
  if (row.kind !== "login") return null;
  const I = row.action.startsWith("Signed out")
    ? LogOut
    : row.action.startsWith("Sign-in failed")
      ? ShieldAlert
      : LogIn;
  return <I className="h-3.5 w-3.5" />;
}

export function Changes({ changes, testId }) {
  if (!changes?.length) return null;
  return (
    <ul className="mt-1 space-y-0.5 text-xs" data-testid={testId}>
      {changes.map((c) => (
        <li key={`${c.field}-${c.label}-${String(c.new)}`} className="break-words">
          <span className="font-semibold text-txt-secondary">{c.label}: </span>
          {c.old != null && (
            <span className="text-brick line-through decoration-brick/40">{String(c.old)}</span>
          )}
          {c.old != null && <span className="mx-1 text-txt-secondary">→</span>}
          <span className="font-semibold text-sage">{String(c.new)}</span>
        </li>
      ))}
    </ul>
  );
}

export function HistoryRow({ row, onOpen }) {
  const more = row.changes_total - row.changes.length;
  return (
    <button
      type="button"
      onClick={onOpen}
      className="group flex w-full items-start gap-3 px-4 py-3 text-left transition-colors hover:bg-ink-50/60"
      data-testid={`history-row-${row.id}`}
    >
      <div className="w-36 shrink-0 text-xs text-txt-secondary" data-testid="history-row-time">
        {row.at_ist}
        {row.archived && <div className="mt-0.5 text-[10px] uppercase tracking-wide">archived</div>}
      </div>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="font-semibold" data-testid="history-row-person">
            {personTag(row.person)}
          </span>
          <span
            className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs ${TONE[row.kind] || "bg-ink-50"}`}
          >
            <LoginIcon row={row} />
            {row.action}
          </span>
          {row.kind !== "login" && (
            <span className="text-xs text-txt-secondary" data-testid="history-row-record">
              {row.module} · {row.record.label}
            </span>
          )}
        </div>
        <Changes changes={row.changes} testId="history-row-changes" />
        {more > 0 && <div className="mt-0.5 text-xs text-txt-secondary">+{more} more</div>}
      </div>
      <ChevronRight className="mt-1 h-4 w-4 shrink-0 text-txt-secondary opacity-0 transition-opacity group-hover:opacity-100" />
    </button>
  );
}
