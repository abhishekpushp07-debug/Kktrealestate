import { useState } from "react";
import { RefreshCw } from "lucide-react";
import { invalidateCatalogues, useCataloguesStale } from "@/hooks/useCatalogues";

/** 3P REQ-556: shown only while the last master-list refresh failed; the last good list stays in use. */
export function CataloguesStaleLine() {
  const stale = useCataloguesStale();
  const [busy, setBusy] = useState(false);
  if (!stale) return null;
  const refresh = () => {
    setBusy(true);
    invalidateCatalogues()
      .catch(() => {})
      .finally(() => setBusy(false));
  };
  return (
    <p
      className="mb-4 flex items-center gap-2 rounded-md bg-amber2-50 px-3 py-2 text-sm"
      role="status"
      data-testid="catalogues-stale-line"
    >
      List may be out of date —
      <button
        type="button"
        className="inline-flex items-center gap-1 font-semibold underline"
        onClick={refresh}
        disabled={busy}
        data-testid="catalogues-stale-refresh"
      >
        <RefreshCw className="h-3.5 w-3.5" /> Refresh
      </button>
    </p>
  );
}
