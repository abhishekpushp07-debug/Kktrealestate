import { useState } from "react";
import api, { BASE_PATH } from "@/lib/api";
import { curtain } from "@/lib/curtain";

const WHITE = { background: "#ffffff", colorScheme: "light" }; // literal white: the Night theme remaps bg-white

// EL2 REQ-1386: a plain white screen — no text, no logo, no way back. The sign-in address keeps one unlabeled box.
function Box() {
  const [v, setV] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault();
    if (busy || v.length < 6) return;
    setBusy(true);
    try {
      const { data } = await api.post("/auth/staff/login", { code: "", phone: "", pin: v });
      if (data?.unlocked) {
        curtain.lower();
        window.location.assign(`${BASE_PATH}/login`);
        return;
      }
    } catch {
      /* a wrong entry says nothing */
    }
    setV("");
    setBusy(false);
  };
  return (
    <form onSubmit={submit} className="grid h-full place-items-center">
      <input
        type="password"
        inputMode="numeric"
        autoComplete="off"
        autoFocus
        value={v}
        onChange={(e) => setV(e.target.value.replace(/\D/g, "").slice(0, 10))}
        className="w-56 border-0 border-b px-2 py-2 text-center text-lg tracking-[.4em] outline-none"
        style={{ ...WHITE, color: "#111", borderColor: "#e5e5e5" }}
        data-testid="curtain-box"
      />
    </form>
  );
}

export function Curtain() {
  const signIn = /\/login\/?$/.test(window.location.pathname);
  return (
    <div className="fixed inset-0 z-[2147483647]" style={WHITE} data-testid="curtain">
      {signIn && <Box />}
    </div>
  );
}
