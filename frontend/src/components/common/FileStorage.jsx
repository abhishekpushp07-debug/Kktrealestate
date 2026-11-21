import { HardDrive } from "lucide-react";

const TONE = { ok: "text-txt-secondary", amber: "text-amber-700", red: "text-red-700" };
const gb = (b) => (b / 1024 ** 3).toFixed(2);
const mb = (b) => (b / 1048576).toFixed(1);

/** 3S REQ-465/468: File & media storage used of the 5 GB, by purpose, and the off-cluster copy policy. */
export function FileStorage({ s }) {
  if (!s) return null;
  const off = s.offsite || {};
  return (
    <div className="mt-2 space-y-1 text-sm" data-testid="ops-file-storage">
      <p
        className={`flex items-center gap-1.5 font-medium ${TONE[s.tone]}`}
        data-testid="ops-file-storage-used"
      >
        <HardDrive className="h-3.5 w-3.5" /> File storage used: {gb(s.used_bytes)} of{" "}
        {gb(s.quota_bytes)} GB ({s.percent} %)
        {s.optional_writes_paused &&
          " · backups and re-generated copies paused; uploads still work"}
      </p>
      <ul
        className="ml-5 space-y-0.5 text-xs text-txt-muted"
        data-testid="ops-file-storage-breakdown"
      >
        {s.by_purpose.map((r) => (
          <li key={r.purpose} data-testid={`ops-file-storage-${r.purpose.replace(/\W+/g, "-")}`}>
            {r.purpose}: {mb(r.bytes)} MB
            {r.objects != null ? ` · ${r.objects.toLocaleString("en-IN")} objects` : ""}
          </li>
        ))}
      </ul>
      <p className="text-xs text-txt-muted" data-testid="ops-offsite-policy">
        Off-cluster copy ({off.policy === "weekly" ? "weekly + after Start fresh" : "by hand"}):
        last{" "}
        {off.last?.copied_at
          ? `${new Date(off.last.copied_at).toLocaleString("en-IN")} · ${mb(off.last.bytes || 0)} MB`
          : "none"}{" "}
        · next{" "}
        {off.next && off.next.includes("T")
          ? new Date(off.next).toLocaleDateString("en-IN")
          : off.next}
      </p>
    </div>
  );
}
