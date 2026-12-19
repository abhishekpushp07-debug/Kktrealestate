"""SPD1 corrected speed meter (REQ-1780/1781): 2 arms, each its own backend on its own private mongod (0.5 GB) with its own
copy of the volume archive; the SAME booking / project / tower / flats ids in both arms (picked once from arm A); 10 users,
interleaved alternating rounds, warm-up dropped, T trials (blocks of R rounds). Client time + the server's own duration_ms
(from its request log) per request, so queueing / event-loop lag shows as client minus server.
Optional: --pyspy (each backend runs under py-spy record, raw, --idle), --mprof MS (Mongo profiler slowms on both DBs).
usage: spd1_meter.py --a LABEL=TREE --b LABEL=TREE --trials 5 --rounds 24 --out DIR [--pyspy] [--mprof 20] [--only S1,S2]"""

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

ARCH = os.environ.get("SPD1_ARCH", "/root/kkt_db_backups/kkt_volume.archive.gz")
NS = os.environ.get("SPD1_NS", "kkt_volume")
BYPASS = "kkt-spd1-bypass"
LAB = os.environ.get("KKT_LAB_TMP", "/var/lib/kkt_lab")
PYSPY = "/var/lib/kkt_lab/pa/bin/py-spy"
PORTS = {"a": (8041, 27141), "b": (8042, 27142)}


def mongod(mport, tag):
    d = f"{LAB}/spd1_mongo_{tag}"
    subprocess.run(f"mongosh --port {mport} --quiet --eval 'db.adminCommand({{shutdown:1}})' >/dev/null 2>&1; rm -rf {d}; mkdir -p {d}",
                   shell=True)  # fmt: skip
    subprocess.run(f"prlimit --nofile=1048576:1048576 mongod --port {mport} --dbpath {d} --bind_ip 127.0.0.1 "
                   f"--wiredTigerCacheSizeGB 0.5 --fork --logpath {d}/mongod.log >/dev/null", shell=True, check=True)  # fmt: skip
    url = f"mongodb://127.0.0.1:{mport}"
    arch = os.environ.get(f"SPD1_ARCH_{tag.upper()}") or ARCH  # a per-arm archive already started by that code (spd1_prep.sh)
    ns = "spd1" if os.environ.get(f"SPD1_ARCH_{tag.upper()}") else NS
    subprocess.run(f'mongorestore --uri "{url}" --gzip --archive={arch} --quiet --nsFrom="{ns}.*" --nsTo="spd1.*" --drop',
                   shell=True, check=True)  # fmt: skip
    return url


def start(tree, tag, o):
    port, mport = PORTS[tag]
    url = mongod(mport, tag)
    env = {**os.environ, "MONGO_URL": url, "DB_NAME": "spd1", "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS, "KKT_ROLE": "test",
           "BACKUP_ENABLED": "0", "DEMO_AUTO_REFRESH": "false", "SEEDER_AS_OF_ENABLED": "false", "KKT_JOB_SETTLE_S": "86400",
           "PYTHONUNBUFFERED": "1"}  # fmt: skip
    cmd = [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)]
    if o.pyspy:
        cmd = [PYSPY, "record", "--idle", "-r", "200", "-f", "raw", "-o", f"{o.out}/pyspy_{tag}.txt", "--"] + cmd
    log = open(f"{o.out}/server_{tag}.log", "w")
    p = subprocess.Popen(cmd, cwd=tree, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    return p, port, url


def wait(port):
    for _ in range(2400):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit(f"backend :{port} did not start")


def login(base):
    r = httpx.post(f"{base}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                   headers={"X-Rate-Limit-Bypass": BYPASS}, timeout=30)  # fmt: skip
    return {"Authorization": f"Bearer {r.json()['access_token']}", "X-Rate-Limit-Bypass": BYPASS}


def ids(base, h):
    """Picked once, from arm A, in an order every code gives the same answer for (oldest id first, not the list default)."""
    c = httpx.Client(base_url=base, headers=h, timeout=60)
    pid = sorted(x["id"] for x in c.get("/api/projects", params={"page_size": 50}).json()["items"])[0]
    bid = sorted(x["id"] for x in c.get("/api/blocks", params={"project_id": pid, "page_size": 50}).json()["items"])[0]
    bk = os.environ.get("SPD1_BK") or sorted(x["id"] for x in c.get("/api/bookings", params={"page_size": 50}).json()["items"])[0]
    return {"pid": pid, "bid": bid, "bk": bk}


def screens(i):
    return {"bookings list": ("/api/bookings", {"page_size": 50, "sort": "booking_number"}),
            "booking detail": (f"/api/bookings/{i['bk']}", {}), "project page": (f"/api/projects/{i['pid']}", {}),
            "inventory grid": (f"/api/blocks/{i['bid']}/grid", {}), "Home": ("/api/home/bundle", {}),
            "reports hub": ("/api/reports/v3", {}),
            "booking wizard grid": ("/api/flats", {"block_id": i["bid"], "status": "Available", "page_size": 200}),
            "sign-in": ("POST /api/auth/login", {})}  # fmt: skip


def timing(r):
    d = {}
    for part in r.headers.get("server-timing", "").split(","):
        bits = part.strip().split(";")
        for b in bits[1:]:
            if b.startswith("dur="):
                d[bits[0]] = float(b[4:])
    return d.get("total"), d.get("db"), d.get("dbq")


SIGNER = False


async def burst(base, h, sc, out, users):
    async with httpx.AsyncClient(base_url=base, headers=h, timeout=60) as c:
        done = asyncio.Event()

        async def signer():  # a staff member signing in while the others work (12.0.2: bcrypt on the loop)
            while not done.is_set():
                await c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})

        async def user():
            for name, (path, q) in sc.items():
                t = time.perf_counter()
                if path.startswith("POST "):
                    r = await c.post(path[5:], json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
                else:
                    r = await c.get(path, params=q)
                ms = (time.perf_counter() - t) * 1000
                out.append((name, ms if r.status_code == 200 else None, *timing(r)))

        sg = asyncio.create_task(signer()) if SIGNER else None
        await asyncio.gather(*(user() for _ in range(users)))
        done.set()
        if sg:
            await sg


def pct(v, q):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(q * len(v)))], 1) if v else None


