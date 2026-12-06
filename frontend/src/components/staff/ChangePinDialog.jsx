import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg, tokens } from "@/lib/api";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { PinField } from "./StaffFields";

const EMPTY = { current_pin: "", new_pin: "", confirm_pin: "" };

export function ChangePinDialog({ open, onOpenChange }) {
  const [f, setF] = useState(EMPTY);
  const [busy, setBusy] = useState(false);
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v }));
  const submit = async (e) => {
    e.preventDefault();
    if (f.new_pin !== f.confirm_pin) return toast.error("PINs do not match");
    setBusy(true);
    try {
      const r = await api.post("/auth/staff/change-pin", f);
      tokens.set(r.data.access_token, tokens.csrf); // this session goes on; the others ended
      toast.success("PIN changed. Your other sessions have ended.");
      setF(EMPTY);
      onOpenChange(false);
    } catch (err) {
      toast.error(errMsg(err));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="v2 max-h-[85vh] overflow-y-auto" data-testid="change-pin-dialog">
        <DialogHeader>
          <DialogTitle>Change PIN</DialogTitle>
        </DialogHeader>
        <form onSubmit={submit} className="space-y-4">
          <PinField
            label="Current PIN"
            value={f.current_pin}
            onChange={set("current_pin")}
            testId="change-pin-current"
          />
          <PinField
            label="New PIN"
            value={f.new_pin}
            onChange={set("new_pin")}
            testId="change-pin-next"
          />
          <PinField
            label="Confirm new PIN"
            value={f.confirm_pin}
            onChange={set("confirm_pin")}
            testId="change-pin-confirm"
          />
          <DialogFooter>
            <Button
              type="submit"
              disabled={busy}
              variant="primary"
              className="!h-12 !min-h-[48px]"
              data-testid="change-pin-submit"
            >
              Save PIN
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
