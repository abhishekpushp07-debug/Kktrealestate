import { useState } from "react";
import { toast } from "sonner";
import { Activity, Check, Smartphone, X } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { useSiteReports } from "@/lib/siteReports";
import { fmtDateTime } from "@/lib/format";

const BTN =
  "inline-flex min-h-[36px] items-center rounded-full px-3 text-xs font-semibold disabled:opacity-60";

function Row({ r, kind, canAct, act }) {
  const [name, setName] = useState(null);
  const when =
    kind === "pending"
      ? `Asked ${fmtDateTime(r.asked_at)}`
      : `Linked ${fmtDateTime(r.linked_at || r.approved_at)}`;
  return (
    <li
      className="flex flex-wrap items-center gap-2 rounded-xl border border-warm-200 p-3"
      data-testid={`owner-app-${kind}-${r.id}`}
    >
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-semibold text-ink-950">
          {r.person} · {name === null ? r.device_name : ""}
          {name !== null && (
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              maxLength={60}
              className="ml-1 w-40 rounded border border-warm-300 px-2 py-0.5 text-sm"
              data-testid={`owner-app-rename-input-${r.id}`}
            />
          )}
        </p>
        <p className="text-xs text-txt-muted">
          {r.role}
          {r.identifier && (
            <span data-testid={`owner-app-identifier-${r.id}`}>
              {" "}
              · {r.identified_by === "email" ? "Email" : "Phone"} {r.identifier}
            </span>
          )}{" "}
          · {when}
          {kind === "linked" &&
            ` · Last seen ${r.last_seen_at ? fmtDateTime(r.last_seen_at) : "—"}`}
          {r.status === "approved" && " · waiting for the phone to collect its key"}
        </p>
      </div>
      {canAct && kind === "pending" && (
        <>
          <button
            type="button"
            className={`${BTN} bg-ink-950 text-warm-50`}
            onClick={() => act(r, "approve")}
            data-testid={`owner-app-approve-${r.id}`}
          >
            Approve
          </button>
          <button
            type="button"
            className={`${BTN} bg-warm-100 text-ink-950`}
            onClick={() => act(r, "reject")}
            data-testid={`owner-app-reject-${r.id}`}
          >
            Reject
          </button>
        </>
      )}
      {canAct && kind === "linked" && name === null && (
        <>
          <button
            type="button"
            className={`${BTN} bg-warm-100 text-ink-950`}
            onClick={() => setName(r.device_name)}
            data-testid={`owner-app-rename-${r.id}`}
          >
            Rename
          </button>
          <button
            type="button"
            className={`${BTN} bg-[var(--danger-bg,#fdecea)] text-[var(--danger,#b42318)]`}
            onClick={() => act(r, "revoke")}
            data-testid={`owner-app-revoke-${r.id}`}
          >
            Revoke
          </button>
        </>
      )}
      {name !== null && (
        <button
          type="button"
          className={`${BTN} bg-ink-950 text-warm-50`}
          onClick={() => act(r, "rename", name.trim()).then(() => setName(null))}
          disabled={!name.trim()}
          data-testid={`owner-app-rename-save-${r.id}`}
        >
          Save
        </button>
      )}
    </li>
  );
}

function List({ title, rows, kind, canAct, act }) {
  return (
    <section className="space-y-2">
      <h4 className="text-sm font-bold text-ink-950">{title}</h4>
      {rows.length ? (
        <ul className="space-y-2">
          {rows.map((r) => (
            <Row key={r.id} r={r} kind={kind} canAct={canAct} act={act} />
          ))}
        </ul>
      ) : (
        <p className="text-sm text-txt-muted" data-testid={`owner-app-${kind}-empty`}>
          None
        </p>
      )}
    </section>
  );
}

/** OA2 REQ-1166: runs every live owner-app report as the Owner and shows ✓/✗, the time and any error. */
function ReportHealth() {
  const [res, setRes] = useState(null);
  const [busy, setBusy] = useState(false);
  const run = async () => {
    setBusy(true);
    try {
      setRes((await api.get("/owner-app/admin/report-health")).data);
    } catch (e) {
      toast.error(errMsg(e));
    }
    setBusy(false);
  };
  return (
    <section className="space-y-2" data-testid="owner-app-report-health">
      <button
        type="button"
        className={`${BTN} gap-1 bg-warm-100 text-ink-950`}
        onClick={run}
        disabled={busy}
        data-testid="owner-app-report-health-btn"
      >
        <Activity className="h-4 w-4" />
        {busy ? "Checking reports…" : "Report health"}
      </button>
      {res && (
        <ul className="space-y-1" data-testid="owner-app-report-health-list">
          {res.reports.map((r) => (
            <li
              key={r.id}
              className="flex flex-wrap items-center gap-2 text-sm"
              data-testid={`owner-app-health-${r.id}`}
            >
              {r.ok ? (
                <Check className="h-4 w-4 text-[var(--success,#027a48)]" aria-label="matches" />
              ) : (
                <X className="h-4 w-4 text-[var(--danger,#b42318)]" aria-label="does not match" />
              )}
              <span className="font-semibold text-ink-950">{r.code}</span>
              <span className="text-txt-secondary">{r.name}</span>
              <span className="text-txt-muted" data-testid={`owner-app-health-ms-${r.id}`}>
                {r.ms} ms
              </span>
              {r.error && (
                <span
                  className="text-[var(--danger,#b42318)]"
                  data-testid={`owner-app-health-error-${r.id}`}
                >
                  {r.error}
                </span>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

/** OA1 REQ-1147/1149: Settings → Owner app (KKT only). The Owner acts; a Super Admin sees the lists read-only. */
export function OwnerAppCard() {
  const site = useSiteReports();
  const { data, reload } = useFetch(site.manage ? "/owner-app/admin/links" : null);
  if (!data) return null;
  const act = async (r, what, name) => {
    try {
      if (what === "rename")
        await api.patch(`/owner-app/admin/links/${r.id}`, { device_name: name });
      else await api.post(`/owner-app/admin/links/${r.id}/${what}`);
      toast.success(
        {
          approve: "Phone approved",
          reject: "Request rejected",
          revoke: "Phone revoked",
          rename: "Renamed",
        }[what],
      );
    } catch (e) {
      toast.error(errMsg(e));
    }
    reload();
  };
  return (
    <div className="card space-y-4 p-5" data-testid="owner-app-settings">
      <div className="flex flex-wrap items-center gap-3">
        <Smartphone className="h-5 w-5 text-txt-muted" />
        <h3 className="text-base font-bold text-ink-950">Owner app (हिंदू)</h3>
        {!data.can_act && (
          <span
            className="rounded-full bg-warm-100 px-3 py-1 text-xs font-semibold text-txt-secondary"
            data-testid="owner-app-read-only"
          >
            Read only — only the Owner approves phones
          </span>
        )}
      </div>
      <p className="text-sm text-txt-secondary">
        A phone links with the person&apos;s company code, email (or phone) and website PIN, then
        waits here for the Owner. How it works is in the owner-app guide (docs/owner-app/README.md).
      </p>
      <List
        title="Pending requests"
        rows={data.pending}
        kind="pending"
        canAct={data.can_act}
        act={act}
      />
      <List
        title="Linked phones"
        rows={data.linked}
        kind="linked"
        canAct={data.can_act}
        act={act}
      />
      <ReportHealth />
    </div>
  );
}
