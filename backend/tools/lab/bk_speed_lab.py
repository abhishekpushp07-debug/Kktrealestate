"""phase-bk Q-216: booking-save speed, Release 6 vs BK, on volume data (scratch copies only).
- Two copies of the prepared volume DB, one per build, each served on its own port at the same time.
- 24 rounds of 10 saves per build, interleaved save by save; the build that goes first alternates each round.
- Reports p50 / p95 per build; PASS when the BK p95 is within +10 %.
python tools/lab/bk_speed_lab.py --src kkt_volume --r6 /tmp/r6tree --bk /root/bkwt --out F.json"""

import argparse
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import date
from pathlib import Path

import requests

PREP = "kkt_bk_speed_prep"
ARMS = {"r6": ("kkt_bk_speed_r6", 8061), "bk": ("kkt_bk_speed_bk", 8062)}
BY = {"x-rate-limit-bypass": "kkt-test-bypass-local"}


def copy(src, dst):
    url = os.environ["MONGO_URL"]
    d = subprocess.Popen(["mongodump", f"--uri={url}", f"--db={src}", "--archive", "--quiet"], stdout=subprocess.PIPE)
    subprocess.run(["mongorestore", f"--uri={url}", "--archive", "--quiet", "--drop", f"--nsFrom={src}.*", f"--nsTo={dst}.*"],
                   stdin=d.stdout, check=True)  # fmt: skip
    d.wait()


def serve(tree, db, port):
    subprocess.run(["bash", "/root/bk_srv.sh", tree, db, str(port)], check=True, stdout=subprocess.DEVNULL)


def login(base):
    r = requests.post(base + "/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                      headers=BY, timeout=60)  # fmt: skip
    return {"Authorization": "Bearer " + (r.json().get("access_token") or r.json()["token"]), **BY}


def prepare(base, n):
    """Price n Available flats on the copy (their projects have a default plan) so they can be booked."""
    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[PREP]
    h = login(base)
    projects = set(db.payment_plan_assignments.distinct("project_id", {"is_default": True}))
    flats = [
        f
        for f in db.flats.find({"status": "Available", "is_deleted": {"$ne": True}}, {"_id": 0})
        if f["project_id"] in projects
    ]
    done = 0
    for f in flats:
        if done >= n:
            break
        if not f.get("cost_ready"):
            if not f.get("saleable_sqft"):
                requests.patch(f"{base}/api/flats/{f['id']}/pricing", headers=h, timeout=60,
                               json={"saleable_sqft": 1000, "pricing_mode": "rate", "rate_per_sqft": 5000, "version": f["version"]})  # fmt: skip
            cur = requests.get(f"{base}/api/flat-cost/{f['id']}", headers=h, timeout=60).json() or {}
            r = requests.put(f"{base}/api/flat-cost/{f['id']}", headers=h, timeout=60,
                             json={"flat": {"mode": "per_sqft", "rate": 5000}, "version": cur.get("version")})  # fmt: skip
            if r.status_code >= 400:
                continue
        done += 1
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--r6", required=True)
    ap.add_argument("--bk", required=True)
    ap.add_argument("--rounds", type=int, default=24)
    ap.add_argument("--per", type=int, default=10)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for d in (PREP, *(x for x, _ in ARMS.values())):
        assert d != os.environ.get("DB_NAME") and d.startswith("kkt_bk_"), "lab copies only"
    from pymongo import MongoClient

    copy(a.src, PREP)
    serve(a.r6, PREP, 8060)
    ready = prepare("http://127.0.0.1:8060", a.rounds * a.per * 1 + 5)
    subprocess.run(["pkill", "-f", "port 8060"])
    for arm, (db, port) in ARMS.items():
        copy(PREP, db)
        serve(a.r6 if arm == "r6" else a.bk, db, port)
    ro = MongoClient(os.environ["MONGO_URL"])[PREP]
    flats = [f for f in ro.flats.find({"status": "Available", "cost_ready": True}, {"_id": 0, "id": 1})][
        : a.rounds * a.per
    ]
    custs = [c["id"] for c in ro.customers.find({}, {"_id": 0, "id": 1}).limit(200)]
    hs = {arm: login(f"http://127.0.0.1:{port}") for arm, (_, port) in ARMS.items()}
    ms = {arm: [] for arm in ARMS}
    errs = {arm: {} for arm in ARMS}
    for k in range(a.rounds):
        order = list(ARMS) if k % 2 == 0 else list(ARMS)[::-1]
        batch = flats[k * a.per : (k + 1) * a.per]
        for i, f in enumerate(batch):  # interleaved save by save, so both builds see the same machine noise
            for arm in order:
                port = ARMS[arm][1]
                body = {"flat_id": f["id"], "customer_id": custs[(k * a.per + i) % len(custs)], "booking_date": date.today().isoformat(),
                        "price": {"discount_mode": "total", "discount_total": 0, "p5": 0}}  # fmt: skip
                t0 = time.perf_counter()
                r = requests.post(f"http://127.0.0.1:{port}/api/bookings", json=body, timeout=120,
                                  headers={**hs[arm], "Idempotency-Key": str(uuid.uuid4())})  # fmt: skip
                if r.status_code == 201:
                    ms[arm].append((time.perf_counter() - t0) * 1000)
                else:
                    errs[arm][str(r.status_code)] = errs[arm].get(str(r.status_code), 0) + 1
        print("round", k + 1, {x: len(v) for x, v in ms.items()}, flush=True)
    pct = lambda v, p: sorted(v)[int(p * (len(v) - 1))] if v else None  # noqa: E731
    rep = {"flats_priced": ready, "rounds": a.rounds, "per_round": a.per,
           "arms": {x: {"n": len(v), "p50_ms": round(pct(v, 0.5), 1), "p95_ms": round(pct(v, 0.95), 1), "errors": errs[x]} for x, v in ms.items()}}  # fmt: skip
    rep["raw_ms"] = {x: [round(t) for t in v] for x, v in ms.items()}
    rep["p95_change_pct"] = round((rep["arms"]["bk"]["p95_ms"] / rep["arms"]["r6"]["p95_ms"] - 1) * 100, 1)
    rep["p50_change_pct"] = round((rep["arms"]["bk"]["p50_ms"] / rep["arms"]["r6"]["p50_ms"] - 1) * 100, 1)
    rep["PASS"] = rep["p95_change_pct"] <= 10 and not errs["bk"] and rep["arms"]["bk"]["n"] == rep["arms"]["r6"]["n"]
    for arm, (db, port) in ARMS.items():  # the server's own duration for each save (no client / network noise)
        v = sorted(json.loads(x)["duration_ms"] for x in open(f"/root/bk_srv_{port}.log", errors="replace")
                   if x.startswith("{") and '"path": "/api/bookings", "status": 201' in x)  # fmt: skip
        rep["arms"][arm] |= {"server_p50_ms": pct(v, 0.5), "server_p95_ms": pct(v, 0.95)}
    rep["server_p95_change_pct"] = round(
        (rep["arms"]["bk"]["server_p95_ms"] / rep["arms"]["r6"]["server_p95_ms"] - 1) * 100, 1
    )
    for arm, (db, port) in ARMS.items():
        subprocess.run(["pkill", "-f", f"port {port}"])
    for d in (PREP, *(x for x, _ in ARMS.values())):
        MongoClient(os.environ["MONGO_URL"]).drop_database(d)
    Path(a.out).write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))
    return 0 if rep["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
