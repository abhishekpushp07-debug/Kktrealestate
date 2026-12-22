import { useState } from "react";
import { Link } from "react-router-dom";
import { ExternalLink } from "lucide-react";
import { useFetch } from "@/hooks/useList";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/context/AuthContext";
import { LaunchResetSummary } from "@/components/admin/LaunchResetSummary";
import { Changes, personTag } from "./HistoryRow";

const LINKS = {
  booking: (id) => `/bookings/${id}`,
  customer: (id) => `/customers/${id}`,
  flat: (id) => `/flats/${id}`,
  project: (id) => `/projects/${id}`,
  role: () => "/roles",
  user: () => "/users",
  lead: () => "/leads",
  payment: () => "/payments",
};

function Mini({ items, testId }) {
  if (!items) return <Skeleton className="h-20" />;
  if (!items.length) return <p className="text-xs text-txt-secondary">Nothing else to show.</p>;
  return (
    <ol className="space-y-3" data-testid={testId}>
      {items.map((r) => (
        <li key={r.id} className="border-l-2 border-ink-100 pl-3 text-sm">
          <div className="text-xs text-txt-secondary">{r.at_ist}</div>
          <div>
            <b>{r.person?.name}</b> {r.action}
            {r.kind !== "login" && (
              <span className="text-xs text-txt-secondary"> · {r.record.label}</span>
            )}
          </div>
          <Changes changes={r.changes} />
        </li>
      ))}
    </ol>
  );
}

export function HistoryDetail({ row, onClose }) {
  const { user } = useAuth();
  const [tab, setTab] = useState("change");
  const { data: d } = useFetch(row ? `/history/${row.id}` : null);
  const rec = row && row.kind !== "login" && row.record.id;
  const { data: story } = useFetch(
    rec && tab === "record"
      ? `/history/record?entity_type=${row.record.type}&entity_id=${row.record.id}`
      : null,
  );
  const { data: near } = useFetch(row && tab === "around" ? `/history/${row.id}/around` : null);
  const link = rec && LINKS[row.record.type]?.(row.record.id);
  const tabs = [
    ["change", "This change"],
    ...(rec ? [["record", "Whole record history"]] : []),
    ["around", "Same person ±30 min"],
  ];
  return (
    <Sheet open={!!row} onOpenChange={(o) => !o && (onClose(), setTab("change"))}>
      <SheetContent
        className="w-full overflow-y-auto sm:max-w-xl"
        data-testid="history-detail-sheet"
      >
        {row && (
          <>
            <SheetHeader>
              <SheetTitle className="text-base">{row.action}</SheetTitle>
              <p className="text-xs text-txt-secondary" data-testid="history-detail-person">
                {personTag(row.person)} · {row.at_ist}
              </p>
              {row.action === "Launch reset" && user?.lr_card && (
                <div>
                  <LaunchResetSummary auditId={row.id} testId="history-launch-reset-pdf" />
                </div>
              )}
            </SheetHeader>
            <div className="mt-4 flex gap-1 border-b text-sm">
              {tabs.map(([k, l]) => (
                <button
                  key={k}
                  type="button"
                  onClick={() => setTab(k)}
                  className={`-mb-px border-b-2 px-3 py-2 ${tab === k ? "border-ink-950 font-semibold" : "border-transparent text-txt-secondary"}`}
                  data-testid={`history-detail-tab-${k}`}
                >
                  {l}
                </button>
              ))}
            </div>
            <div className="mt-4 space-y-3">
              {tab === "change" &&
                (d ? (
                  <>
                    {row.kind !== "login" && (
                      <p className="text-sm">
                        {d.module} · <b>{d.record.label}</b>
                        {link && (
                          <Link
                            to={link}
                            className="ml-2 inline-flex items-center gap-1 text-xs underline"
                            data-testid="history-detail-open-record"
                          >
                            Open record <ExternalLink className="h-3 w-3" />
                          </Link>
                        )}
                      </p>
                    )}
                    <Changes changes={d.changes} testId="history-detail-changes" />
                    <dl className="grid grid-cols-3 gap-1 text-xs text-txt-secondary">
                      {Object.entries(d.context || {}).map(([k, v]) => (
                        <div key={k} className="col-span-3">
                          {k.replace(/_id$/, "").replace(/_/g, " ")}: {String(v)}
                        </div>
                      ))}
                      {d.ip && <div className="col-span-3">IP: {d.ip}</div>}
                      {d.archived && <div className="col-span-3">From the archive</div>}
                    </dl>
                  </>
                ) : (
                  <Skeleton className="h-24" />
                ))}
              {tab === "record" && <Mini items={story?.items} testId="history-record-story" />}
              {tab === "around" && <Mini items={near?.items} testId="history-around-list" />}
            </div>
          </>
        )}
      </SheetContent>
    </Sheet>
  );
}
