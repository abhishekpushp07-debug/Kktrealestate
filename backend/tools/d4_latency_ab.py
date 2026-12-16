"""D4 timing gate: client wall-clock p50/p95 of hot reads on a private backend at two trees (before / after note_host).
Run: python tools/d4_latency_ab.py --tree pre=/tmp/wt_pre/backend --tree head=/app/backend [--n 300 --rounds 2]"""

import argparse
import json
import os
import subprocess
import sys
import time
from urllib.parse import urlparse

import httpx

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perf_budget as pb  # noqa: E402
from _env import DEMO_PASSWORD  # noqa: E402

PATHS = ["/api/auth/me", "/api/dashboard", "/api/projects", "/api/health"]
HOST = (urlparse(os.environ.get("ERP_PUBLIC_URL", "")).hostname or "").lower()


def start(tree):
    env = {**os.environ, "DB_NAME": pb.SCRATCH_DB, "LOGIN_RATE_LIMIT_BYPASS_TOKEN": pb.BYPASS, "KKT_ROLE": "test"}
    env.update(BACKUP_ENABLED="0", DEMO_AUTO_REFRESH="false")
    cmd = [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(pb.PORT)]
    log = open(f"/tmp/d4ab_{os.path.basename(os.path.dirname(tree))}.log", "w")
    p = subprocess.Popen(cmd, cwd=tree, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(240):
        try:
            if httpx.get(f"http://127.0.0.1:{pb.PORT}/api/health", timeout=2).json().get("startup", {}).get("done"):
                return p
        except (httpx.HTTPError, ValueError):
            pass
        time.sleep(0.5)
    pb._killpg(p)
    raise RuntimeError(f"backend {tree} did not start")


def measure(n):
    hdr = {"X-Rate-Limit-Bypass": pb.BYPASS, "X-Forwarded-Host": HOST}
    c = httpx.Client(base_url=f"http://127.0.0.1:{pb.PORT}", timeout=60, headers=hdr)
    tok = c.post("/api/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}).json()["access_token"]
    c.headers["Authorization"] = f"Bearer {tok}"
    out = {}
    for path in PATHS:
        for _ in range(20):
            c.get(path)
        xs = []
        for _ in range(n):
            t = time.perf_counter()
            r = c.get(path)
            xs.append((time.perf_counter() - t) * 1000)
            assert r.status_code == 200, (path, r.status_code)
        out[path] = (round(pb.pct(xs, 50), 2), round(pb.pct(xs, 95), 2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", action="append", required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    trees = [t.split("=", 1) for t in a.tree]
    pb.snapshot(os.environ["DB_NAME"])
    res = []
    try:
        for rnd in range(a.rounds):
            for name, tree in trees:
                p = start(tree)
                try:
                    res.append({"round": rnd + 1, "tree": name, "p50_p95_ms": measure(a.n)})
                finally:
                    pb._killpg(p)
                print(json.dumps(res[-1]), flush=True)
    finally:
        from pymongo import MongoClient

        MongoClient(os.environ["MONGO_URL"]).drop_database(pb.SCRATCH_DB)


if __name__ == "__main__":
    main()
