"""R8 lab: the booking-wizard-grid request alone (no mixed load), R7 vs main on ONE scratch DB, interleaved. Scratch copies only."""

import json
import os
import statistics
import sys
import time

import requests
from pymongo import MongoClient

db = sys.argv[1]
raw = MongoClient(os.environ["MONGO_URL"])[db]
assert db.startswith("kkt_r8_"), db
tok = requests.post("http://127.0.0.1:8062/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]},
                    headers={"X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"]}, timeout=30).json()["access_token"]  # fmt: skip
h = {"Authorization": f"Bearer {tok}"}
blk = max(raw.flats.aggregate([{"$match": {"status": "Available"}}, {"$group": {"_id": "$block_id", "n": {"$sum": 1}}}]),
          key=lambda g: g["n"])  # fmt: skip
q = {"block_id": blk["_id"], "status": "Available", "page_size": 200}
ms = {"r7": [], "main": []}
for k in range(400):
    for name, port in (("r7", 8061), ("main", 8062)) if k % 2 == 0 else (("main", 8062), ("r7", 8061)):
        t0 = time.perf_counter()
        r = requests.get(f"http://127.0.0.1:{port}/api/flats", params=q, headers=h, timeout=60)
        ms[name].append((time.perf_counter() - t0) * 1000)
        assert r.status_code == 200, r.text
out = {"block_rows": blk["n"], "n": 400}
for name, v in ms.items():
    v = sorted(v[20:])
    out[name] = {"p50": round(statistics.median(v), 2), "p95": round(v[int(len(v) * 0.95)], 2)}
out["p50_change_pct"] = round(100 * (out["main"]["p50"] / out["r7"]["p50"] - 1), 1)
print(json.dumps(out))
