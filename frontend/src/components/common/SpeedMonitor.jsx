import { useEffect, useState } from "react";
import { Gauge } from "lucide-react";
import api from "@/lib/api";

const n = (v, u = "") => (v == null ? "—" : `${Math.round(v)}${u}`);
const Over = ({ bad, children }) => (
  <span className={bad ? "font-semibold text-brick" : "text-sage-700"}>{children}</span>
);

function Runtime({ r }) {
  return (
    <div className="mt-3 grid gap-x-6 gap-y-1 text-xs sm:grid-cols-3" data-testid="speed-runtime">
      <span>Workers: <b data-testid="speed-runtime-workers">{r.workers}</b>{r.reload ? " · --reload" : ""}</span>
      <span>PID {r.pid} · {r.cpus} CPU · {r.env || "—"}</span>
      <span>Up {n(r.uptime_s / 60, " min")} · ready in {r.serving_after_s ?? "—"} s</span>
      <span>Starts (24 h): <b data-testid="speed-runtime-boots">{r.boots_24h}</b></span>
      <span>DB ping {n(r.db_ping_ms, " ms")}</span>
      <span>Region: {r.region ? Object.values(r.region).join(", ") : "not reported by the platform"}</span>
      <span className="truncate font-mono sm:col-span-3" title={r.command}>{r.command}</span>
    </div>
  ); // prettier-ignore
}

function Screens({ rows, b }) {
  return (
    <table className="mt-2 w-full text-xs" data-testid="speed-screens">
      <thead className="text-left text-txt-muted">
        <tr><th>Screen</th><th>Device</th><th>Opens</th><th>p50</th><th>p95</th><th>KB p95</th><th>Calls p95</th><th>Budget</th></tr>
      </thead>
      <tbody>
        {rows.map((s) => (
          <tr key={s.screen + s.device} className="border-t border-line/40">
            <td className="max-w-[16rem] truncate font-mono">{s.screen}</td><td>{s.device}</td><td>{s.count}</td>
            <td>{n(s.p50_ms, " ms")}</td><td><Over bad={s.over_budget}>{n(s.p95_ms, " ms")}</Over></td>
            <td><Over bad={s.p95_kb > b.screen_kb}>{n(s.p95_kb)}</Over></td>
            <td><Over bad={s.p95_calls > b.screen_calls}>{n(s.p95_calls)}</Over></td>
            <td className="text-txt-muted">≤ {b.screen_ms} ms</td>
          </tr>
        ))}
      </tbody>
    </table>
  ); // prettier-ignore
}

function Calls({ rows, b, testId }) {
  return (
    <table className="mt-2 w-full text-xs" data-testid={testId}>
      <thead className="text-left text-txt-muted">
        <tr><th>Call</th><th>n</th><th>p50</th><th>p95</th><th>Server p95</th><th>DB p95</th><th>Queries</th><th>KB</th></tr>
      </thead>
      <tbody>
        {rows.map((c) => (
          <tr key={`${c.method ?? c.m}${c.path ?? c.p}${c.at ?? ""}${c.ms ?? ""}`} className="border-t border-line/40">
            <td className="max-w-[18rem] truncate font-mono">{c.method ?? c.m} {c.path ?? c.p}</td><td>{c.count ?? "1"}</td>
            <td>{n(c.p50_ms ?? c.ms, " ms")}</td><td>{n(c.p95_ms ?? c.ms, " ms")}</td>
            <td><Over bad={(c.p95_server_ms ?? c.sv) > b.server_ms}>{n(c.p95_server_ms ?? c.sv, " ms")}</Over></td>
            <td>{n(c.p95_db_ms ?? c.db, " ms")}</td><td>{n(c.p95_queries ?? c.q)}</td><td>{n(c.p95_kb ?? c.kb)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  ); // prettier-ignore
}

/** 5S S0 — System Health → Speed (Super Admin): real timings from real use. */
export function SpeedMonitor({ tick }) {
  const [d, setD] = useState(null);
  const [win, setWin] = useState("h1");
  useEffect(() => {
    api
      .get("/speed/summary")
      .then((r) => setD(r.data))
      .catch(() => setD(null));
  }, [tick]);
  if (!d) return null;
  const w = d[win];
  return (
    <div className="mt-5 rounded-[10px] border border-line/60 p-4" data-testid="speed-monitor">
      <div className="flex items-center justify-between gap-2">
        <p className="label flex items-center gap-1">
          <Gauge className="h-3.5 w-3.5" /> Speed · {w.samples} samples · cold starts{" "}
          <b data-testid="speed-cold-starts">{w.cold_starts}</b>
        </p>
        <div className="flex gap-1 text-xs">
          {["h1", "h24"].map((k) => (
            <button key={k} type="button" onClick={() => setWin(k)} data-testid={`speed-window-${k}`}
              className={`rounded-full px-2 py-0.5 ${win === k ? "bg-gold/20 font-semibold" : "text-txt-muted"}`}>
              {k === "h1" ? "1 h" : "24 h"}
            </button>
          ))}
        </div>
      </div>
      <Runtime r={d.runtime} />
      <div className="mt-3 overflow-x-auto"><Screens rows={w.screens} b={d.budget} /></div>
      <p className="label mt-4">Calls by p95 (server budget ≤ {d.budget.server_ms} ms)</p>
      <div className="overflow-x-auto"><Calls rows={w.calls.slice(0, 25)} b={d.budget} testId="speed-calls" /></div>
      <p className="label mt-4">Slowest 20 calls</p>
      <div className="overflow-x-auto"><Calls rows={w.slowest} b={d.budget} testId="speed-slowest" /></div>
    </div>
  ); // prettier-ignore
}
