"""F2M lab: FIN-2 build time, R8 vs f2m, interleaved, on twin live-like copies. Each call uses a new window (no cache hit).
python fin2_ab.py R8_PORT F2M_PORT N → p50/p95 ms per side"""

import json
import os
import statistics
import sys
import time
from datetime import date, timedelta

import requests


def login(port):
    h = {"x-rate-limit-bypass": "kkt-test-bypass-local"}
    t = requests.post(f"http://127.0.0.1:{port}/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}, headers=h).json()
    return {**h, "Authorization": "Bearer " + t["access_token"]}


ports, n = sys.argv[1:3], int(sys.argv[3])
hs = {p: login(p) for p in ports}
ms = {p: [] for p in ports}
for i in range(n):
    to = (date(2026, 12, 9) - timedelta(days=i)).isoformat()
    for p in ports if i % 2 else ports[::-1]:
        t0 = time.perf_counter()
        r = requests.post(f"http://127.0.0.1:{p}/api/powerful/fin/FIN-2", json={"filters": {"from_date": to[:8] + "01", "to_date": to}}, headers=hs[p], timeout=300)
        ms[p].append((time.perf_counter() - t0) * 1000)
        assert r.status_code == 200, r.text[:200]
out = {p: {"n": len(v), "p50": round(statistics.median(v), 1), "p95": round(sorted(v)[int(len(v) * 0.95) - 1], 1)} for p, v in ms.items()}
print(json.dumps({"r8": out[ports[0]], "f2m": out[ports[1]]}))
