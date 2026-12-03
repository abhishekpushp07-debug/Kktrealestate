"""MC1d lab-only 2-company counter race (SCRATCH copy, never the preview): KKT and a second company draw the same series
at the same moment — PROCS processes × TASKS concurrent draws per company per series, existing KKT series and brand-new
ones (the first upsert races the per-company unique index). Each company must get its own clean 1-step sequence: no
duplicate, no gap, KKT continuing from its old counter, the second company from 1.
python tools/lab/mc1_counter_race.py --src test_database --out F"""

import argparse
import asyncio
import json
import os
import subprocess
import sys
import time

from pymongo import MongoClient

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "tools", "lab"))
from mc1_isolation_smoke import second_company  # noqa: E402
from mc1_stamp_lab import env_for, restore, stamp_proc  # noqa: E402

NEW = [("mc1race", "fresh-a"), ("mc1race", "fresh-b")]


async def draw(series: list, companies: list, tasks: int) -> dict:
    from core import company_scope as cs
    from services import company_home
    from utils import next_number

    await company_home.refresh_modes()
    await company_home.load_home(persist=False)
    errors = []

    async def one(cid, s, k):
        with cs.use_company(cid, "mc1_counter_race"):
            try:
                return [cid, s, k, await next_number(s, k)]
            except Exception as e:  # noqa: BLE001 — counted, the race must have none
                errors.append(f"{type(e).__name__}: {e}"[:200])
                return None

    jobs = [one(c, s, k) for _ in range(tasks) for s, k in series for c in companies]
    got = await asyncio.gather(*jobs)
    return {"drawn": [g for g in got if g], "errors": errors, "enforced_counters": cs.MODES.get("counters")}


def child(a):
    series = json.loads(a.series)
    out = asyncio.run(draw([tuple(x) for x in series], json.loads(a.companies), a.tasks))
    print(json.dumps(out))


def main(a):
    assert a.dst not in ("test_database", os.environ.get("DB_NAME")), "scratch copies only"
    from tools._env import bind_db

    bind_db(a.dst)
    db = MongoClient(os.environ["MONGO_URL"])[a.dst]
    restore(a.src, a.dst)
    stamp = stamp_proc(a.dst, None)
    kkt = db.companies.find_one({}, sort=[("created_at", 1)])["id"]
    two = second_company(db)["company_id"]
    old = list(db.counters.find({"company_id": kkt}, {"_id": 0, "scope": 1, "key": 1, "seq": 1}).limit(a.series_n))
    series = [(c["scope"], c["key"]) for c in old] + NEW
    start = {(kkt, c["scope"], c["key"]): c["seq"] for c in old}
    env = {**env_for(a.dst), "MC1_ENFORCE": "auto"}
    args = ["--child", "--series", json.dumps(series), "--companies", json.dumps([kkt, two]), "--tasks", str(a.tasks)]
    t0 = time.time()
    procs = [subprocess.Popen([sys.executable, __file__, *args, "--out", "-"], cwd=BACKEND, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for _ in range(a.procs)]  # fmt: skip
    res = [json.loads(p.communicate()[0].strip().splitlines()[-1]) for p in procs]
    secs = round(time.time() - t0, 1)
    drawn, errors = [d for r in res for d in r["drawn"]], [e for r in res for e in r["errors"]]
    per, bad = {}, []
    for cid, s, k, n in drawn:
        per.setdefault((cid, s, k), []).append(n)
    want = a.procs * a.tasks
    for cid in (kkt, two):
        for s, k in series:
            nums = sorted(per.get((cid, s, k), []))
            base = start.get((cid, s, k), 0)
            ok = nums == list(range(base + 1, base + want + 1))
            row = db.counters.find_one({"company_id": cid, "scope": s, "key": k}, {"_id": 0, "seq": 1}) or {}
            if not ok or row.get("seq") != base + want:
                bad.append({"company": "kkt" if cid == kkt else "lab2", "series": f"{s}/{k}", "base": base,
                            "n": len(nums), "dups": len(nums) - len(set(nums)), "seq": row.get("seq")})  # fmt: skip
    docs = {
        cid: db.counters.count_documents({"company_id": cid, "scope": {"$in": [s for s, _ in series]}})
        for cid in (kkt, two)
    }
    rep = {"db": a.dst, "stamp": stamp.get("state"), "enforced_counters": [r["enforced_counters"] for r in res],
           "procs": a.procs, "tasks_per_company_series": a.tasks, "series": len(series), "draws": len(drawn),
           "expected_draws": 2 * want * len(series), "errors": len(errors), "error_sample": errors[:5],
           "bad_series": len(bad), "bad": bad[:20], "counter_docs": {"kkt": docs[kkt], "lab2": docs[two]},
           "unknown_company_counters": db.counters.count_documents({"company_id": {"$nin": [kkt, two]}}),
           "secs": secs}  # fmt: skip
    json.dump(rep, open(a.out, "w"), indent=1)
    print(json.dumps(rep))
    MongoClient(os.environ["MONGO_URL"]).drop_database(a.dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="test_database")
    ap.add_argument("--dst", default="kkt_mc1_race2")
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--tasks", type=int, default=25)
    ap.add_argument("--series-n", type=int, default=12)
    ap.add_argument("--child", action="store_true")
    ap.add_argument("--series")
    ap.add_argument("--companies")
    a = ap.parse_args()
    child(a) if a.child else main(a)
