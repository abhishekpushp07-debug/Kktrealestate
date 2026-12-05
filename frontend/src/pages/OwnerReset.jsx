import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { KktLogo } from "@/components/elite";
import { Button } from "@/components/ui/button";
import api, { errMsg } from "@/lib/api";
import { ErrorLine, PinField } from "@/components/staff/StaffFields";

export default function OwnerReset() {
  const [params] = useSearchParams();
  const [f, setF] = useState({ pin: "", pin_confirm: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState("");
  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (f.pin !== f.pin_confirm) return setError("PINs do not match");
    setBusy(true);
    try {
      const { data } = await api.post("/signup/owner-reset/confirm", {
        token: params.get("t") || "",
        ...f,
      });
      setDone(data.message);
    } catch (err) {
      setError(errMsg(err, "Could not change the PIN"));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="v2 flex min-h-screen justify-center p-6 md:p-12" data-testid="owner-reset-page">
      <form onSubmit={submit} className="w-full min-w-0 max-w-[392px] space-y-5">
        <KktLogo className="h-[64px]" testId="owner-reset-logo" />
        <h2 className="text-[30px] font-extrabold tracking-[-0.02em] text-ink-950">
          set a new PIN.
        </h2>
        {done ? (
          <p
            className="rounded-xl bg-emerald-50 px-4 py-3 text-sm text-ink-950"
            data-testid="owner-reset-done"
          >
            {done}
          </p>
        ) : (
          <>
            <PinField
              label="New PIN"
              value={f.pin}
              onChange={(v) => setF({ ...f, pin: v })}
              testId="owner-reset-pin"
              autoFocus
            />
            <PinField
              label="Confirm new PIN"
              value={f.pin_confirm}
              onChange={(v) => setF({ ...f, pin_confirm: v })}
              testId="owner-reset-confirm"
            />
            <ErrorLine error={error} testId="owner-reset-error" />
            <Button
              type="submit"
              disabled={busy}
              variant="primary"
              className="e-cta w-full !text-white"
              data-testid="owner-reset-submit"
            >
              {busy ? "Saving…" : "Save new PIN"}
            </Button>
          </>
        )}
        <Button asChild variant="ghost" data-testid="owner-reset-to-login">
          <Link to="/login">Go to sign in</Link>
        </Button>
      </form>
    </div>
  );
}
