import { useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { curtain } from "@/lib/curtain";
import { CodeField, ErrorLine, ForgotLine, PhoneField, PinField } from "./StaffFields";

const CTA = "e-cta !h-[54px] !min-h-[48px] w-full !rounded-[14px] !text-white text-base";
const BLUE = { background: "linear-gradient(180deg,#3f78f0,#2a5bd6)" };
const LAST_CODE = "kkt.staff.code";

export function StaffSignIn({ onDone, onMfa, onRequest, onOwnerReset, signupOn }) {
  const { loginPin, firstPin } = useAuth();
  const [f, setF] = useState({ code: localStorage.getItem(LAST_CODE) || "", phone: "", pin: "" });
  const [temp, setTemp] = useState(null);
  const [next, setNext] = useState({ pin: "", confirm: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v }));
  const finish = (d) => (d.mfa_required ? onMfa(d) : onDone(d));
  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (temp && next.pin !== next.confirm) return setError("PINs do not match");
    setBusy(true);
    try {
      if (temp) finish(await firstPin(temp.pin_token, next.pin, next.confirm));
      else {
        const d = await loginPin(f.code, f.phone, f.pin);
        if (d.unlocked) {
          setF((x) => ({ ...x, pin: "" })); // EL2: the unlock code says nothing on screen
          return curtain.lower();
        }
        localStorage.setItem(LAST_CODE, f.code);
        if (d.pin_change_required) setTemp(d);
        else finish(d);
      }
    } catch (err) {
      setError(errMsg(err, "Sign-in failed"));
    } finally {
      setBusy(false);
    }
  };
  return (
    <form onSubmit={submit} className="mt-8 space-y-5" data-testid="staff-login-form">
      {temp ? (
        <>
          <p
            className="rounded-xl bg-amber-50 px-4 py-3 text-sm text-ink-950"
            data-testid="staff-temp-pin-note"
          >
            Your PIN was reset. Set a new 6-digit PIN to continue.
          </p>
          <PinField
            label="New PIN"
            value={next.pin}
            onChange={(v) => setNext({ ...next, pin: v })}
            testId="staff-next-pin"
            autoFocus
          />
          <PinField
            label="Confirm new PIN"
            value={next.confirm}
            onChange={(v) => setNext({ ...next, confirm: v })}
            testId="staff-next-confirm"
          />
        </>
      ) : (
        <>
          <CodeField value={f.code} onChange={set("code")} testId="staff-login-code" optional />
          <PhoneField value={f.phone} onChange={set("phone")} testId="staff-login-phone" optional />
          <PinField
            label="PIN"
            value={f.pin}
            onChange={set("pin")}
            testId="staff-login-pin"
            max={10}
          />
        </>
      )}
      <ErrorLine error={error} testId="staff-login-error" />
      <Button
        type="submit"
        disabled={busy}
        variant="primary"
        className={CTA}
        style={BLUE}
        data-testid="staff-login-submit"
      >
        {busy ? "Signing in…" : temp ? "Save PIN and continue" : "Sign in"}
      </Button>
      <ForgotLine />
      {!temp && (
        <button
          type="button"
          onClick={onRequest}
          className="inline-flex min-h-[44px] items-center text-sm font-semibold text-azure hover:underline"
          data-testid="staff-request-access-link"
        >
          New staff? Request access
        </button>
      )}
      {!temp && signupOn && (
        <Link
          to="/signup"
          className="ml-4 inline-flex min-h-[44px] items-center text-sm font-semibold text-azure hover:underline"
          data-testid="staff-create-company-link"
        >
          Create a new company
        </Link>
      )}
      {!temp && (
        <button
          type="button"
          onClick={onOwnerReset}
          className="block min-h-[44px] text-sm text-txt-secondary hover:underline"
          data-testid="staff-owner-reset-link"
        >
          Owner? Reset your PIN by email
        </button>
      )}
    </form>
  );
}
