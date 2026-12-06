import { useState } from "react";
import { Button } from "@/components/ui/button";
import api, { errMsg } from "@/lib/api";
import { CodeField, ErrorLine, PhoneField } from "./StaffFields";

export function OwnerResetRequest({ onBack }) {
  const [f, setF] = useState({ company_code: "", phone: "" });
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      setMsg((await api.post("/signup/owner-reset", f)).data.message);
    } catch (err) {
      setError(errMsg(err, "Could not send the link"));
    } finally {
      setBusy(false);
    }
  };
  return (
    <form onSubmit={submit} className="mt-8 space-y-5" data-testid="owner-reset-request-form">
      {msg ? (
        <p
          className="rounded-xl bg-emerald-50 px-4 py-3 text-sm text-ink-950"
          data-testid="owner-reset-request-sent"
        >
          {msg}
        </p>
      ) : (
        <>
          <CodeField
            value={f.company_code}
            onChange={(v) => setF({ ...f, company_code: v })}
            testId="owner-reset-code"
          />
          <PhoneField
            value={f.phone}
            onChange={(v) => setF({ ...f, phone: v })}
            testId="owner-reset-phone"
          />
          <ErrorLine error={error} testId="owner-reset-request-error" />
          <Button
            type="submit"
            disabled={busy}
            variant="primary"
            className="e-cta w-full !text-white"
            data-testid="owner-reset-request-submit"
          >
            {busy ? "Sending…" : "Email me a reset link"}
          </Button>
        </>
      )}
      <button
        type="button"
        onClick={onBack}
        className="text-sm font-semibold text-azure hover:underline"
        data-testid="owner-reset-back"
      >
        Back to sign in
      </button>
    </form>
  );
}
