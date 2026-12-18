import { useState } from "react";
import { toast } from "sonner";
import { ShieldAlert } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Pill } from "@/components/common/StatusChip";

const only = (v, n) => v.replace(/\D/g, "").slice(0, n);
const STATUS = {
  set: ["green", "Set"],
  again: ["amber", "Set again"],
  none: ["slate", "Not set"],
};

function CodeInput({ label, value, onChange, n, testId }) {
  return (
    <label className="block text-sm">
      <span className="label">{label}</span>
      <Input
        type="password"
        inputMode="numeric"
        autoComplete="off"
        value={value}
        onChange={(e) => onChange(only(e.target.value, n))}
        className="mt-1 h-10 tracking-[.3em]"
        data-testid={testId}
      />
    </label>
  );
}

// EL2 REQ-1387: Settings → Emergency Lock, the home company's Owner only. Never shows the digits.
export function EmergencyLockCard() {
  const { data, reload } = useFetch("/emergency-lock");
  const [f, setF] = useState({ password: "", lock_code: "", unlock_code: "" });
  const [busy, setBusy] = useState(false);
  const set = (k) => (v) => setF((x) => ({ ...x, [k]: v }));
  const state = data?.set ? "set" : data?.set_again ? "again" : "none";
  const ready = f.password && f.lock_code.length === 6 && f.unlock_code.length === 10;
  const save = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      await api.put("/emergency-lock", f);
      setF({ password: "", lock_code: "", unlock_code: "" });
      toast.success("Codes save ho gaye");
      reload();
    } catch (err) {
      toast.error(errMsg(err, "Codes save nahi hue"));
    }
    setBusy(false);
  };
  return (
    <form onSubmit={save} className="card space-y-3 p-5" data-testid="emergency-lock-card">
      <div className="flex items-center justify-between">
        <h3 className="flex items-center gap-2 text-base font-bold text-ink-950">
          <ShieldAlert className="h-4 w-4" />
          Emergency Lock
        </h3>
        {data && (
          <span data-testid="emergency-lock-status">
            <Pill tone={STATUS[state][0]}>{STATUS[state][1]}</Pill>
          </span>
        )}
      </div>
      <p className="text-sm text-txt-secondary">
        Khatre ke waqt staff sign-in ke PIN box mein apna 6-ank ka lock code likhiye — poori company
        turant band ho jaati hai. Wapas kholne ke liye usi box mein 10-ank ka unlock code likhiye.
        Codes kabhi kisi ko dikhte nahi.
      </p>
      {state === "again" && (
        <p className="text-sm font-semibold text-brick" data-testid="emergency-lock-again-note">
          Server ki chaabi badli hai — codes dobara set kijiye.
        </p>
      )}
      <div className="grid gap-3 sm:grid-cols-3">
        <label className="block text-sm">
          <span className="label">Aapka password</span>
          <Input
            type="password"
            autoComplete="current-password"
            value={f.password}
            onChange={(e) => set("password")(e.target.value)}
            className="mt-1 h-10"
            data-testid="emergency-lock-password"
          />
        </label>
        <CodeInput
          label="Lock code (6 ank)"
          value={f.lock_code}
          onChange={set("lock_code")}
          n={6}
          testId="emergency-lock-lock-code"
        />
        <CodeInput
          label="Unlock code (10 ank)"
          value={f.unlock_code}
          onChange={set("unlock_code")}
          n={10}
          testId="emergency-lock-unlock-code"
        />
      </div>
      <Button
        type="submit"
        size="sm"
        why={!ready ? "Password, 6-ank lock code aur 10-ank unlock code bhariye" : undefined}
        disabled={!ready || busy}
        className="bg-ink-950 hover:bg-ink-800"
        data-testid="emergency-lock-save"
      >
        {busy ? "Save ho raha hai…" : "Codes save karein"}
      </Button>
    </form>
  );
}
