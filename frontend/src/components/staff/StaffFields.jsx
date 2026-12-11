import { useEffect, useState } from "react";
import { Eye, EyeOff } from "lucide-react";
import api from "@/lib/api";

export const FORGOT = "Forgot PIN? Ask your Owner or Super Admin to reset it.";
const CTL = "input mt-2 !h-[54px] !rounded-[14px] focus-visible:ring-2 focus-visible:ring-gold";

export function digits(v, n) {
  return v.replace(/\D/g, "").slice(0, n);
}

export function Labeled({ label, hint, children, testId }) {
  return (
    <label className="block" data-testid={testId}>
      <span className="label">{label}</span>
      {children}
      {hint && <span className="mt-1.5 block text-xs text-txt-muted">{hint}</span>}
    </label>
  );
}

export function PinField({ label, value, onChange, testId, autoFocus, max = 6 }) {
  const [show, setShow] = useState(false);
  return (
    <Labeled label={label}>
      <div className="relative">
        <input
          type={show ? "text" : "password"}
          inputMode="numeric"
          autoComplete="off"
          autoFocus={autoFocus}
          value={value}
          onChange={(e) => onChange(digits(e.target.value, max))}
          placeholder="6 digits"
          className={CTL + " pr-12 tracking-[.35em]"}
          data-testid={testId}
          required
        />
        <button
          type="button"
          onClick={() => setShow(!show)}
          className="absolute right-1 top-[calc(50%+4px)] grid h-11 w-11 -translate-y-1/2 place-items-center rounded-md text-txt-muted hover:text-ink-950"
          aria-label={show ? "Hide PIN" : "Show PIN"}
          data-testid={`${testId}-toggle`}
        >
          {show ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
        </button>
      </div>
    </Labeled>
  );
}

export function PhoneField({ value, onChange, testId, optional }) {
  return (
    <Labeled label="Mobile number" hint="10 digits">
      <input
        type="tel"
        inputMode="numeric"
        autoComplete="tel-national"
        value={value}
        onChange={(e) => onChange(digits(e.target.value, 10))}
        placeholder="98765 43210"
        className={CTL}
        data-testid={testId}
        required={!optional}
      />
    </Labeled>
  );
}

export function CodeField({ value, onChange, testId, onCompany, optional }) {
  const [company, setCompany] = useState(null);
  useEffect(() => {
    setCompany(null);
    onCompany?.(null);
    if (!/^[a-zA-Z]{2}\d{4}$/.test(value)) return undefined;
    const t = setTimeout(() => {
      api
        .get("/auth/staff/company", { params: { code: value } })
        .then((r) => {
          setCompany({ ok: true, name: r.data.company_name });
          onCompany?.(r.data.company_name);
        })
        .catch(() => setCompany({ ok: false }));
    }, 350);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value]);
  return (
    <Labeled label="Company code" hint={company ? null : "2 letters + 4 digits, e.g. KK5524"}>
      <input
        autoCapitalize="characters"
        autoComplete="organization"
        value={value}
        onChange={(e) =>
          onChange(
            e.target.value
              .replace(/[^a-zA-Z0-9]/g, "")
              .slice(0, 6)
              .toUpperCase(),
          )
        }
        placeholder="KK5524"
        className={CTL + " uppercase tracking-[.2em]"}
        data-testid={testId}
        required={!optional}
      />
      {company && (
        <span
          className={`mt-1.5 block text-xs ${company.ok ? "text-sage" : "text-brick"}`}
          data-testid={`${testId}-company`}
        >
          {company.ok ? `You are joining ${company.name}` : "This company code does not exist"}
        </span>
      )}
    </Labeled>
  );
}

export function ForgotLine() {
  return (
    <p className="text-sm text-txt-secondary" data-testid="staff-forgot-pin-line">
      {FORGOT}
    </p>
  );
}

export function ErrorLine({ error, testId }) {
  if (!error) return null;
  return (
    <p
      className="rounded-xl bg-brick-50 px-4 py-3 text-sm text-brick"
      role="alert"
      data-testid={testId}
    >
      {error}
    </p>
  );
}
