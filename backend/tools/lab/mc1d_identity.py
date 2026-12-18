"""MC1d identity drill on a lab copy (never the preview): stamp → every verified collection locks (enforce) → KKT's
screens and money read the same as with the lock rolled back to observe (switched off by hand through the API, then on
again), and the data is untouched by any switch (Q-96 before == after).
python tools/lab/mc1d_identity.py --src kkt_mc1d_r4src|ARCHIVE.gz:db --dst kkt_mc1d_x --out F"""

import argparse
import json
import os
import sys
import time
from datetime import date

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_stamp_lab import PORT, checksum, login, restore, serve, stamp_proc  # noqa: E402

TODAY = date.today().isoformat()
GETS = ["/api/projects", "/api/blocks", "/api/flats?page_size=200", "/api/customers?page_size=200",
        "/api/bookings?page_size=200", "/api/payments?page_size=200", "/api/leads?page_size=200",
        "/api/demands/register?page_size=100", "/api/home/bundle", "/api/dashboard", "/api/master/payment-modes",
        f"/api/reports/bank-receipts?from_date=2025-04-01&to_date={TODAY}", "/api/users", "/api/roles"]  # fmt: skip
POSTS = [(f"/api/powerful/fin/FIN-{i}", {"filters": {"from_date": "2025-04-01", "to_date": TODAY}})
         for i in range(1, 6)] + [(f"/api/powerful/cus/CUS-{i}", {"filters": {}}) for i in range(1, 6)]  # fmt: skip
VOLATILE = {"generated_at", "took_ms", "request_id", "server_time", "now", "as_of_time", "computed_at", "built_at",
            "cache", "cached", "age_s", "stamp", "etag", "elapsed_ms", "ms"}  # fmt: skip


def clean(v):
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if k not in VOLATILE}
    if isinstance(v, list):
        return [clean(x) for x in v]
    return v


def snap(base, h) -> dict:
    """Every surface as KKT's admin sees it (the dashboard's recent-audit list also shows the switch's own audit rows)."""
    out = {}
    with httpx.Client(base_url=base, headers=h, timeout=300) as c:
        for p in GETS:
            r = c.get(p)
            out[p] = [r.status_code, clean(r.json()) if r.status_code == 200 else None]
        if out["/api/dashboard"][1]:
            out["/api/dashboard"][1].pop("recent_audit", None)
        for p, body in POSTS:
            r = c.post(p, json=body)
            out[p] = [r.status_code, clean(r.json()) if r.status_code == 200 else None]
    return out


def switch(base, h, colls, mode) -> float:
    t = time.perf_counter()
    with httpx.Client(base_url=base, headers=h, timeout=60) as c:
        for coll in colls:
            r = c.post("/api/admin/scope/mode", json={"collection": coll, "mode": mode})
            assert r.status_code == 200, (coll, mode, r.text[:200])
    took = time.perf_counter() - t
    time.sleep(6)  # every worker re-reads the switches within 5 s
    return round(took, 1)


def diff(a, b) -> dict:
    """Differing surfaces → the first differing leaf paths (to tell a clock-moved figure from a real one)."""

    def leaves(x, y, path, out):
        if len(out) >= 6:
            return
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                leaves(x.get(k), y.get(k), f"{path}.{k}", out)
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
            for i, (u, v) in enumerate(zip(x, y)):
                leaves(u, v, f"{path}[{i}]", out)
        elif x != y:
            out.append(f"{path}: {str(x)[:60]} → {str(y)[:60]}")

    out = {}
    for p in a:
        if a[p] != b.get(p):
            out[p] = []
            leaves(a[p], b.get(p), "", out[p])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assert a.dst not in ("test_database", os.environ.get("DB_NAME")), "lab copies only"
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, a.dst)
    db = cli[a.dst]
    st = stamp_proc(a.dst, None)
    rep = {"src": a.src, "stamp": {k: st.get(k) for k in ("state", "stamped", "failed", "wall_s")},
           "enforced_by_stamp_run": len(st.get("enforced_now") or [])}  # fmt: skip
    rep["not_enforced"] = sorted(r["collection"] for r in db.scope_modes.find({"mode": {"$ne": "enforce"}}))
    rep["not_enforced_detail"] = list(db.scope_modes.find({"mode": {"$ne": "enforce"}}, {"_id": 0}))
    p = serve(a.dst)
    try:
        base = f"http://127.0.0.1:{PORT}"
        h = login(base)
        q_before = checksum(a.dst)  # after start-up's own back-fills (a copy's first boot rebuilds some rows)
        sc = httpx.get(f"{base}/api/admin/scope", headers=h, timeout=60).json()
        on = sorted(c for c, m in sc["modes"].items() if m == "enforce")
        rep["enforced_at_boot"] = len(on)
        snap(base, h)  # warm-up: start-up's read models settle before the comparison
        time.sleep(30)
        e1, e1b = snap(base, h), snap(base, h)
        rep["enforce_twice_diff"] = diff(e1, e1b)  # what moves on its own (no switch in between)
        rep["switch_off_s"] = switch(base, h, on, "observe")
        rep["enforced_after_off"] = sum(
            m == "enforce" for m in httpx.get(f"{base}/api/admin/scope", headers=h).json()["modes"].values()
        )
        o = snap(base, h)
        rep["switch_on_s"] = switch(base, h, on, "enforce")
        rep["enforced_after_on"] = sum(
            m == "enforce" for m in httpx.get(f"{base}/api/admin/scope", headers=h).json()["modes"].values()
        )
        e2 = snap(base, h)
        rep["surfaces"] = len(e1)
        rep["status_200"] = sum(v[0] == 200 for v in e1.values())
        rep["non_200"] = {k: v[0] for k, v in e1.items() if v[0] != 200}
        rep["enforce_vs_observe_diff"] = diff(e1, o)
        rep["enforce_vs_enforce_again_diff"] = diff(e1, e2)
        rep["observe_vs_enforce_again_diff"] = diff(o, e2)
        rep["refused"] = db.scope_observations.count_documents({"kind": "refused"})
        q_after = checksum(a.dst)
    finally:
        os.killpg(p.pid, 15)
        p.wait(30)
    rep["q96_identical"] = q_before == q_after == checksum(a.dst)
    rep["q96"] = q_before
    rep["audit_switches"] = db.audit_logs.count_documents({"action": "admin.scope.mode"})
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps(rep, default=str)[:3000])
    cli.drop_database(a.dst)


if __name__ == "__main__":
    main()
