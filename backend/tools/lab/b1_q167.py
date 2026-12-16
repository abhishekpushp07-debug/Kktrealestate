"""B1 Q-167: p95 ms to open a role's Section access (GET /access/sections + GET /roles/{id}) and to save it (PUT), 30 trials.
Run against a scratch copy (it saves): python tools/lab/b1_q167.py --base http://127.0.0.1:8078"""

import argparse
import os
import statistics
import time

import requests

ap = argparse.ArgumentParser()
ap.add_argument("--base", required=True)
B = ap.parse_args().base + "/api"
s = requests.Session()
s.headers["Authorization"] = (
    "Bearer "
    + s.post(f"{B}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]}).json()[
        "access_token"
    ]
)
role = next(r for r in s.get(f"{B}/roles?page_size=200").json()["items"] if r["name"] == "tscheck-b1 Collections")
opn, sav = [], []
for i in range(30):
    t = time.perf_counter()
    assert s.get(f"{B}/access/sections").status_code == 200
    cur = s.get(f"{B}/roles/{role['id']}").json()
    opn.append((time.perf_counter() - t) * 1000)
    p = set(cur["permissions"]) ^ {"masters.project.view"}
    t = time.perf_counter()
    r = s.put(f"{B}/roles/{role['id']}/sections", json={"permissions": sorted(p), "version": cur["version"]})
    sav.append((time.perf_counter() - t) * 1000)
    assert r.status_code == 200 and r.json()["changed"], r.text


def p95(v):
    return sorted(v)[int(0.95 * len(v)) - 1]


print(f"Q-167 open p50 {statistics.median(opn):.1f} p95 {p95(opn):.1f} · save p50 {statistics.median(sav):.1f} "
      f"p95 {p95(sav):.1f} ms (n=30)")  # fmt: skip
