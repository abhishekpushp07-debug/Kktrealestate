import { useEffect, useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { Button } from "@/components/ui/button";
import { digits } from "./StaffFields";

const WARN = "Staff will need the new code to sign in. The old code stops working now.";

export function CompanyCodeCard() {
  const { data, reload } = useFetch("/staff/company-code");
  const [d4, setD4] = useState("");
  const [free, setFree] = useState(null);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const code = data ? data.prefix + d4 : "";
  useEffect(() => {
    setFree(null);
    setConfirm(false);
    if (d4.length !== 4) return undefined;
    const t = setTimeout(
      () =>
        api
          .get("/staff/company-code/check", { params: { digits: d4 } })
          .then((r) => setFree(r.data.available))
          .catch(() => {}),
      250,
    );
    return () => clearTimeout(t);
  }, [d4]);
  if (!data) return null;
  const changing = data.is_set && data.code !== code;
  const save = async () => {
    if (changing && !confirm) return setConfirm(true);
    setBusy(true);
    try {
      await api.put("/staff/company-code", { digits: d4, confirm: true });
      toast.success(`Company code is now ${code}`);
      setD4("");
      reload?.();
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  const why =
    d4.length !== 4
      ? "Enter 4 digits"
      : data.code === code
        ? "This is your code now"
        : free === false
          ? "Already taken — try other digits"
          : undefined;
  return (
    <div className="card space-y-4 p-5" data-testid="company-code-card">
      <div>
        <h3 className="text-base font-bold text-ink-950">Company code</h3>
        <p className="mt-1 text-sm text-txt-secondary" data-testid="company-code-current">
          {data.is_set ? (
            <>
              Staff sign up and sign in with{" "}
              <b className="tracking-[.15em] text-ink-950">{data.code}</b>.
            </>
          ) : (
            "Set your company code so staff can sign up"
          )}
        </p>
      </div>
      <div className="flex flex-wrap items-end gap-3">
        <label className="block">
          <span className="label">4 digits you choose</span>
          <div className="mt-2 flex items-center gap-2">
            <span className="grid h-12 place-items-center rounded-xl bg-warm-100 px-3 font-mono text-lg tracking-[.15em]">
              {data.prefix}
            </span>
            <input
              inputMode="numeric"
              value={d4}
              onChange={(e) => setD4(digits(e.target.value, 4))}
              placeholder="5524"
              className="input !h-12 !min-h-[48px] w-28 font-mono text-lg tracking-[.3em]"
              data-testid="company-code-digits"
            />
          </div>
        </label>
        <Button
          variant="primary"
          className="!h-12 !min-h-[48px]"
          why={why}
          disabled={busy || !!why}
          onClick={save}
          data-testid="company-code-save"
        >
          {confirm ? "Yes, change it" : "Save code"}
        </Button>
      </div>
      <p className="text-sm" data-testid="company-code-status">
        {d4.length !== 4 ? (
          <span className="text-txt-muted">Enter 4 digits</span>
        ) : (
          <>
            <b className="tracking-[.15em] text-ink-950">{code}</b>{" "}
            {data.code === code ? (
              <span className="text-txt-muted">This is your code now</span>
            ) : free === null ? (
              "…"
            ) : free ? (
              <span className="text-sage">Available ✓</span>
            ) : (
              <span className="text-brick">Already taken — try other digits</span>
            )}
          </>
        )}
      </p>
      {confirm && (
        <p
          className="rounded-xl bg-amber-50 px-4 py-3 text-sm text-ink-950"
          role="alert"
          data-testid="company-code-warning"
        >
          {WARN}
        </p>
      )}
    </div>
  );
}
