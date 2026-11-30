import { useState } from "react";
import { toast } from "sonner";
import { KeyRound, LockOpen, Wand2 } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { PinField } from "./StaffFields";

export function SetPinDialog({ user, status, onClose, onDone }) {
  const [pin, setPin] = useState("");
  const [shown, setShown] = useState("");
  const [busy, setBusy] = useState(false);
  const run = async (body) => {
    setBusy(true);
    try {
      const r = await api.post(`/staff/users/${user.id}/pin`, body);
      if (r.data.pin) setShown(r.data.pin);
      else {
        toast.success(`PIN set for ${user.name}. Their sessions have ended.`);
        onClose();
      }
      onDone?.();
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  const unlock = async () => {
    try {
      await api.post(`/staff/users/${user.id}/unlock`, {});
      toast.success(`${user.name} is unlocked`);
      onDone?.();
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <Dialog open={!!user} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="v2 max-h-[85vh] overflow-y-auto" data-testid="set-pin-dialog">
        <DialogHeader>
          <DialogTitle className="font-display text-xl">Set PIN · {user?.name}</DialogTitle>
        </DialogHeader>
        {shown ? (
          <div className="space-y-3" data-testid="set-pin-shown">
            <p className="text-sm text-txt-secondary">
              Give this PIN to {user?.name}. It is shown only now.
            </p>
            <p
              className="rounded-xl bg-warm-100 py-4 text-center font-mono text-3xl tracking-[.4em] text-ink-950"
              data-testid="set-pin-value"
            >
              {shown}
            </p>
            <p className="text-xs text-txt-muted">
              At the next sign-in they must choose their own PIN.
            </p>
            <DialogFooter>
              <Button
                variant="primary"
                className="!h-12 !min-h-[48px]"
                onClick={onClose}
                data-testid="set-pin-done"
              >
                Done
              </Button>
            </DialogFooter>
          </div>
        ) : (
          <div className="space-y-4">
            <p className="text-sm text-txt-secondary">
              Phone {status?.phone || user?.phone || "—"} ·{" "}
              {status?.has_pin ? "has a PIN" : "no PIN yet"}
              {status?.locked ? " · locked after wrong PINs" : ""}. All their sessions end.
            </p>
            <PinField
              label="New 6-digit PIN"
              value={pin}
              onChange={setPin}
              testId="set-pin-input"
            />
            <DialogFooter className="flex-wrap gap-2">
              {status?.locked && (
                <Button
                  variant="soft"
                  className="!h-12 !min-h-[48px]"
                  onClick={unlock}
                  data-testid="set-pin-unlock"
                >
                  <LockOpen className="h-4 w-4" />
                  Unlock
                </Button>
              )}
              <Button
                variant="soft"
                className="!h-12 !min-h-[48px]"
                disabled={busy}
                onClick={() => run({ generate: true })}
                data-testid="set-pin-generate"
              >
                <Wand2 className="h-4 w-4" />
                Generate
              </Button>
              <Button
                variant="primary"
                className="!h-12 !min-h-[48px]"
                why={pin.length !== 6 ? "Enter 6 digits" : undefined}
                disabled={busy || pin.length !== 6}
                onClick={() => run({ pin })}
                data-testid="set-pin-save"
              >
                <KeyRound className="h-4 w-4" />
                Set PIN
              </Button>
            </DialogFooter>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
}
