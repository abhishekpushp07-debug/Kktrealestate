"""MC1b lab proof (JRN-549/550, Q-194/195) on a COPY: verified backup → stamping while Home + a booking are timed →
0 rows without a company, money identical (Q-96 checksum + per-collection digest) → a second run changes nothing.
Usage: python tools/lab/mc1_stamp_lab.py --src test_database|ARCHIVE[:db] --dst kkt_mc1_x [--audit-rows N]
[--fail C] --out F"""

import argparse
import asyncio
import json
import os
import statistics
import subprocess
import sys
import threading
import time

import httpx
from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from r3_speed_ab import BYPASS, login, pct  # noqa: E402

PORT = 8071


def restore(src: str, dst: str) -> None:
    url = os.environ["MONGO_URL"]
    if src.endswith(".gz") or ":" in src:
        arch, _, sdb = src.partition(":")
        subprocess.run(f'mongorestore --uri "{url}" --gzip --archive={arch} --quiet --nsFrom="{sdb or "kkt_volume"}.*" '
                       f'--nsTo="{dst}.*" --drop', shell=True, check=True)  # fmt: skip
    else:
        subprocess.run(f'mongodump --uri "{url}" --db={src} --archive --quiet | mongorestore --uri "{url}" --archive '
                       f'--quiet --nsFrom="{src}.*" --nsTo="{dst}.*" --drop', shell=True, check=True)  # fmt: skip


def grow_audit(db, n: int) -> int:
    """A 1 M-row audit copy: existing rows repeated with new ids (company as in the source rows)."""
    have = db.audit_logs.estimated_document_count()
    src = list(db.audit_logs.find({}, {"_id": 0}).limit(20000))
    i = 0
    while have < n:
        batch = []
        for r in src[: min(len(src), n - have)]:
            i += 1
            batch.append({**r, "id": f"mc1lab-{i}"})
        db.audit_logs.insert_many(batch, ordered=False)
        have += len(batch)
    return have


def env_for(dst: str) -> dict:
    return {**os.environ, "DB_NAME": dst, "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS, "KKT_ROLE": "test", "BACKUP_ENABLED": "0",
            "DEMO_AUTO_REFRESH": "false", "SEEDER_AS_OF_ENABLED": "false", "KKT_JOB_SETTLE_S": "86400", "MC1_STAMP": "off",
            "MC1_STAMP_BACKUP": "local", "KKT_STORAGE_GUARD": "1", "MC1_STAMP_SETTLE_S": "6"}  # fmt: skip


def serve(dst: str):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(PORT)],
                         cwd=BACKEND, env=env_for(dst), stdout=open(f"{os.environ.get('KKT_LAB_TMP', '/var/lib/kkt_lab')}/mc1lab_{PORT}.log", "w"),
                         stderr=subprocess.STDOUT, start_new_session=True)  # fmt: skip
    for _ in range(600):
        try:
            if httpx.get(f"http://127.0.0.1:{PORT}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return p
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1)
    raise SystemExit("lab backend did not start")


def sampler(base, h, bk, stop, out):
    with httpx.Client(base_url=base, headers=h, timeout=60) as c:
        while not stop.is_set():
            for name, path in (("Home", "/api/home/bundle"), ("booking", f"/api/bookings/{bk}")):
                t = time.perf_counter()
                r = c.get(path)
                out.setdefault(name, []).append((time.perf_counter() - t) * 1000 if r.status_code == 200 else None)


def timed(base, h, bk, secs=None, until=None):
    out, stop = {}, threading.Event()
    ths = [threading.Thread(target=sampler, args=(base, h, bk, stop, out)) for _ in range(3)]
    for t in ths:
        t.start()
    if until:
        until()
    else:
        time.sleep(secs)
    stop.set()
    for t in ths:
        t.join()
    return {k: {"n": len(v), "errors": sum(x is None for x in v), "p95": pct([x for x in v if x], 0.95),
                "median": round(statistics.median([x for x in v if x]), 1)} for k, v in out.items()}  # fmt: skip