def lag_poller(ctx, out, stop):
    """Event-loop lag as the server's own probe sees it (loadshed, 0.5 s), sampled every 2 s from each arm."""
    cl = {t: httpx.Client(base_url=b, headers=h, timeout=10) for t, (b, h) in ctx.items()}
    while not stop.is_set():
        for t, c in cl.items():
            try:
                out[t].append(c.get("/api/admin/ops").json()["load_shed"]["loop_lag_ms"])
            except Exception:
                pass
        stop.wait(2)


def mprof(url, ms):
    subprocess.run(f'mongosh "{url}/spd1" --quiet --eval "db.setProfilingLevel(1, {{slowms: {ms}}})"', shell=True)


def mprof_dump(url, out):
    js = ('const r=db.system.profile.aggregate([{$group:{_id:{op:"$op",ns:"$ns"},n:{$sum:1},ms:{$sum:"$millis"},'
          'max:{$max:"$millis"}}},{$sort:{ms:-1}},{$limit:25}]).toArray();print(JSON.stringify(r))')
    r = subprocess.run(["mongosh", f"{url}/spd1", "--quiet", "--eval", js], capture_output=True, text=True)
    open(out, "w").write(r.stdout)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--a", required=True)
    a.add_argument("--b", required=True)
    a.add_argument("--trials", type=int, default=5)
    a.add_argument("--rounds", type=int, default=24)
    a.add_argument("--users", type=int, default=10)
    a.add_argument("--out", required=True)
    a.add_argument("--pyspy", action="store_true")
    a.add_argument("--mprof", type=int, default=0)
    a.add_argument("--signer", action="store_true", help="one extra user signs in back-to-back during each burst (untimed)")
    a.add_argument("--skip", default="", help="comma list of screens left out of the timed mix, e.g. sign-in")
    o = a.parse_args()
    global SIGNER
    SIGNER = o.signer
    os.makedirs(o.out, exist_ok=True)
    arms = {"a": o.a.split("=", 1), "b": o.b.split("=", 1)}
    procs, ctx = {}, {}
    try:
        for t, (_, tree) in arms.items():
            procs[t] = start(tree, t, o)
        for t in arms:
            wait(procs[t][1])
        for t in arms:
            base = f"http://127.0.0.1:{procs[t][1]}"
            ctx[t] = [base, login(base)]
        i = ids(*ctx["a"])
        sc = {k: v for k, v in screens(i).items() if k not in o.skip.split(",")}
        for t in arms:
            asyncio.run(burst(*ctx[t], sc, [], o.users))  # warm-up, dropped
            asyncio.run(burst(*ctx[t], sc, [], o.users))
            if o.mprof:
                mprof(procs[t][2], o.mprof)
        res = {t: [[] for _ in range(o.trials)] for t in arms}
        lag, stop = {t: [] for t in arms}, threading.Event()
        threading.Thread(target=lag_poller, args=(ctx, lag, stop), daemon=True).start()
        t0 = time.time()
        for k in range(o.trials):
            for r in range(o.rounds):
                for t in (["a", "b"] if (k * o.rounds + r) % 2 == 0 else ["b", "a"]):
                    asyncio.run(burst(*ctx[t], sc, res[t][k], o.users))
        rep = {"arms": {t: arms[t][0] for t in arms}, "ids": i, "trials": o.trials, "rounds": o.rounds, "users": o.users,
               "seconds": round(time.time() - t0), "screens": {},
               "loop_lag_ms": {t: {"n": len(v), "p50": pct(v, 0.5), "p95": pct(v, 0.95), "max": max(v) if v else None}
                               for t, v in lag.items()}}  # fmt: skip
        stop.set()
        for name in sc:
            row = {"per_trial": []}
            for k in range(o.trials):
                tr = {}
                for t in arms:
                    v = [x[1] for x in res[t][k] if x[0] == name and x[1] is not None]
                    tr[t] = {"n": len(v), "p50": pct(v, 0.5), "p95": pct(v, 0.95)}
                tr["d95_pct"] = round(100 * (tr["b"]["p95"] / tr["a"]["p95"] - 1), 1)
                row["per_trial"].append(tr)
            for t in arms:
                allv = [x for k in range(o.trials) for x in res[t][k] if x[0] == name]
                v = [x[1] for x in allv if x[1] is not None]
                ok = [x for x in allv if x[1] is not None and x[2] is not None]
                tot = [x[2] for x in ok]
                dbm = [x[3] for x in ok]
                que = [x[1] - x[2] for x in ok]
                slow = sorted(ok, key=lambda x: -x[1])[: max(1, len(ok) // 20)]
                m = lambda xs: round(statistics.mean(xs), 1) if xs else None  # noqa: E731
                row[t] = {"n": len(v), "errors": len(allv) - len(v), "p50": pct(v, 0.5), "p95": pct(v, 0.95), "p99": pct(v, 0.99),
                          "mean": round(statistics.mean(v), 1), "server_p50": pct(tot, 0.5), "server_p95": pct(tot, 0.95),
                          "db_p50": pct(dbm, 0.5), "db_p95": pct(dbm, 0.95), "queue_p50": pct(que, 0.5), "queue_p95": pct(que, 0.95),
                          "queries_mean": m([x[4] for x in ok]),
                          "slow5": {"client": m([x[1] for x in slow]), "server": m([x[2] for x in slow]),
                                    "db": m([x[3] for x in slow]), "app": m([x[2] - x[3] for x in slow]),
                                    "queue": m([x[1] - x[2] for x in slow])}}  # fmt: skip
            row["pooled_d95_pct"] = round(100 * (row["b"]["p95"] / row["a"]["p95"] - 1), 1)
            row["pooled_d50_pct"] = round(100 * (row["b"]["p50"] / row["a"]["p50"] - 1), 1)
            row["trial_d95_median"] = statistics.median(x["d95_pct"] for x in row["per_trial"])
            rep["screens"][name] = row
        if o.mprof:
            for t in arms:
                mprof_dump(procs[t][2], f"{o.out}/mprof_{t}.json")
        json.dump(rep, open(f"{o.out}/meter.json", "w"), indent=1)
        print("loop lag ms", rep["loop_lag_ms"])
        for name, row in rep["screens"].items():
            print(f"{name:20s} p50 {row['a']['p50']}→{row['b']['p50']} ({row['pooled_d50_pct']:+}%)  p95 {row['a']['p95']}→"
                  f"{row['b']['p95']} ({row['pooled_d95_pct']:+}%)  trials {[x['d95_pct'] for x in row['per_trial']]}  "
                  f"srv p95 {row['a']['server_p95']}→{row['b']['server_p95']}  queue p95 {row['a']['queue_p95']}→{row['b']['queue_p95']}"
                  f"  err {row['a']['errors']}/{row['b']['errors']}")  # fmt: skip
    finally:
        for t, (p, _, url) in procs.items():
            try:
                os.killpg(p.pid, 2 if o.pyspy else 15)  # SIGINT lets py-spy write its file
                p.wait(120)
            except Exception:
                os.killpg(p.pid, 9)
        for _, mport in PORTS.values():
            subprocess.run(f"mongosh --port {mport} --quiet --eval 'db.adminCommand({{shutdown:1}})' >/dev/null 2>&1", shell=True)
        subprocess.run(f"rm -rf {LAB}/spd1_mongo_a {LAB}/spd1_mongo_b", shell=True)


if __name__ == "__main__":
    main()
