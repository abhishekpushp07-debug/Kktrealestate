import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";

/** 3V-B REQ-722…724: Test storage (Owner / Super Admin) + files pointing to the other environment. */
export function StorageTest({ s }) {
  const { user } = useAuth();
  const [res, setRes] = useState(s?.storage_test || null);
  const [busy, setBusy] = useState(false);
  const [cross, setCross] = useState(null);
  const owner = ["Owner", "Super Admin"].includes(user?.role_name);
  const run = async () => {
    setBusy(true);
    try {
      setRes((await api.post("/admin/ops/storage/test")).data);
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  const list = async () => {
    try {
      setCross((await api.get("/admin/ops/storage/cross-env")).data);
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  const n = s?.cross_env_count ?? 0;
  return (
    <div className="mt-2 space-y-1 text-sm" data-testid="ops-storage-test">
      {owner && (
        <Button
          size="sm"
          variant="outline"
          disabled={busy}
          onClick={run}
          data-testid="ops-storage-test-btn"
        >
          {busy ? "Testing storage…" : "Test storage"}
        </Button>
      )}
      {res && (
        <p
          className={`text-xs ${res.ok ? "text-sage-700" : "font-semibold text-brick"}`}
          data-testid="ops-storage-test-result"
        >
          {res.summary}
        </p>
      )}
      {s && (
        <p
          className={`text-xs ${n ? "text-amber-700" : "text-txt-muted"}`}
          data-testid="ops-storage-cross-env"
        >
          Files pointing to the other environment: {n}
          {n > 0 && owner && (
            <button
              type="button"
              className="ml-2 underline"
              onClick={list}
              data-testid="ops-storage-cross-env-list"
            >
              show
            </button>
          )}
        </p>
      )}
      {cross && (
        <ul className="ml-5 text-xs text-txt-muted" data-testid="ops-storage-cross-env-items">
          {cross.items.map((r) => (
            <li key={`${r.collection}-${r.id}`}>
              {r.collection} · {r.id} · {r.key}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
