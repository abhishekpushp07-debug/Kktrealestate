"""MC1d lab drill for the lock's runtime safety sweep (a lab copy, never the preview):
1. drill: a company-less ledger row written behind the guard's back while ledger_entries is locked → visible again
   within one sweep (collection flipped to observe, System Health red, history + audit row), re-stamped (backup first),
   lock back only at 0 missing;
2. cost: queries per sweep, ms per sweep;
3. p95 of Home + a booking page with the sweep every 1 s vs the sweep off.
python tools/lab/mc1d_sweep_lab.py --src kkt_mc1d_r4src --out F"""

import argparse
import json
import os
import statistics
import sys
import time
import uuid

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_stamp_lab import PORT, checksum, login, restore, serve, stamp_proc  # noqa: E402

BASE = f"http://127.0.0.1:{PORT}"


def p95(xs):
    return round(statistics.quantiles(xs, n=20)[18], 1)


def timings(h, bk, n) -> dict:
    out = {"Home": [], "booking": []}
    with httpx.Client(base_url=BASE, headers=h, timeout=60) as c:
        for _ in range(n):
            for name, path in (("Home", "/api/home/bundle"), ("booking", f"/api/bookings/{bk}")):
                t = time.perf_counter()
                c.get(path).raise_for_status()
                out[name].append((time.perf_counter() - t) * 1000)
    return {k: {"p50": round(statistics.median(v), 1), "p95": p95(v)} for k, v in out.items()}


def boot(dst, sweep_s):
    os.environ["MC1_SWEEP_S"] = str(sweep_s)
    MongoClient(os.environ["MONGO_URL"])[dst].locks.delete_many({"name": "mc1_sweep"})  # the last lab server's lease
    p = serve(dst)
    return p, login(BASE)


def stop(p):
    os.killpg(p.pid, 15)
    p.wait(30)


def drill(db, h) -> dict:
    with httpx.Client(base_url=BASE, headers=h, timeout=60) as c:
        bk = db.ledger_entries.find_one({}, sort=[("booking_id", 1)])["booking_id"]
        n0 = len(c.get(f"/api/bookings/{bk}/ledger").json()["rows"])
        last = db.ledger_entries.find_one({"booking_id": bk}, sort=[("seq", -1)])
        row = {k: v for k, v in last.items() if k not in ("_id", "company_id")}
        row |= {"id": f"drill-{uuid.uuid4().hex[:8]}", "seq": last["seq"] + 1, "narration": "MC1d sweep drill"}
        t0 = time.perf_counter()
        db.ledger_entries.insert_one(row)  # behind the guard's back: no company
        seen = {"hidden_at_write": len(c.get(f"/api/bookings/{bk}/ledger").json()["rows"]) == n0}
        while time.perf_counter() - t0 < 120:
            lock = c.get("/api/admin/ops").json()["company_lock"]
            mode = c.get("/api/admin/scope").json()["modes"].get("ledger_entries")
            n = len(c.get(f"/api/bookings/{bk}/ledger").json()["rows"])
            if n == n0 + 1 and "visible_s" not in seen:
                seen["visible_s"] = round(time.perf_counter() - t0, 1)
                seen["mode_when_visible"] = mode or "observe"
            if lock.get("red") and "red_s" not in seen:
                seen |= {"red_s": round(time.perf_counter() - t0, 1), "red_line": lock.get("sweep")}
            stamped = db.ledger_entries.find_one({"id": row["id"]}).get("company_id")
            if stamped and mode == "enforce" and n == n0 + 1:
                seen |= {"relocked_s": round(time.perf_counter() - t0, 1), "visible_after_relock": True}
                break
            time.sleep(0.5)
        seen["missing_after"] = db.ledger_entries.count_documents({"company_id": None})
        seen["history"] = (db.platform_settings.find_one({"key": "mc1_sweep_history"}) or {}).get("value")
        seen["audit_rows"] = db.audit_logs.count_documents({"action": "mc1.lock.reopened"})
        seen["backups_by_sweep"] = (
            (db.platform_settings.find_one({"key": "mc1_stamp"}) or {}).get("value", {}).get("backup")
        )
        seen["red_after"] = c.get("/api/admin/ops").json()["company_lock"]["red"]
        db.ledger_entries.delete_one({"id": row["id"]})
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", default="kkt_mc1d_sweep")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=600)
    a = ap.parse_args()
    assert a.dst not in ("test_database", os.environ.get("DB_NAME")), "lab copies only"
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, a.dst)
    db = cli[a.dst]
    rep = {"stamp": stamp_proc(a.dst, None).get("state")}
    bk = db.bookings.find_one({"status": {"$ne": "Cancelled"}})["id"]
    p, h = boot(a.dst, 3)
    try:
        q_before = checksum(a.dst)
        rep["drill"] = drill(db, h)
        time.sleep(7)
        rep["sweep_cost"] = (db.platform_settings.find_one({"key": "mc1_sweep"}) or {}).get("value")
        rep["q96_identical_after_drill"] = q_before == checksum(a.dst)
    finally:
        stop(p)
    p, h = boot(a.dst, 1)
    try:
        timings(h, bk, 20)
        runs0 = ((db.platform_settings.find_one({"key": "mc1_sweep"}) or {}).get("value") or {}).get("runs", 0)
        rep["p95_sweep_every_1s"] = timings(h, bk, a.n)
        sw = (db.platform_settings.find_one({"key": "mc1_sweep"}) or {}).get("value") or {}
        rep["sweeps_during_timing"] = sw.get("runs", 0) - runs0
        rep["sweep_ms_last"] = sw.get("ms")
    finally:
        stop(p)
    p, h = boot(a.dst, 0)
    try:
        timings(h, bk, 20)
        rep["p95_sweep_off"] = timings(h, bk, a.n)
    finally:
        stop(p)
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps(rep, default=str)[:4000])
    cli.drop_database(a.dst)


if __name__ == "__main__":
    main()
