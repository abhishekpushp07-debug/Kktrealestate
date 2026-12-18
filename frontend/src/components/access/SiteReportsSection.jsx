import { useEffect, useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { cn } from "@/lib/utils";

const CHOICES = [
  ["none", "No access", "No Site Reports button for this role."],
  [
    "all",
    "All reports SitePe turns On",
    "Sends no list: SitePe shows every report it has turned On.",
  ],
  ["some", "Single reports", "Only the ticked reports below."],
];

/** CX REQ-1097…1103/1116/1117: the role access screen's "Site Reports (SitePe)" section (KKT only). */
export function SiteReportsSection({ role }) {
  const { data: cat } = useFetch("/site-reports/catalog");
  const { data: cur, setData } = useFetch(`/site-reports/roles/${role.id}`);
  const [form, setForm] = useState(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (cur) setForm({ mode: cur.mode, reports: cur.reports });
  }, [cur]);
  if (!cat || !cur || !form) return <div className="h-40 animate-pulse rounded-2xl bg-warm-100" />;
  const locked = !cur.can_edit;
  const live = new Set(cat.reports.map((r) => r.id));
  const removed = form.reports.filter((id) => !live.has(id));
  const tick = (id) =>
    setForm((f) => ({
      ...f,
      reports: f.reports.includes(id) ? f.reports.filter((x) => x !== id) : [...f.reports, id],
    }));
  const changed =
    form.mode !== cur.mode ||
    (form.mode === "some" && [...form.reports].sort().join() !== [...cur.reports].sort().join());
  const save = async () => {
    setBusy(true);
    try {
      const { data } = await api.put(`/site-reports/roles/${role.id}`, {
        mode: form.mode,
        reports: form.mode === "some" ? form.reports : [],
      });
      setData(data);
      toast.success("Site Reports access saved");
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="space-y-4" data-testid="site-reports-section">
      <div>
        <h3 className="text-base font-bold text-ink-950">Site Reports (SitePe)</h3>
        <p className="text-xs text-txt-secondary">
          SitePe's own read-only construction reports. SitePe still decides which reports are On.
          {cat.source === "built_in" &&
            " The list is SitePe's built-in one until the first Check connection."}
        </p>
      </div>
      {cur.locked && (
        <p className="rounded-xl bg-gold-light px-4 py-2.5 text-xs font-semibold text-[var(--accent)]">
          Owner and Super Admin always have all reports SitePe turns On.
        </p>
      )}
      <div className="grid gap-2 sm:grid-cols-3" role="radiogroup" aria-label="Site Reports access">
        {CHOICES.map(([k, label, line]) => (
          <button
            key={k}
            type="button"
            role="radio"
            aria-checked={form.mode === k}
            disabled={locked}
            onClick={() => setForm((f) => ({ ...f, mode: k }))}
            className={cn(
              "rounded-2xl border px-4 py-3 text-left transition-colors disabled:cursor-not-allowed",
              form.mode === k
                ? "border-ink-950 bg-ink-950 text-warm-50"
                : "border-warm-200 hover:bg-warm-100",
            )}
            data-testid={`site-reports-mode-${k}`}
          >
            <span className="block text-sm font-semibold">{label}</span>
            <span
              className={cn("block text-xs", form.mode === k ? "opacity-80" : "text-txt-secondary")}
            >
              {line}
            </span>
          </button>
        ))}
      </div>
      {form.mode === "some" && (
        <div className="grid gap-1.5 sm:grid-cols-2" data-testid="site-reports-ticks">
          {cat.reports.map((r) => (
            <label
              key={r.id}
              className="flex min-h-[44px] items-center gap-3 rounded-xl border border-warm-200 px-3 py-2 text-sm"
            >
              <input
                type="checkbox"
                checked={form.reports.includes(r.id)}
                disabled={locked}
                onChange={() => tick(r.id)}
                data-testid={`site-reports-tick-${r.id}`}
              />
              <span className="flex-1">
                <span className="font-semibold text-ink-950">{r.name}</span>
                <span className="block text-xs text-txt-muted">
                  {r.group}
                  {r.on === false && " · Off at SitePe"}
                </span>
              </span>
            </label>
          ))}
          {removed.map((id) => (
            <label
              key={id}
              className="flex min-h-[44px] items-center gap-3 rounded-xl border border-dashed border-warm-300 px-3 py-2 text-sm"
              data-testid={`site-reports-removed-${id}`}
            >
              <input type="checkbox" checked disabled={locked} onChange={() => tick(id)} />
              <span className="flex-1">
                <span className="font-semibold text-txt-secondary line-through">{id}</span>
                <span className="block text-xs font-semibold text-[var(--danger,#b42318)]">
                  Removed at SitePe (never sent)
                </span>
              </span>
            </label>
          ))}
          {form.reports.filter((id) => live.has(id)).length === 0 && (
            <p className="text-xs text-txt-secondary sm:col-span-2" data-testid="site-reports-zero">
              0 ticked: this role gets no Site Reports button.
            </p>
          )}
        </div>
      )}
      {!locked && (
        <button
          type="button"
          onClick={save}
          disabled={!changed || busy}
          className="inline-flex min-h-[44px] items-center rounded-full bg-ink-950 px-5 text-sm font-semibold text-warm-50 disabled:opacity-50"
          data-testid="site-reports-save"
        >
          {busy ? "Saving…" : "Save Site Reports"}
        </button>
      )}
    </div>
  );
}
