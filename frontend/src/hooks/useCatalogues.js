import { useEffect, useRef, useState } from "react";
import api from "@/lib/api";
import { idbGet, idbSet } from "@/lib/idb";
import { onSessionReset, sessionUid } from "@/lib/session";

const KEY = "catalogues_v1";
let mem = null;
let memAt = 0;
let stale = false;
const subs = new Set();
const FRESH_MS = 30000; // 3P-A: another user's change shows within 60 s — a form opened later revalidates

let inflight = null;
onSessionReset(() => {
  mem = null;
  inflight = null;
});
export async function loadCatalogues(force = false) {
  if (mem && !force) return mem;
  if (inflight) return inflight; // dedupe: many fields mount at once on a form (a revalidate too)
  if (force) memAt = Date.now(); // one revalidate per window, even when it fails
  inflight = _loadCatalogues(force).finally(() => {
    inflight = null;
  });
  return inflight;
}

async function _loadCatalogues(force) {
  const own = (c) => (c && c.uid === sessionUid() ? c : null); // a cache left by another user is never used
  const cached = !force ? own(await idbGet(KEY)) : null;
  const headers = cached?.etag ? { "If-None-Match": cached.etag } : {};
  try {
    const r = await api.get("/catalogues", {
      headers,
      validateStatus: (s) => s === 200 || s === 304,
    });
    mem = r.status === 304 && cached ? cached.data : r.data;
    memAt = Date.now();
    stale = false;
    await idbSet(KEY, {
      uid: sessionUid(),
      etag: r.headers.etag,
      version: mem?.version,
      data: mem,
    });
  } catch (e) {
    stale = true; // keep the last good list (this tab's, else this user's saved copy)
    if (!mem) mem = cached?.data || own(await idbGet(KEY))?.data || null;
    subs.forEach((f) => f(mem)); // tell every listener, so the "out of date" line shows
    if (!mem) throw e;
    return mem;
  }
  subs.forEach((f) => f(mem));
  return mem;
}

export const invalidateCatalogues = () => loadCatalogues(true);

// Returns the whole bundle; `types[type]` is [{id, code, label, parent_id, meta}].
export function useCatalogues() {
  const [data, setData] = useState(mem);
  const [isStale, setStale] = useState(stale);
  const mounted = useRef(true);
  useEffect(() => {
    mounted.current = true;
    const f = (d) => {
      if (!mounted.current) return;
      setData(d);
      setStale(stale);
    };
    subs.add(f);
    if (!mem) {
      idbGet(KEY).then((c) => {
        if (c?.data && c.uid === sessionUid() && !mem && mounted.current) setData(c.data);
      });
      loadCatalogues().catch(() => {});
    } else if (Date.now() - memAt > FRESH_MS) {
      loadCatalogues(true).catch(() => {}); // cheap: ETag → 304 when nothing changed
    }
    return () => {
      mounted.current = false;
      subs.delete(f);
    };
  }, []);
  const opts = (type, parentId) =>
    (data?.types?.[type] || [])
      .filter((i) => !parentId || i.parent_id === parentId)
      .map((i) => ({
        value: i.id,
        label: i.label,
        sub: i.code,
        meta: i.meta,
        parent_id: i.parent_id,
      }));
  const label = (type, id) => (data?.types?.[type] || []).find((i) => i.id === id)?.label || "";
  return {
    catalogues: data,
    loading: !data,
    opts,
    label,
    version: data?.version,
    stale: isStale,
    refresh: invalidateCatalogues,
  };
}

// 3P REQ-556: a refresh failed → the last good list stays, with this line (no fetch of its own)
export function useCataloguesStale() {
  const [isStale, setStale] = useState(stale);
  useEffect(() => {
    const f = () => setStale(stale);
    subs.add(f);
    return () => subs.delete(f);
  }, []);
  return isStale;
}
