"""A4 Q-155 (lab): PRJ-1…5 API timings, 30 trials each, cold (every cache stale: the data stamps are bumped on the
scratch copy before each call) and warm. Server time from the Server-Timing header. Usage: DB_NAME=<copy> a4_timing.py BASE"""

import os
import statistics
import sys
import time

import requests
from pymongo import MongoClient

API = sys.argv[1].rstrip("/") + "/api"
assert os.environ["DB_NAME"] != "test_database", "scratch copies only"
db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
tok = requests.post(f"{API}/auth/login", json={"email": "admin@kkt.in", "password": os.environ["DEMO_PASSWORD"]})
H = {"Authorization": f"Bearer {tok.json()['access_token']}"}


def ms(r):
    for part in r.headers.get("Server-Timing", "").split(","):
        if "dur=" in part:
            return float(part.split("dur=")[1])
    return r.elapsed.total_seconds() * 1000


def p95(xs):
    xs = sorted(xs)
    return round(xs[max(0, int(0.95 * len(xs)) - 1)], 1)


# A4-r1: DOMAINS=money times "cold after a receipt" (only the money stamp moves); default = every stamp moves
SECTION = os.environ.get("SECTION", "prj")
DOMAINS = os.environ.get("DOMAINS", "money,bookings,leads,inventory,service,other,bills").split(",")
for code in os.environ.get("CODES", "PRJ-1,PRJ-2,PRJ-3,PRJ-4,PRJ-5").split(","):
    cold, warm = [], []
    for _ in range(30):
        db.cache_stamps.update_many({}, {"$inc": dict.fromkeys(DOMAINS, 1)})
        time.sleep(1.1)  # past the 1 s stamp memo
        if os.environ.get("AFTER_FIN1"):  # Q-155 hub flow: FIN-1 already built on this stamp, PRJ-1 must reuse it
            requests.post(f"{API}/powerful/fin/FIN-1", json={"filters": {}}, headers=H, timeout=120)
        if os.environ.get("AFTER_INV1"):  # ... and the INV-1 flat list of the same stamp
            requests.post(f"{API}/powerful/inv/INV-1", json={"filters": {}}, headers=H, timeout=120)
        r = requests.post(f"{API}/powerful/{SECTION}/{code}", json={"filters": {}}, headers=H, timeout=120)
        assert r.status_code == 200, r.text[:200]
        cold.append(ms(r))
        warm.append(ms(requests.post(f"{API}/powerful/{SECTION}/{code}", json={"filters": {}}, headers=H, timeout=120)))
    print(f"{code} cold p50 {statistics.median(cold):.1f} p95 {p95(cold)} max {max(cold):.1f} · "
          f"warm p50 {statistics.median(warm):.1f} p95 {p95(warm)} ms (n=30)")  # fmt: skip
