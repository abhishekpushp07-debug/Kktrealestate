"""B2b Q-174: sign-in / sign-out timing on this build vs phase-b1b-r1 (a worktree backend on the same DB), interleaved.
Usage: python tools/lab/b2_q174.py NEW_BASE OLD_BASE"""

import os
import statistics
import sys
import time

import requests

PW = os.environ["DEMO_PASSWORD"]


def one(base, i):
    h = {"X-Forwarded-For": f"10.174.{i // 250}.{i % 250 + 1}"}
    t = time.perf_counter()
    r = requests.post(f"{base}/api/auth/login", json={"email": "tscheck.b2view2@kkt.in", "password": PW}, headers=h)
    a = (time.perf_counter() - t) * 1000
    tok = r.json()["access_token"]
    t = time.perf_counter()
    requests.post(f"{base}/api/auth/logout", headers={**h, "Authorization": f"Bearer {tok}"})
    return a, (time.perf_counter() - t) * 1000


def p(xs):
    xs = sorted(xs)
    return round(statistics.median(xs), 1), round(xs[int(0.95 * (len(xs) - 1))], 1)


new, old = sys.argv[1], sys.argv[2]
res = {"new": ([], []), "old": ([], [])}
for i in range(40):
    for k, b in (("new", new), ("old", old)) if i % 2 else (("old", old), ("new", new)):
        a, o = one(b, i * 2 + (k == "new"))
        if i >= 5:  # warm-up
            res[k][0].append(a)
            res[k][1].append(o)
for k in ("old", "new"):
    print(f"Q-174 {k}: sign-in p50/p95 {p(res[k][0])} ms · sign-out p50/p95 {p(res[k][1])} ms (n={len(res[k][0])})")
print(f"Q-174 sign-in p95 added: {round(p(res['new'][0])[1] - p(res['old'][0])[1], 1)} ms (limit 20)")
