import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";

const API = process.env.REACT_APP_BACKEND_URL;
const mb = (n) => `${(n / 1048576).toFixed(1)} MB`;
const COPY = {
  ok: ["verified ✓", "text-sage-700"],
  off: ["off (Supabase routing is off)", "text-txt-muted"],
  amber: ["skipped", "text-amber-700"],
  skipped: ["skipped", "text-amber-700"],
  failed: ["failed", "text-brick"],
};

/** 3V-A REQ-736…738: "Last backup: <date time> · <size> · verified ✓", both copies, Download backup now. */
export function NightlyBackup({ py }) {
  const { can } = useAuth();
  const [busy, setBusy] = useState(false);
  const now = async () => {
    setBusy(true);
    try {
      const { data } = await api.post("/admin/backup/now");
      for (let i = 0; i < 300; i += 1) {
        await new Promise((r) => setTimeout(r, 2000));
        const s = (await api.get(`/admin/backup/now/${data.id}`)).data;
        if (s.state === "running") continue;
        if (!s.url) throw new Error(`Backup failed — ${s.reason}`);
        window.open(`${API}${s.url}`, "_blank");
        toast.success("Backup verified — download started (link valid 15 min)");
        return;
      }
    } catch (e) {
      toast.error(e.message?.startsWith("Backup failed") ? e.message : errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  const ok = py?.verified;
  return (
    <div data-testid="ops-nightly-backup" className="mt-3">
      {!py ? (
        <p className="text-sm" data-testid="ops-nightly-backup-none">
          No nightly backup yet
        </p>
      ) : ok ? (
        <p className="text-sm" data-testid="ops-nightly-backup-last">
          Last backup: {new Date(py.finished_at).toLocaleString()} · {mb(py.size)} · verified ✓
        </p>
      ) : (
        <p className="text-sm font-semibold text-brick" data-testid="ops-nightly-backup-failed">
          Backup failed — {py.reason}
        </p>
      )}
      {py?.primary && <CopyLine name="Copy 1 · app storage" c={py.primary} id="primary" />}
      {py?.secondary && <CopyLine name="Copy 2 · Supabase" c={py.secondary} id="secondary" />}
      {can("admin.data.backup") && (
        <Button
          size="sm"
          variant="outline"
          className="mt-2"
          disabled={busy}
          onClick={now}
          data-testid="ops-backup-now"
        >
          {busy ? "Making a verified backup…" : "Download backup now"}
        </Button>
      )}
    </div>
  );
}

function CopyLine({ name, c, id }) {
  const [txt, tone] = c.verified ? COPY.ok : COPY[c.state] || COPY.failed;
  return (
    <p className={`text-xs ${tone}`} data-testid={`ops-backup-copy-${id}`}>
      {name}: {txt}
      {!c.verified && c.reason ? ` — ${c.reason}` : ""}
    </p>
  );
}
