import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import api, { errMsg } from "@/lib/api";

export function CompanyActions({ c, onChanged }) {
  const [mode, setMode] = useState(null);
  const [reason, setReason] = useState("");
  const [pin, setPin] = useState("");
  const [busy, setBusy] = useState(false);
  const run = async (path, body) => {
    setBusy(true);
    try {
      const { data } = await api.post(`/platform/companies/${c.id}/${path}`, body);
      if (data.temp_pin) setPin(data.temp_pin);
      else setMode(null);
      toast.success("Done");
      onChanged();
    } catch (err) {
      toast.error(errMsg(err, "Could not do that"));
    } finally {
      setBusy(false);
    }
  };
  const close = () => (setMode(null), setPin(""), setReason(""));
  if (c.is_home) return <span className="text-xs text-txt-muted">Home company</span>;
  return (
    <div className="flex flex-wrap gap-2" data-testid={`platform-actions-${c.code}`}>
      {c.status === "Suspended" ? (
        <Button
          size="compact"
          variant="soft"
          disabled={busy}
          onClick={() => run("reactivate")}
          data-testid={`platform-reactivate-${c.code}`}
        >
          Reactivate
        </Button>
      ) : (
        <Button
          size="compact"
          variant="soft"
          onClick={() => setMode("suspend")}
          data-testid={`platform-suspend-${c.code}`}
        >
          Suspend
        </Button>
      )}
      <Button
        size="compact"
        variant="soft"
        onClick={() => setMode("pin")}
        data-testid={`platform-reset-pin-${c.code}`}
      >
        Reset Owner PIN
      </Button>
      <Dialog open={!!mode} onOpenChange={(o) => !o && close()}>
        <DialogContent data-testid="platform-action-dialog">
          <DialogHeader>
            <DialogTitle>
              {mode === "suspend" ? `Suspend ${c.name}?` : `Reset the Owner PIN of ${c.name}?`}
            </DialogTitle>
          </DialogHeader>
          {mode === "suspend" && (
            <textarea
              className="input min-h-[90px]"
              placeholder="Reason (shown in the platform log and the company's history)"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              data-testid="platform-suspend-reason"
            />
          )}
          {mode === "pin" && pin && (
            <p className="rounded-xl bg-amber-50 p-4 text-sm" data-testid="platform-temp-pin">
              Temporary PIN (shown once): <b className="text-lg tracking-[.3em]">{pin}</b>
            </p>
          )}
          {mode === "pin" && !pin && (
            <p className="text-sm text-txt-secondary">
              All of the Owner's sessions end; they set a new PIN at next sign-in.
            </p>
          )}
          <DialogFooter>
            {mode === "suspend" && (
              <Button
                why={reason.trim().length < 3 ? "Write a reason first" : undefined}
                disabled={busy || reason.trim().length < 3}
                onClick={() => run("suspend", { reason })}
                data-testid="platform-suspend-confirm"
              >
                Suspend now
              </Button>
            )}
            {mode === "pin" && !pin && (
              <Button
                disabled={busy}
                onClick={() => run("reset-owner-pin")}
                data-testid="platform-reset-pin-confirm"
              >
                Reset PIN
              </Button>
            )}
            {pin && (
              <Button onClick={close} data-testid="platform-temp-pin-close">
                Done
              </Button>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
