import { useState } from "react";
import { Button } from "@/components/ui/button";
import api, { errMsg } from "@/lib/api";
import { CodeField, ErrorLine, ForgotLine, Labeled, PhoneField, PinField } from "./StaffFields";

const CTA = "e-cta !h-[54px] !min-h-[48px] w-full !rounded-[14px] !text-white text-base";
const BLUE = { background: "linear-gradient(180deg,#3f78f0,#2a5bd6)" };

export function RequestAccess({ onBack }) {
  const [f, setF] = useState({ code: "", name: "", phone: "", pin: "", confirm_pin: "" });
  const [company, setCompany] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sent, setSent] = useState("");
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v }));
  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (f.pin !== f.confirm_pin) return setError("PINs do not match");
    setBusy(true);
    try {
      setSent((await api.post("/auth/staff/request", f)).data.message);
    } catch (err) {
      setError(errMsg(err, "Could not send the request"));
    } finally {
      setBusy(false);
    }
  };
  if (sent)
    return (
      <div className="mt-8 space-y-5" data-testid="staff-request-sent">
        <p
          className="rounded-xl bg-sage-50 px-4 py-4 text-sm text-ink-950"
          data-testid="staff-request-sent-message"
        >
          {sent}
        </p>
        <ForgotLine />
        <Button
          type="button"
          variant="soft"
          className="h-11 w-full"
          onClick={onBack}
          data-testid="staff-request-back"
        >
          Back to sign in
        </Button>
      </div>
    );
  return (
    <form onSubmit={submit} className="mt-8 space-y-5" data-testid="staff-request-form">
      <CodeField
        value={f.code}
        onChange={set("code")}
        onCompany={setCompany}
        testId="staff-request-code"
      />
      <Labeled label="Full name">
        <input
          value={f.name}
          onChange={(e) => set("name")(e.target.value.slice(0, 80))}
          autoComplete="name"
          className="input mt-2 !h-[54px] !rounded-[14px] focus-visible:ring-2 focus-visible:ring-gold"
          data-testid="staff-request-name"
          required
        />
      </Labeled>
      <PhoneField value={f.phone} onChange={set("phone")} testId="staff-request-phone" />
      <PinField
        label="Choose a 6-digit PIN"
        value={f.pin}
        onChange={set("pin")}
        testId="staff-request-pin"
      />
      <PinField
        label="Confirm PIN"
        value={f.confirm_pin}
        onChange={set("confirm_pin")}
        testId="staff-request-confirm"
      />
      <ErrorLine error={error} testId="staff-request-error" />
      <Button
        type="submit"
        disabled={busy}
        variant="primary"
        className={CTA}
        style={BLUE}
        data-testid="staff-request-submit"
      >
        {busy ? "Sending…" : company ? `Send request to ${company}` : "Send request"}
      </Button>
      <ForgotLine />
      <button
        type="button"
        onClick={onBack}
        className="inline-flex min-h-[44px] items-center text-sm font-semibold text-azure"
        data-testid="staff-request-back"
      >
        Already approved? Sign in
      </button>
    </form>
  );
}
