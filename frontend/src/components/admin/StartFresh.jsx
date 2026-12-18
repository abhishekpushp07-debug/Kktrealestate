import { useEffect, useState } from "react";
import { Eraser } from "lucide-react";
import { toast } from "sonner";
import api from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const LABEL = {
  bookings: "Bookings",
  demands: "Bills",
  payments: "Receipts",
  ledger_entries: "Ledger rows",
  generated_documents: "Documents",
  letter_queue: "Queued letters",
  messages: "Messages",
  notifications: "Notifications",
  refunds: "Refunds",
  reminders: "Reminders",
  service_requests: "Service requests",
  waivers: "Waivers",
  flats_to_available: "Flats back to Available",
};

/** 3J REQ-418: Super Admin "Start fresh — remove all bookings" (backup first, typed confirmation). */
export function StartFresh() {
  const [d, setD] = useState(null);
  const [typed, setTyped] = useState("");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(null);
  useEffect(() => {
    api
      .get("/admin/start-fresh")
      .then((r) => setD(r.data))
      .catch(() => {});
  }, [done]);
  if (!d) return null;
  const ok = typed === d.confirm_text && reason.trim().length >= 3;
  const run = async () => {
    setBusy(true);
    try {
      const r = await api.post("/admin/start-fresh", { confirm: typed, reason });
      setDone(r.data);
      setTyped("");
      toast.success("All bookings removed — backup taken first");
    } catch (e) {
      toast.error(e?.response?.data?.error?.message || "Start fresh failed");
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="card space-y-4" data-testid="start-fresh-card">
      <div>
        <h2 className="flex items-center gap-2 font-semibold text-ink-950">
          <Eraser className="h-4 w-4" /> Start fresh — remove all bookings
        </h2>
        <p className="text-sm text-txt-secondary" data-testid="start-fresh-backup-note">
          A full backup is taken automatically before anything is removed. Projects, flats, costs,
          customers and masters stay.
        </p>
      </div>
      <dl
        className="grid grid-cols-2 gap-2 text-sm sm:grid-cols-3"
        data-testid="start-fresh-counts"
      >
        {Object.entries(d.counts).map(([k, v]) => (
          <div
            key={k}
            className="rounded-lg border border-warm-200 px-3 py-2"
            data-testid={`start-fresh-count-${k}`}
          >
            <dt className="text-xs text-txt-muted">{LABEL[k] || k}</dt>
            <dd className="font-semibold tabular-nums">{v.toLocaleString("en-IN")}</dd>
          </div>
        ))}
      </dl>
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="text-sm">
          Reason
          <Input
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            data-testid="start-fresh-reason"
          />
        </label>
        <label className="text-sm">
          Type <span className="font-mono font-semibold">{d.confirm_text}</span> to confirm
          <Input
            value={typed}
            onChange={(e) => setTyped(e.target.value)}
            data-testid="start-fresh-confirm-input"
          />
        </label>
      </div>
      <Button
        variant="destructive"
        onClick={run}
        why={!ok ? `Type "${d.confirm_text}" exactly and give a reason` : undefined}
        disabled={!ok || busy}
        data-testid="start-fresh-run"
      >
        {busy ? "Backing up and removing…" : "Start fresh"}
      </Button>
      {done && (
        <div
          className="rounded-lg border border-warm-200 p-3 text-sm"
          data-testid="start-fresh-result"
        >
          <p className="font-semibold">Done. Backup: {done.backup || "—"}</p>
          <p className="text-txt-secondary">
            Removed:{" "}
            {Object.entries(done.removed || {})
              .map(([k, v]) => `${LABEL[k] || k} ${v}`)
              .join(" · ")}
          </p>
        </div>
      )}
    </div>
  );
}
