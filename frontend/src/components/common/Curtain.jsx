import { useEffect, useState } from "react";
import axios from "axios";
import api, { API, BASE_PATH, csrfHeaders } from "@/lib/api";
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

// EL2-r1: while white, ask the server through the refresh-cookie path (no token-less "is locked?" route).
// 409 LOCKED → stay white; any other answer (401: the lock ended every session, or 200) → lift it in every tab.
let asking = false;
async function stillLocked() {
  if (asking) return;
  asking = true;
  try {
    const headers = { "X-CSRF-Token": curtain.csrf() || csrfHeaders()["X-CSRF-Token"] };
    await axios.post(`${API}/auth/refresh`, {}, { withCredentials: true, headers });
    lift();
  } catch (e) {
    if (e.response && !(e.response.status === 409 && e.response.data?.code === "LOCKED")) lift();
  } finally {
    asking = false;
  }
}
function lift() {
  curtain.lower();
  window.location.assign(`${BASE_PATH}/login`);
}

function useServerCheck() {
  useEffect(() => {
    let t = null;
    const sync = () => {
      clearInterval(t);
      t = document.visibilityState === "visible" ? setInterval(stillLocked, 5000) : null;
    };
    stillLocked();
    sync();
    document.addEventListener("visibilitychange", sync);
    window.addEventListener("focus", stillLocked);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", sync);
      window.removeEventListener("focus", stillLocked);
    };
  }, []);
}

export function Curtain() {
  useServerCheck();
  const signIn = /\/login\/?$/.test(window.location.pathname);
  return (
    <div className="fixed inset-0 z-[2147483647]" style={WHITE} data-testid="curtain">
      {signIn && <Box />}
    </div>
  );
}