def stamp_proc(dst: str, fail: str | None, force: bool = False) -> dict:
    code = ("import asyncio,json;from services import company_stamp as s;from db import db\n"
            "async def m():\n"
            f"    if {force!r}: await db.platform_settings.delete_one({{'key':'mc1_stamp'}})\n"
            f"    r=await s.run(fail={({fail} if fail else None)!r})\n"
            "    print('RESULT '+json.dumps(r,default=str))\n"
            "asyncio.run(m())")  # fmt: skip
    t = time.perf_counter()
    p = subprocess.run([sys.executable, "-c", code], cwd=BACKEND, env=env_for(dst), capture_output=True, text=True)
    line = next((x for x in p.stdout.splitlines() if x.startswith("RESULT ")), None)
    if not line:
        raise SystemExit(p.stdout[-2000:] + p.stderr[-3000:])
    return {**json.loads(line[7:]), "wall_s": round(time.perf_counter() - t, 1)}


def checksum(dst: str) -> str:
    return subprocess.run([sys.executable, "tools/checksum_3p.py", "--stable"], cwd=BACKEND, env=env_for(dst),
                          capture_output=True, text=True).stdout  # fmt: skip


def missing(db) -> dict:
    sys.path.insert(0, BACKEND)
    from core import company_scope as cs

    have = set(db.list_collection_names())
    out = {}
    for c in sorted((cs.SCOPED - cs.AUDIT) & have):
        q = {"company_id": None, **({"key": {"$in": sorted(cs.COMPANY_SETTINGS)}} if c == "settings" else {})}
        if n := db[c].count_documents(q):
            out[c] = n
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    ap.add_argument("--audit-rows", type=int, default=0)
    ap.add_argument("--fail")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.dst)
    cli = MongoClient(os.environ["MONGO_URL"])
    restore(a.src, a.dst)
    db = cli[a.dst]
    rep = {"src": a.src, "dst": a.dst, "rows_without_company_before": missing(db)}
    if a.audit_rows:
        rep["audit_rows"] = grow_audit(db, a.audit_rows)
    p = serve(a.dst)
    try:
        base = f"http://127.0.0.1:{PORT}"
        h = login(base)
        bk = httpx.get(f"{base}/api/bookings", params={"page_size": 5}, headers=h).json()["items"][0]["id"]
        rep["baseline"] = timed(base, h, bk, secs=40)
        q96_before = checksum(a.dst)  # after start-up's own back-fills, right before stamping
        box = {}
        rep["during"] = timed(base, h, bk, until=lambda: box.update(r=stamp_proc(a.dst, a.fail)))
        first = box["r"]
        rep["first_run"] = {k: first.get(k) for k in ("state", "took_s", "wall_s", "stamped", "failed", "backup")}
        rep["first_run"]["per_collection"] = [
            r for r in first.get("results", []) if r.get("stamped") or not r["verified"]
        ]
        rep["system_health_after_first"] = (
            httpx.get(f"{base}/api/admin/ops", headers=h, timeout=60).json().get("company_lock")
        )
        rep["second_run"] = {k: v for k, v in stamp_proc(a.dst, None).items() if k in ("state", "skipped", "stamped")}
        if not a.fail:
            forced = stamp_proc(a.dst, None, force=True)  # watermark removed: the data pass itself changes nothing
            rep["forced_rerun"] = {k: v for k, v in forced.items() if k != "results"}
        st = httpx.get(f"{base}/api/admin/ops", headers=h, timeout=60).json().get("company_lock")
        rep["system_health"] = st
        if a.fail:
            c = a.fail
            rep["fail_case"] = {"collection": c, "rows_visible_to_kkt": db[c].count_documents({}),
                                "mode": httpx.get(f"{base}/api/admin/scope", headers=h).json()["modes"].get(c, "observe")}  # fmt: skip
    finally:
        os.killpg(p.pid, 15)
        p.wait(30)
    rep["rows_without_company_after"] = missing(db)
    rep["audit_pre_cutover_company_less"] = db.audit_logs.count_documents({"company_id": None})
    rep["q96_identical"] = q96_before == checksum(a.dst)
    for k in ("Home", "booking"):
        b, d = rep["baseline"][k]["p95"], rep["during"][k]["p95"]
        rep.setdefault("q194", {})[k] = {"baseline_p95": b, "during_p95": d, "ratio": round(d / b, 2) if b else None}
    json.dump(rep, open(a.out, "w"), indent=1, default=str)
    print(json.dumps({k: rep[k] for k in ("first_run", "second_run", "q194", "q96_identical",
                                          "rows_without_company_after")}, default=str)[:3000])  # fmt: skip
    cli.drop_database(a.dst)


if __name__ == "__main__":
    main()
