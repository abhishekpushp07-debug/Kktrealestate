"""R12b-K Q-1685 root-cause A/B: 12.0.2 vs 12.2.2, twin volume copies, unloaded, interleaved, 400 per screen per arm."""

import json
import os
import statistics
import sys
import time

import httpx

sys.path.insert(0, "/root/r12bk")
from r3_speed_ab_lab import login, start  # noqa: E402

BASE, CUR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
arms = {"12.0.2": (BASE, "kkt_r3ab_r2", 8041), "12.2.2": (CUR, "kkt_r3ab_cur", 8042)}
procs, cli = [], {}
try:
    for k, (tree, db, port) in arms.items():
        procs.append(start(tree, db, port))
        base = f"http://127.0.0.1:{port}"
        cli[k] = httpx.Client(base_url=base, headers=login(base), timeout=60)
    c = cli["12.0.2"]
    pid = c.get("/api/projects", params={"page_size": 5}).json()["items"][0]["id"]
    bk = c.get("/api/bookings", params={"page_size": 5}).json()["items"][0]["id"]
    paths = {"booking detail": f"/api/bookings/{bk}", "project page": f"/api/projects/{pid}", "reports hub": "/api/reports/v3"}
    ms = {s: {k: [] for k in arms} for s in paths}
    for i in range(400):
        for k in ("12.0.2", "12.2.2") if i % 2 == 0 else ("12.2.2", "12.0.2"):
            for s, p in paths.items():
                t0 = time.perf_counter()
                r = cli[k].get(p)
                ms[s][k].append((time.perf_counter() - t0) * 1000)
                assert r.status_code == 200, (k, p, r.status_code, r.text[:200])
    out = {"n": 400, "warmup_dropped": 20, "booking": bk, "project": pid}
    for s, d in ms.items():
        o = {}
        for k, v in d.items():
            v = sorted(v[20:])
            o[k] = {q: round(v[int(len(v) * f)], 1) for q, f in (("p95", 0.95), ("p99", 0.99))} | {"p50": round(statistics.median(v), 1)}
        for q in ("p50", "p95", "p99"):
            o[f"{q}_gap_pct"] = round(100 * (o["12.2.2"][q] / o["12.0.2"][q] - 1), 1)
        out[s] = o
    print(json.dumps(out))
    json.dump(out, open(OUT, "w"), indent=1)
finally:
    for p in procs:
        os.killpg(p.pid, 15)
