import { useState } from "react";
import { Link } from "react-router-dom";
import { Download, FileText } from "lucide-react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { cn } from "@/lib/utils";
import { inr } from "@/lib/format";
import { Card, EmptyState, Skeleton, StatusPill } from "@/components/v2";
import { Button } from "@/components/ui/button";

const STATUSES = ["Not ready", "Ready for agreement", "Signed", "Signed (override)", "Registered"];
const TONE = {
  red: "border-red-300 bg-red-50 text-red-800",
  amber: "border-amber-300 bg-amber-50 text-amber-900",
  green: "border-emerald-300 bg-emerald-50 text-emerald-800",
};

async function download(params, format) {
  try {
    const r = await api.get("/bookings/agreement-desk/list", {
      params: { ...Object.fromEntries(Object.entries(params).filter(([, v]) => v)), format },
      responseType: "blob",
    });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(r.data);
    a.download = `agreement-desk.${format}`;
    a.click();
    URL.revokeObjectURL(a.href);
  } catch (e) {
    toast.error(errMsg(e));
  }
}

function Alerts({ items }) {
  return (
    <div className="flex flex-wrap gap-1">
      {items.map((a) => (
        <span key={a.text} className={cn("rounded border px-1.5 py-0.5 text-xs", TONE[a.tone])}>
          {a.text}
        </span>
      ))}
    </div>
  );
}

function Row({ r }) {
  return (
    <tr className="border-t" data-testid={`agreement-desk-row-${r.booking_id}`}>
      <td className="px-3 py-2">
        <Link
          to={`/bookings/${r.booking_id}`}
          className="font-medium underline-offset-2 hover:underline"
        >
          {r.booking_number}
        </Link>
        <div className="text-xs text-txt-secondary">
          {r.project_name} · {r.block_name} · {r.flat_number}
        </div>
      </td>
      <td className="px-3 py-2">
        {r.customer_name}
        <div className="text-xs text-txt-secondary">{r.phone}</div>
      </td>
      <td className="px-3 py-2">
        <StatusPill status={r.status} testId={`agreement-desk-status-${r.booking_id}`} />
      </td>
      <td className="px-3 py-2 text-right tabular-nums">
        {inr(r.p5_net_paise / 100)}
        <div className="text-xs text-txt-secondary">
          recd {inr(r.p5_received_paise / 100)} · left {inr(r.p5_left_paise / 100)}
        </div>
      </td>
      <td className="px-3 py-2 text-right tabular-nums">
        {inr(r.account_received_paise / 100)}
        {r.rule === "p5_first" && (
          <div className="text-xs text-txt-secondary">cap {inr(r.cap_paise / 100)}</div>
        )}
      </td>
      <td className="px-3 py-2 text-right tabular-nums">{r.days_in_status ?? "—"}</td>
      <td className="px-3 py-2">
        <Alerts items={r.alerts} />
      </td>
      <td className="whitespace-nowrap px-3 py-2 text-xs">
        <Link
          to={`/bookings/${r.booking_id}`}
          className="underline"
          data-testid={`agreement-desk-open-${r.booking_id}`}
        >
          Open
        </Link>
        {(r.can_ask_full_p5 || r.status === "Ready for agreement") && (
          <Link
            to={`/bookings/${r.booking_id}#agreement`}
            className="ml-2 underline"
            data-testid={`agreement-desk-act-${r.booking_id}`}
          >
            {r.status === "Ready for agreement" ? "Agreement done" : "Ask for full P5"}
          </Link>
        )}
      </td>
    </tr>
  );
}

export default function AgreementDesk() {
  const [status, setStatus] = useState("");
  const [f, setF] = useState({ project_id: "", block_id: "", family: "" });
  const params = { status, ...f };
  const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v)).toString();
  const { data, loading } = useFetch(`/bookings/agreement-desk/list${q ? `?${q}` : ""}`, [q]);
  const { data: projects } = useFetch("/projects?page_size=100&with_total=false");
  const { data: blocks } = useFetch(
    f.project_id ? `/blocks?project_id=${f.project_id}&page_size=200` : null,
    [f.project_id],
  );
  const counts = data?.counts || {};
  const busy = loading && !data;
  return (
    <div className="space-y-4" data-testid="agreement-desk-page">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">Agreement desk</h1>
          <p className="text-sm text-txt-secondary">
            Who is ready to sign, who still has P5 left, and whose Account billing has gone beyond
            10 %.
          </p>
          {data?.account_beyond_cap_count > 0 && (
            <p
              className="mt-2 rounded-md bg-brick-50 px-3 py-1.5 text-sm font-semibold text-brick"
              data-testid="desk-beyond-cap-count"
            >
              Account billing beyond 10 % — agreement pending: {data.account_beyond_cap_count}
            </p>
          )}
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => download(params, "xlsx")}
            data-testid="agreement-desk-excel"
          >
            <Download className="mr-1 h-4 w-4" /> Excel
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => download(params, "pdf")}
            data-testid="agreement-desk-pdf"
          >
            <FileText className="mr-1 h-4 w-4" /> PDF
          </Button>
        </div>
      </div>
      <div className="flex flex-wrap gap-2 text-sm">
        <select
          className="rounded-md border px-2 py-1"
          value={f.project_id}
          onChange={(e) => setF({ project_id: e.target.value, block_id: "", family: f.family })}
          data-testid="agreement-desk-project"
        >
          <option value="">All projects</option>
          {(projects?.items || []).map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
        <select
          className="rounded-md border px-2 py-1"
          value={f.block_id}
          onChange={(e) => setF({ ...f, block_id: e.target.value })}
          disabled={!f.project_id}
          data-testid="agreement-desk-tower"
        >
          <option value="">All towers</option>
          {(blocks?.items || []).map((x) => (
            <option key={x.id} value={x.id}>
              {x.name}
            </option>
          ))}
        </select>
        <label className="flex items-center gap-1" data-testid="agreement-desk-family">
          <input
            type="checkbox"
            checked={f.family === "true"}
            onChange={(e) => setF({ ...f, family: e.target.checked ? "true" : "" })}
          />
          Family only
        </label>
      </div>
      <div className="flex flex-wrap gap-2" data-testid="agreement-desk-filters">
        {["", ...STATUSES].map((s) => (
          <button
            key={s || "all"}
            onClick={() => setStatus(s)}
            className={cn(
              "rounded-full border px-3 py-1 text-sm transition-colors",
              status === s
                ? "border-[var(--accent)] bg-[var(--accent)] text-white"
                : "hover:bg-warm-100",
            )}
            data-testid={`agreement-desk-filter-${s ? s.toLowerCase().replace(/[^a-z]+/g, "-") : "all"}`}
          >
            {s || "All"} {s ? `(${counts[s] || 0})` : ""}
          </button>
        ))}
      </div>
      <Card className="overflow-x-auto p-0">
        {busy && <Skeleton className="h-40" />}
        {!busy && !data?.items?.length && <EmptyState title="No bookings here" />}
        {!busy && !!data?.items?.length && (
          <table className="w-full text-sm" data-testid="agreement-desk-table">
            <thead className="bg-warm-100 text-left text-xs uppercase text-txt-secondary">
              <tr>
                <th className="px-3 py-2">Booking</th>
                <th className="px-3 py-2">Customer</th>
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2 text-right">P5</th>
                <th className="px-3 py-2 text-right">Account vs cap</th>
                <th className="px-3 py-2 text-right">Days</th>
                <th className="px-3 py-2">Alerts</th>
                <th className="px-3 py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((r) => (
                <Row key={r.booking_id} r={r} />
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
