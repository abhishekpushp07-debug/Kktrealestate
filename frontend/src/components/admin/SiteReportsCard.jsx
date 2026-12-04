import { useState } from "react";
import { toast } from "sonner";
import { PlugZap } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { useAuth } from "@/context/AuthContext";
import { fmtDateTime } from "@/lib/format";

const TONE = {
  connected: "bg-[var(--success-bg,#e7f6ec)] text-[var(--success,#11743a)]",
  not_connected: "bg-warm-100 text-txt-secondary",
};

/** CX REQ-1114/1115: Settings → Site Reports (SitePe), Owner / Super Admin of KKT only. Never shows the key. */
export function SiteReportsCard() {
  const { user } = useAuth();
  const { data, setData } = useFetch(user?.platform_company ? "/site-reports/settings" : null);
  const [busy, setBusy] = useState(false);
  if (!data) return null;
  const check = async () => {
    setBusy(true);
    try {
      const r = await api.post("/site-reports/settings/check");
      setData(r.data);
      toast.success(`SitePe: ${r.data.label}`);
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="card space-y-3 p-5" data-testid="site-reports-settings">
      <div className="flex flex-wrap items-center gap-3">
        <PlugZap className="h-5 w-5 text-txt-muted" />
        <h3 className="text-base font-bold text-ink-950">Site Reports (SitePe)</h3>
        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${TONE[data.status] || "bg-[var(--danger-bg,#fdecea)] text-[var(--danger,#b42318)]"}`}
          data-testid="site-reports-status"
        >
          {data.label}
        </span>
        <button
          type="button"
          onClick={check}
          disabled={busy}
          className="ml-auto inline-flex min-h-[40px] items-center rounded-full bg-ink-950 px-4 text-sm font-semibold text-warm-50 disabled:opacity-60"
          data-testid="site-reports-check"
        >
          {busy ? "Checking…" : "Check connection"}
        </button>
      </div>
      <dl className="grid gap-2 text-sm sm:grid-cols-3">
        <div>
          <dt className="text-xs text-txt-muted">SitePe address</dt>
          <dd className="font-semibold text-ink-950" data-testid="site-reports-address">
            {data.address}
          </dd>
        </div>
        <div>
          <dt className="text-xs text-txt-muted">Last check</dt>
          <dd className="font-semibold text-ink-950" data-testid="site-reports-checked-at">
            {data.checked_at ? fmtDateTime(data.checked_at) : "Not checked yet"}
          </dd>
        </div>
        <div>
          <dt className="text-xs text-txt-muted">Reports On for KKT</dt>
          <dd className="font-semibold text-ink-950" data-testid="site-reports-on-count">
            {data.reports_on} reports On for KKT
          </dd>
        </div>
      </dl>
      <p className="text-xs text-txt-secondary">
        The key stays on BillPe's server (secret SITEPE_CLIENT_KEY). Checking shows no figures and
        uses no link.
      </p>
    </div>
  );
}
