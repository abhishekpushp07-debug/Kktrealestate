import { useState } from "react";
import api from "@/lib/api";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

const BTN = "min-h-[44px] w-full rounded-xl px-4 text-sm font-semibold transition-colors sm:w-auto";

// MC4 REQ-1064…1067: asked once per booking (Standard English, cash > 0, pop-up on). Closing = Ignore.
export function CashInAgreementDialog({ open, cash, onDone }) {
  const [stage, setStage] = useState("ask");
  const [busy, setBusy] = useState(false);
  const finish = (choice) => {
    setStage("ask");
    onDone(choice);
  };
  const keepDefault = async (yes) => {
    if (yes) {
      setBusy(true);
      try {
        await api.put("/settings/bookings", { cash_popup: false });
      } finally {
        setBusy(false);
      }
    }
    finish("ignore");
  };
  return (
    <Dialog open={open} onOpenChange={(o) => !o && finish("ignore")}>
      <DialogContent
        className="v2 max-w-[calc(100vw-2rem)] sm:max-w-md"
        data-testid="cash-agreement-dialog"
      >
        {stage === "ask" ? (
          <>
            <DialogHeader>
              <DialogTitle data-testid="cash-agreement-question">
                Include cash component in agreement value?
              </DialogTitle>
              <DialogDescription>
                Cash component: {cash}. Include makes this booking&apos;s agreement value Account +
                Cash — the agreement, GST and the 10 % pre-agreement limit follow it. Ignore keeps
                it Account only.
              </DialogDescription>
            </DialogHeader>
            <div className="mt-2 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
              <button
                type="button"
                className={`${BTN} bg-red-600 text-white hover:bg-red-700`}
                onClick={() => setStage("default")}
                data-testid="cash-agreement-ignore"
              >
                Ignore
              </button>
              <button
                type="button"
                className={`${BTN} border border-neutral-300 bg-neutral-100 text-neutral-800 hover:bg-neutral-200`}
                onClick={() => finish("include")}
                data-testid="cash-agreement-include"
              >
                Include
              </button>
            </div>
          </>
        ) : (
          <>
            <DialogHeader>
              <DialogTitle data-testid="cash-agreement-default-question">
                Make Ignore your default always?
              </DialogTitle>
              <DialogDescription>
                Yes stops this question for your company. You can turn it back on in Settings →
                Bookings.
              </DialogDescription>
            </DialogHeader>
            <div className="mt-2 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
              <button
                type="button"
                disabled={busy}
                className={`${BTN} border border-neutral-300 bg-white text-neutral-800 hover:bg-neutral-100`}
                onClick={() => keepDefault(false)}
                data-testid="cash-agreement-default-no"
              >
                No, ask next time
              </button>
              <button
                type="button"
                disabled={busy}
                className={`${BTN} bg-red-600 text-white hover:bg-red-700`}
                onClick={() => keepDefault(true)}
                data-testid="cash-agreement-default-yes"
              >
                Yes, always Ignore
              </button>
            </div>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
