import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";

const mb = (n) => `${(n / 1048576).toFixed(1)} MB`;
const ist = (s) =>
  `${new Date(s).toLocaleString("en-IN", { timeZone: "Asia/Kolkata", dateStyle: "medium", timeStyle: "short" })} IST`;

/** B4 REQ-976…982: the Supabase copy line, storage / days-kept warnings, and "Back up to Supabase now". */
export function SupabaseBackup({ off, sec }) {
  const [run, setRun] = useState(null);
  const s = run?.secondary || sec;
  return (
    <div data-testid="ops-supabase-backup" className="mt-3 border-t border-line pt-3">
      <SupabaseLine off={off} sec={s} />
      {s?.storage_warn && (
        <p className="text-xs font-semibold text-amber-700" data-testid="ops-supabase-storage-warn">
          {s.storage_warn}
        </p>
      )}
      {off && (
        <p
          className={`text-xs ${off.kept_short ? "font-semibold text-amber-700" : "text-txt-muted"}`}
          data-testid="ops-supabase-kept"
        >
          Supabase keeps {off.kept_days ?? 0} days · {off.plan} · {off.storage_pct}% used
        </p>
      )}
      <BackupNow onDone={setRun} />
    </div>
  );
}

function SupabaseLine({ off, sec }) {
  if (sec?.state === "failed")
    return (
      <p className="text-sm font-semibold text-brick" data-testid="ops-supabase-failed">
        Supabase copy failed — {sec.reason}
      </p>
    );
  if (sec?.state === "skipped")
    return (
      <p className="text-sm font-semibold text-amber-700" data-testid="ops-supabase-skipped">
        Supabase copy skipped — {sec.reason}
      </p>
    );
  const v = sec?.verified ? sec : off?.last;
  if (!v)
    return (
      <p className="text-sm text-txt-muted" data-testid="ops-supabase-none">
        No Supabase copy yet
      </p>
    );
  return (
    <p className={`text-sm ${off?.stale ? "text-amber-700" : ""}`} data-testid="ops-supabase-last">
      Supabase copy: {ist(v.at)} · {mb(v.size)} · {v.n_parts ?? 1}{" "}
      {v.n_parts === 1 ? "part" : "parts"} · verified ✓
    </p>
  );
}

function BackupNow({ onDone }) {
  const { can } = useAuth();
  const [p, setP] = useState(null);
  if (!can("admin.data.backup")) return null;
  const go = async () => {
    setP({ pct: 0, stage: "Starting" });
    try {
      const { data } = await api.post("/admin/backup/supabase-now");
      for (let i = 0; i < 900; i += 1) {
        await new Promise((r) => setTimeout(r, 2000));
        const s = (await api.get(`/admin/backup/now/${data.id}`)).data;
        if (s.state === "running") {
          setP(s.progress || { pct: 0, stage: "Starting" });
          continue;
        }
        onDone(s);
        if (s.verified && s.secondary?.verified) toast.success("Backup verified ✓ in both stores");
        else
          toast.error(
            `Backup finished with a problem — ${s.secondary?.reason || s.reason || "see System Health"}`,
          );
        return;
      }
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setP(null);
    }
  };
  return (
    <div className="mt-2">
      <Button
        size="sm"
        variant="outline"
        why={p ? "A backup is running" : undefined}
        disabled={!!p}
        onClick={go}
        data-testid="ops-backup-supabase-now"
      >
        {p ? "Backing up…" : "Back up to Supabase now"}
      </Button>
      {p && (
        <div className="mt-2 max-w-sm" data-testid="ops-backup-supabase-progress">
          <div className="h-2 overflow-hidden rounded-full bg-line">
            <div
              className="h-full bg-sage-700 transition-[width] duration-500"
              style={{ width: `${p.pct}%` }}
            />
          </div>
          <p className="mt-1 text-xs text-txt-muted">
            {p.stage} · {p.pct}%
          </p>
        </div>
      )}
    </div>
  );
}
