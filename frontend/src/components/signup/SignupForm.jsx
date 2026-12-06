import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import api, { errMsg } from "@/lib/api";
import { digits, ErrorLine, Labeled, PhoneField, PinField } from "@/components/staff/StaffFields";

const CTL = "input mt-2 !h-[54px] !rounded-[14px] focus-visible:ring-2 focus-visible:ring-gold";
const CTA = "e-cta !h-[54px] w-full !rounded-[14px] !text-white text-base";
const EMPTY = {
  company_name: "",
  state: "",
  full_name: "",
  phone: "",
  email: "",
  pin: "",
  pin_confirm: "",
  digits: "",
};

function CodePreview({ name, value }) {
  const [res, setRes] = useState(null);
  useEffect(() => {
    if (!name.trim() || value.length !== 4) return setRes(null);
    const t = setTimeout(() => {
      api
        .get("/signup/code", { params: { name, digits: value } })
        .then((r) => setRes(r.data))
        .catch(() => setRes(null));
    }, 300);
    return () => clearTimeout(t);
  }, [name, value]);
  if (!res?.code) return null;
  return (
    <span
      className={`mt-1.5 block text-sm font-semibold ${res.available ? "text-sage" : "text-brick"}`}
      data-testid="signup-code-status"
    >
      {res.code} · {res.available ? "Available ✓" : "Already taken — try other digits"}
    </span>
  );
}

export function SignupForm({ states, onSent }) {
  const [f, setF] = useState(EMPTY);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v }));
  const text = (k, label, type = "text") => (
    <Labeled label={label} testId={`signup-${k}-field`}>
      <input
        type={type}
        value={f[k]}
        onChange={(e) => set(k)(e.target.value)}
        className={CTL}
        data-testid={`signup-${k}`}
        required
      />
    </Labeled>
  );
  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (f.pin !== f.pin_confirm) return setError("PINs do not match");
    setBusy(true);
    try {
      onSent((await api.post("/signup/start", f)).data);
    } catch (err) {
      setError(errMsg(err, "Could not send the code"));
    } finally {
      setBusy(false);
    }
  };
  return (
    <form onSubmit={submit} className="mt-8 space-y-5" data-testid="signup-form">
      {text("company_name", "Company name")}
      <Labeled label="State" testId="signup-state-field">
        <select
          value={f.state}
          onChange={(e) => set("state")(e.target.value)}
          className={CTL}
          data-testid="signup-state"
          required
        >
          <option value="">Choose…</option>
          {states.map((s) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      </Labeled>
      {text("full_name", "Your full name")}
      <PhoneField value={f.phone} onChange={set("phone")} testId="signup-phone" />
      {text("email", "Email", "email")}
      <PinField label="PIN" value={f.pin} onChange={set("pin")} testId="signup-pin" />
      <PinField
        label="Confirm PIN"
        value={f.pin_confirm}
        onChange={set("pin_confirm")}
        testId="signup-pin-confirm"
      />
      <Labeled label="4 digits for your company code" testId="signup-digits-field">
        <input
          inputMode="numeric"
          value={f.digits}
          onChange={(e) => set("digits")(digits(e.target.value, 4))}
          className={CTL + " tracking-[.3em]"}
          placeholder="1234"
          data-testid="signup-digits"
          required
        />
        <CodePreview name={f.company_name} value={f.digits} />
      </Labeled>
      <ErrorLine error={error} testId="signup-error" />
      <Button
        type="submit"
        disabled={busy}
        variant="primary"
        className={CTA}
        data-testid="signup-submit"
      >
        {busy ? "Sending…" : "Send code to my email"}
      </Button>
    </form>
  );
}
