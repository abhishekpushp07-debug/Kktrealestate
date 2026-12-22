import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import { RotateCcw } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { LaunchResetSummary } from "@/components/admin/LaunchResetSummary";

const HOLD_MS = 3000;
const n = (v) => (v || 0).toLocaleString("en-IN");

function Counts({ data }) {
  const L = data.labels || {};
  const del = Object.entries(data.delete || {}).filter(([c]) => L[c]);
  const other = Object.entries(data.delete || {})
    .filter(([c]) => !L[c])
    .reduce((a, [, v]) => a + v, 0);
  return (
    <div className="grid gap-4 sm:grid-cols-2" data-testid="launch-reset-counts">
      <div>
        <p className="label text-red-700">Will be deleted</p>
        <ul className="mt-1 space-y-0.5 text-sm">
          {del.map(([c, v]) => (
            <li key={c} data-testid={`lr-del-${c}`}>
              {L[c]}: <b>{n(v)}</b>
            </li>
          ))}
          <li className="text-txt-muted">Other records (history, numbering, caches): {n(other)}</li>
        </ul>
      </div>
      <div>
        <p className="label text-emerald-700">Will be kept</p>
        <ul className="mt-1 space-y-0.5 text-sm">
          <li>Company profile, logo, letterhead, roles</li>
          {Object.entries(data.keep || {}).map(([c, v]) => (
            <li key={c} data-testid={`lr-keep-${c}`}>
              {L[c] || c}: <b>{n(v)}</b>
            </li>
          ))}
        </ul>
        {data.keep_setup && data.projects?.length > 0 && (
          <p className="mt-2 text-xs text-txt-muted" data-testid="lr-projects">
            Projects kept: {data.projects.join(", ")}
          </p>
        )}
      </div>
    </div>
  );
}

function HoldButton({ disabled, onDone }) {
  const [pct, setPct] = useState(0);
  const t = useRef(null);
  const stop = () => {
    clearInterval(t.current);
    if (pct < 100) setPct(0);
  };
  const begin = () => {
    if (disabled) return;
    const t0 = Date.now();
    t.current = setInterval(() => {
      const p = Math.min(100, ((Date.now() - t0) / HOLD_MS) * 100);
      setPct(p);
      if (p >= 100) {
        clearInterval(t.current);
        onDone();
      }
    }, 50);
  };
  useEffect(() => () => clearInterval(t.current), []);
  return (
    <button
      type="button"
      disabled={disabled}
      onPointerDown={begin}
      onPointerUp={stop}
      onPointerLeave={stop}
      className="relative h-11 w-full overflow-hidden rounded-md bg-red-700 font-semibold text-white disabled:opacity-40"
      data-testid="launch-reset-hold"
    >
      <span className="absolute inset-y-0 left-0 bg-red-950/40" style={{ width: `${pct}%` }} />
      <span className="relative">Hold for 3 seconds to reset</span>
    </button>
  );
}

// LR1 REQ-1880…1888: Settings → Launch reset, the company's Owner only. Dry run first; nothing changes until the hold.
export function LaunchResetCard() {
  const [keep, setKeep] = useState(true);
  const { data, reload } = useFetch(`/admin/launch-reset?keep_setup=${keep}`);
  const [f, setF] = useState({ phrase: "", pin: "" });
  const [st, setSt] = useState(null);
  const cur = st || data?.state || {};
  const running = ["backup", "running"].includes(cur.state) && cur.live !== false;
  useEffect(() => {
    if (!running) return undefined;
    const t = setInterval(async () => {
      try {
        const { data: s } = await api.get("/admin/launch-reset/status");
        setSt(s);
        if (!["backup", "running"].includes(s.state) || !s.live) reload();
      } catch {
        /* the next tick tries again */
      }
    }, 1500);
    return () => clearInterval(t);
  }, [running, reload]);
  if (!data) return null;
  const s = cur;
  const resume = s.state === "running" && !s.live;
  const go = async () => {
    try {
      await api.post("/admin/launch-reset/run", { keep_setup: keep, phrase: f.phrase, pin: f.pin });
      setSt({
        ...s,
        state: resume ? "running" : "backup",
        step: resume ? "Finishing" : "Backup",
        pct: 5,
        live: true,
      });
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  return (
    <div className="card space-y-4 border-red-200 p-5" data-testid="launch-reset-card">
      <div className="flex items-center gap-2">
        <RotateCcw className="h-5 w-5 text-red-700" />
        <h2 className="font-semibold text-ink-950">Launch reset</h2>
      </div>
      <p className="text-sm text-txt-muted">
        Clears all test data of this company before you go live. A full backup runs first; if it
        fails, nothing is deleted. Other companies are never touched.
      </p>
      {s.state === "done" && (
        <div
          className="rounded bg-emerald-50 p-3 text-sm text-emerald-800"
          data-testid="launch-reset-done"
        >
          Done. Backup id <b>{s.backup_id}</b> · integrity {s.integrity_ok ? "OK" : "needs a look"}{" "}
          · {new Date(s.finished_at).toLocaleString("en-IN")}
          <span className="mt-2 block">
            <LaunchResetSummary />
          </span>
        </div>
      )}
      {s.state === "refused" && (
        <p
          className="rounded bg-red-50 p-3 text-sm text-red-800"
          data-testid="launch-reset-refused"
        >
          {s.step}: {s.error}
        </p>
      )}
      {(running || resume) && (
        <div data-testid="launch-reset-progress">
          <p className="text-sm font-medium">
            {resume ? "The last reset stopped half-way — finish it below." : s.step}
          </p>
          <div className="mt-1 h-2 rounded bg-warm-100">
            <div className="h-2 rounded bg-red-700" style={{ width: `${s.pct || 0}%` }} />
          </div>
          {s.error && <p className="mt-1 text-xs text-red-700">{s.error}</p>}
        </div>
      )}
      {!running && (
        <>
          <label className="flex items-center gap-3 text-sm" data-testid="launch-reset-keep">
            <Switch
              checked={keep}
              onCheckedChange={setKeep}
              data-testid="launch-reset-keep-switch"
            />
            <span>
              <b>Keep my setup</b> (projects, towers, flats, plans, rate cards, website).{" "}
              {keep
                ? "Flats go back to Available."
                : "OFF: start completely fresh — projects and setup go too."}
            </span>
          </label>
          <Counts data={data} />
          <label className="block text-sm">
            <span className="label">
              Type <b>{data.phrase}</b>
            </span>
            <Input
              value={f.phrase}
              onChange={(e) => setF({ ...f, phrase: e.target.value })}
              className="mt-1"
              autoComplete="off"
              data-testid="launch-reset-phrase"
            />
          </label>
          <label className="block text-sm">
            <span className="label">Your PIN</span>
            <Input
              type="password"
              inputMode="numeric"
              value={f.pin}
              onChange={(e) => setF({ ...f, pin: e.target.value.replace(/\D/g, "").slice(0, 8) })}
              className="mt-1 h-10 tracking-[.3em]"
              autoComplete="off"
              data-testid="launch-reset-pin"
            />
          </label>
          <HoldButton disabled={f.phrase.trim() !== data.phrase || f.pin.length < 4} onDone={go} />
        </>
      )}
      {!running && (
        <Button variant="ghost" size="sm" onClick={reload} data-testid="launch-reset-refresh">
          Refresh counts
        </Button>
      )}
    </div>
  );
}
