import { useState } from "react";
import { useAuth } from "@/context/AuthContext";
import { useFetch } from "@/hooks/useList";
import { fmtRelative } from "@/lib/format";
import { CompanyActions } from "@/components/platform/CompanyActions";

const STATUSES = ["Active", "Suspended"];
const mb = (b) => `${(b / 1048576).toFixed(1)} MB`;

function Chips({ all, on, set, testId }) {
  const flip = (v) => set(on.includes(v) ? on.filter((x) => x !== v) : [...on, v]);
  return (
    <div className="flex flex-wrap gap-2" data-testid={testId}>
      {all.map((v) => (
        <button
          key={v}
          type="button"
          onClick={() => flip(v)}
          aria-pressed={on.includes(v)}
          className={`pill h-9 border px-3 text-sm ${on.includes(v) ? "border-ink-950 bg-ink-950 text-warm-50" : "border-warm-200 bg-white"}`}
          data-testid={`${testId}-${v.toLowerCase().replace(/\s+/g, "-")}`}
        >
          {v}
        </button>
      ))}
    </div>
  );
}

function Log() {
  const { data } = useFetch("/platform/log");
  return (
    <section className="card mt-6 p-5" data-testid="platform-log">
      <p className="e-caps-gold">Platform log</p>
      <ul className="mt-3 divide-y divide-warm-100 text-sm">
        {(data?.items || []).slice(0, 50).map((r) => (
          <li
            key={r.id}
            className="flex flex-wrap justify-between gap-2 py-2"
            data-testid="platform-log-row"
          >
            <span>
              <b>{r.action}</b> · {r.detail?.company || "—"}{" "}
              {r.detail?.code && `(${r.detail.code})`}
              {r.detail?.reason && ` — ${r.detail.reason}`}
            </span>
            <span className="text-txt-muted">
              {r.actor} · {fmtRelative(r.at)}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Platform() {
  const { user } = useAuth();
  const [q, setQ] = useState("");
  const [status, setStatus] = useState([]);
  const [states, setStates] = useState([]);
  const qs = new URLSearchParams({ q });
  status.forEach((s) => qs.append("status", s));
  states.forEach((s) => qs.append("state", s));
  const { data, reload } = useFetch(user?.platform_owner ? `/platform/companies?${qs}` : null);
  const { data: all } = useFetch(user?.platform_owner ? "/platform/companies" : null);
  if (!user?.platform_owner)
    return (
      <p className="p-8 text-sm" data-testid="platform-forbidden">
        Only the BillPe Platform Owner can open this.
      </p>
    );
  const allStates = [...new Set((all?.items || []).map((c) => c.state).filter(Boolean))].sort();
  return (
    <div data-testid="platform-page">
      <h1 className="e-title">platform.</h1>
      <p className="e-sub">companies on BillPe — company-level facts only</p>
      <div className="mt-6 space-y-3">
        <input
          className="input max-w-md"
          placeholder="Search name or code"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          data-testid="platform-search"
        />
        <Chips all={STATUSES} on={status} set={setStatus} testId="platform-status-filter" />
        <Chips all={allStates} on={states} set={setStates} testId="platform-state-filter" />
      </div>
      <div className="card mt-6 overflow-x-auto">
        <table className="w-full min-w-[960px] text-sm" data-testid="platform-companies-table">
          <thead className="text-left text-txt-muted">
            <tr>
              {[
                "Company",
                "State",
                "Owner",
                "Created",
                "Staff",
                "Pending",
                "Storage",
                "Last activity",
                "Status",
                "",
              ].map((h) => (
                <th key={h} className="px-4 py-3 font-semibold">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-warm-100">
            {(data?.items || []).map((c) => (
              <tr key={c.id} data-testid={`platform-row-${c.code}`}>
                <td className="px-4 py-3">
                  <b>{c.name}</b>
                  <div className="text-txt-muted">{c.code}</div>
                </td>
                <td className="px-4 py-3">{c.state || "—"}</td>
                <td className="px-4 py-3">
                  {c.owner_name || "—"}
                  <div className="text-txt-muted">
                    {c.owner_phone} · {c.owner_email}
                  </div>
                </td>
                <td className="px-4 py-3">{(c.created_at || "").slice(0, 10)}</td>
                <td className="px-4 py-3">{c.staff_count}</td>
                <td className="px-4 py-3">{c.pending_requests}</td>
                <td className="px-4 py-3">{mb(c.storage_bytes)}</td>
                <td className="px-4 py-3">
                  {c.last_activity ? fmtRelative(c.last_activity) : "—"}
                </td>
                <td className="px-4 py-3" data-testid={`platform-status-${c.code}`}>
                  {c.status}
                </td>
                <td className="px-4 py-3">
                  <CompanyActions c={c} onChanged={reload} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Log />
    </div>
  );
}
