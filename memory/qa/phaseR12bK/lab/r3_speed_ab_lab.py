"""Release-3 mixed-load speed check (sign-in included): phase-release-2 vs the current tag, alternating pairs, 10 concurrent users, volume data.
Each arm: its own backend (own tree) on its own copy of the canonical volume archive. Read-only screens.
Usage: python tools/lab/r3_speed_ab.py --r1 /tmp/wt_r2/backend --cur /app/backend --rounds 16 --out FILE"""

import argparse
import asyncio
import json
import os
import statistics
import subprocess
import sys
import time

import httpx

ARCH = "/root/kkt_db_backups/kkt_volume.archive.gz"
BYPASS = "kkt-r2-speed-bypass"
USERS = 10


def start(tree, db, port):
    url = os.environ["MONGO_URL"]
    subprocess.run(f'mongorestore --uri "{url}" --gzip --archive={ARCH} --quiet --nsFrom="kkt_volume.*" --nsTo="{db}.*" --drop',
                   shell=True, check=True)  # fmt: skip
    env = {**os.environ, "DB_NAME": db, "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS, "KKT_ROLE": "test", "BACKUP_ENABLED": "0",
           "DEMO_AUTO_REFRESH": "false", "SEEDER_AS_OF_ENABLED": "false", "KKT_JOB_SETTLE_S": "86400"}  # fmt: skip
    log = open(os.path.join(os.environ.get("KKT_LAB_TMP", "/root/kkt_lab_tmp"), f"r2ab_{port}.log"), "w")  # never /tmp
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port)], cwd=tree,
                         env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)  # fmt: skip
    for _ in range(1800):  # R12b-K lab copy: volume start-up at a version bump can pass 300 s
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return p
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit(f"backend {tree} did not start")


def screens(base, h):
    c = httpx.Client(base_url=base, headers=h, timeout=60)
    pid = c.get("/api/projects", params={"page_size": 5}).json()["items"][0]["id"]
    bid = c.get("/api/blocks", params={"project_id": pid, "page_size": 5}).json()["items"][0]["id"]
    bk = c.get("/api/bookings", params={"page_size": 5}).json()["items"][0]["id"]
    bk = os.environ.get("R12BK_BK") or bk  # R12b-K: the same booking in every arm (12.2.x lists newest first)
    return {"bookings list": ("/api/bookings", {"page_size": 50}), "booking detail": (f"/api/bookings/{bk}", {}),
            "project page": (f"/api/projects/{pid}", {}), "inventory grid": (f"/api/blocks/{bid}/grid", {}),
            "Home": ("/api/home/bundle", {}), "reports hub": ("/api/reports/v3", {}),
            "booking wizard grid": ("/api/flats", {"block_id": bid, "status": "Available", "page_size": 200}),
            "sign-in": ("POST /api/auth/login", {})}  # fmt: skip


async def burst(base, h, sc, out):
    async with httpx.AsyncClient(base_url=base, headers=h, timeout=60) as c:

        async def user():
            for name, (path, q) in sc.items():
                t = time.perf_counter()
                if path.startswith("POST "):  # sign-in: the real bcrypt + session issue path
                    r = await c.post(path[5:], json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
                else:
                    r = await c.get(path, params=q)
                out.setdefault(name, []).append((time.perf_counter() - t) * 1000 if r.status_code == 200 else None)

        await asyncio.gather(*(user() for _ in range(USERS)))


def login(base):
    r = httpx.post(f"{base}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                   headers={"X-Rate-Limit-Bypass": BYPASS}, timeout=30)  # fmt: skip
    return {"Authorization": f"Bearer {r.json()['access_token']}", "X-Rate-Limit-Bypass": BYPASS}


def pct(v, q):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(q * len(v)))], 1)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--r1", required=True)
    a.add_argument("--cur", required=True)
    a.add_argument("--rounds", type=int, default=16)
    a.add_argument("--out", required=True)
    o = a.parse_args()
    arms = {"release-2": (o.r1, "kkt_r3ab_r2", 8041), "current": (o.cur, "kkt_r3ab_cur", 8042)}
    procs, ctx = [], {}
    try:
        for k, (tree, db, port) in arms.items():
            procs.append(start(tree, db, port))
            base = f"http://127.0.0.1:{port}"
            h = login(base)
            ctx[k] = (base, h, screens(base, h))
            asyncio.run(burst(base, h, ctx[k][2], {}))  # warm-up, not counted
        res = {k: {} for k in arms}
        t0 = time.time()
        for i in range(o.rounds):
            order = list(arms) if i % 2 == 0 else list(arms)[::-1]  # alternating pairs
            for k in order:
                asyncio.run(burst(*ctx[k], res[k]))
        lines = [f"rounds {o.rounds} · users {USERS} · {round(time.time() - t0)} s"]
        summary = {}
        for name in ctx["current"][2]:
            row = {}
            for k in arms:
                v = [x for x in res[k].get(name, []) if x is not None]
                row[k] = {"n": len(v), "errors": len(res[k].get(name, [])) - len(v), "p50": pct(v, 0.5), "p95": pct(v, 0.95),
                          "mean": round(statistics.mean(v), 1)}  # fmt: skip
            d50 = round(100 * (row["current"]["p50"] - row["release-2"]["p50"]) / row["release-2"]["p50"], 1)
            d95 = round(100 * (row["current"]["p95"] - row["release-2"]["p95"]) / row["release-2"]["p95"], 1)
            summary[name] = row | {"delta_p50_pct": d50, "delta_p95_pct": d95}
            r1, cu = row["release-2"], row["current"]
            lines.append(f"{name:20s} n {r1['n']}/{cu['n']}  p50 {r1['p50']} → {cu['p50']} ({d50:+}%)  "
                         f"p95 {r1['p95']} → {cu['p95']} ({d95:+}%)  errors {r1['errors']}/{cu['errors']}")  # fmt: skip
        open(o.out, "w").write("\n".join(lines) + "\n" + json.dumps(summary, indent=1) + "\n")
        print("\n".join(lines))
    finally:
        for p in procs:
            os.killpg(p.pid, 15)
        for _, db, _ in arms.values():
            subprocess.run(f'mongosh -quiet "{os.environ["MONGO_URL"]}/{db}" --eval "db.dropDatabase()"', shell=True)


if __name__ == "__main__":
    main()
