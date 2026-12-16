import { useState } from "react";
import { Button } from "@/components/ui/button";
import api, { errMsg } from "@/lib/api";
import { digits, ErrorLine, Labeled } from "@/components/staff/StaffFields";

const CTL =
  "input mt-2 !h-[54px] !rounded-[14px] tracking-[.4em] focus-visible:ring-2 focus-visible:ring-gold";

export function CodeStep({ sent, onCreated, onRestart }) {
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [expired, setExpired] = useState(false);
  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      onCreated((await api.post("/signup/verify", { request_id: sent.request_id, code })).data);
    } catch (err) {
      setError(errMsg(err, "Could not create the company — please try again"));
      if (err?.response?.data?.code === "CODE_EXPIRED") setExpired(true);
    } finally {
      setBusy(false);
    }
  };
  return (
    <form onSubmit={submit} className="mt-8 space-y-5" data-testid="signup-code-form">
      <p className="text-sm text-txt-secondary" data-testid="signup-company-code">
        Your company code will be <b className="text-ink-950">{sent.company_code}</b>
      </p>
      <Labeled label="6-digit code" testId="signup-code-field">
        <input
          inputMode="numeric"
          autoFocus
          value={code}
          onChange={(e) => setCode(digits(e.target.value, 6))}
          className={CTL}
          data-testid="signup-code-input"
          disabled={expired}
          required
        />
      </Labeled>
      <ErrorLine error={error} testId="signup-code-error" />
      {expired ? (
        <Button type="button" onClick={onRestart} className="w-full" data-testid="signup-restart">
          Start again
        </Button>
      ) : (
        <Button
          type="submit"
          why={code.length !== 6 ? "Enter the 6-digit code" : undefined}
          disabled={busy || code.length !== 6}
          variant="primary"
          className="e-cta w-full !text-white"
          data-testid="signup-verify"
        >
          {busy ? "Creating your company…" : "Create company"}
        </Button>
      )}
    </form>
  );
}
