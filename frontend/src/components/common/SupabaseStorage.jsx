import { Cloud } from "lucide-react";

const TONE = { ok: "text-txt-secondary", amber: "text-amber-700", red: "text-red-700" };
const gb = (b) => (b / 1024 ** 3).toFixed(2);
const mb = (b) => (b / 1048576).toFixed(1);
const when = (iso) => (iso ? new Date(iso).toLocaleString("en-IN") : "never");

/** 3V-D r2: how routing came on (self-check / request on host) or why it is off. */
function RoutingVia({ r }) {
  if (!r) return null;
  return (
    <span
      className={`block text-xs ${r.on ? "text-txt-secondary" : "text-amber-700"}`}
      data-testid="ops-supabase-routing-via"
      data-state={r.on ? "on" : "off"}
    >
      Routing: {r.on ? `on — ${r.via}${r.at ? ` (${when(r.at)})` : ""}` : `off — ${r.reason}`}
    </span>
  );
}

/** 3SB REQ-523: Supabase storage — connected · used of plan · last integrity check, by bucket and kind. */
export function SupabaseStorage({ s }) {
  if (!s) return null;
  if (!s.configured || !s.connected)
    return (
      <p
        className={`mt-2 flex items-center gap-1.5 text-sm font-medium ${s.configured ? "text-red-700" : "text-txt-muted"}`}
        data-testid="ops-supabase-storage"
        data-state={s.configured ? "down" : "off"}
      >
        <Cloud className="h-3.5 w-3.5" /> Supabase storage: {s.message}
        {s.media_folder ? ` · Media folder: ${s.media_folder}` : ""}
        <RoutingVia r={s.routing_via} />
      </p>
    );
  const ig = s.integrity;
  return (
    <div
      className="mt-2 space-y-1 text-sm"
      data-testid="ops-supabase-storage"
      data-state="connected"
    >
      <p
        className={`flex items-center gap-1.5 font-medium ${TONE[s.tone]}`}
        data-testid="ops-supabase-used"
      >
        <Cloud className="h-3.5 w-3.5" /> Supabase storage: connected · {gb(s.used_bytes)} GB used
        of {gb(s.plan_bytes)} GB plan ({s.percent} %) · last integrity check {when(ig?.at)}
        {ig ? ` (${ig.missing_count ? `${ig.missing_count} missing` : "nothing missing"})` : ""}
      </p>
      <RoutingVia r={s.routing_via} />
      {ig?.without_record_count > 0 && (
        <p className="text-xs text-amber-700" data-testid="ops-supabase-without-record">
          {ig.without_record_count} stored file{ig.without_record_count === 1 ? "" : "s"} with no
          record (listed only, nothing deleted)
        </p>
      )}
      <ul className="ml-5 space-y-0.5 text-xs text-txt-muted" data-testid="ops-supabase-breakdown">
        {s.by_bucket.map((r) => (
          <li key={`${r.bucket}-${r.kind}`} data-testid={`ops-supabase-${r.bucket}-${r.kind}`}>
            {r.bucket} · {r.kind}: {mb(r.bytes)} MB · {r.objects.toLocaleString("en-IN")} objects
          </li>
        ))}
      </ul>
      <p className="text-xs text-txt-muted" data-testid="ops-supabase-media-folder">
        Media folder: {s.media_folder}
      </p>
      {s.migration && (
        <p className="text-xs text-txt-muted" data-testid="ops-supabase-migration">
          Move from Emergent storage: {s.migration.state} · {s.migration.copied} copied and verified
          · {mb(s.migration.bytes || 0)} MB · {s.migration.missing ?? 0} missing
        </p>
      )}
    </div>
  );
}
