import { useEffect, useState } from "react";
import { ShieldAlert } from "lucide-react";
import { toast } from "sonner";
import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

/** First-launch reset: shown only while this production database is a copy of the preview. */
export function FirstLaunchReset() {
  const [d, setD] = useState(null);
  const [typed, setTyped] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    api
      .get("/admin/first-launch")
      .then((r) => setD(r.data))
      .catch(() => {});
  }, []);
  if (!d?.available) return null;
  const run = async () => {
    setBusy(true);
    try {
      const r = await api.post("/admin/first-launch-reset", { phrase: typed });
      toast.success(
        `Clean start ready — ${r.data.collections_dropped} preview collections removed. Sign in again.`,
      );
      setTimeout(() => window.location.assign("/login"), 1500);
    } catch (e) {
      toast.error(e?.response?.data?.detail || "Reset failed — you can run it again");
      setBusy(false);
    }
  };
  return (
    <div className="card border-brick/40 !p-5" data-testid="first-launch-card">
      <p className="flex items-center gap-2 font-semibold text-brick">
        <ShieldAlert className="h-4 w-4" /> First-launch reset
      </p>
      <p className="mt-2 text-sm text-txt-secondary">
        {d.message}. This removes everything copied from the preview in this database and starts
        clean: company shell, roles, your owner login and the reference lists. Other databases are
        not touched.
      </p>
      <label className="mt-3 block text-xs text-txt-muted" htmlFor="first-launch-phrase">
        Type <b>{d.phrase}</b> to confirm
      </label>
      <div className="mt-1 flex flex-wrap gap-2">
        <Input
          id="first-launch-phrase"
          value={typed}
          onChange={(e) => setTyped(e.target.value)}
          className="max-w-xs"
          data-testid="first-launch-phrase"
        />
        <Button
          variant="destructive"
          why={typed !== d.phrase ? `Type ${d.phrase} exactly` : undefined}
          disabled={busy || typed !== d.phrase}
          onClick={run}
          data-testid="first-launch-run"
        >
          {busy ? "Resetting…" : "First-launch reset"}
        </Button>
      </div>
    </div>
  );
}
