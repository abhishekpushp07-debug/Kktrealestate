"""CNT1 probe (copy only): the a3 race in a loop — a fresh 30-flat tower, 20 concurrent status batches + 10 concurrent
bookings on its flats, then the tower's unit_counts are compared with a recount of its flats (up to 10 s to settle).
(the five counted statuses, as services.counters.recompute_block_counts). A loop that never matches = drift; any negative count is recorded. Counts only.
python tools/lab/cnt1_probe.py --base URL --db DB --out F [--loops 200]"""

import argparse
import concurrent.futures as cf
import json
import sys
import time
import uuid
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bka3c_lab import cost_on_website
from bka5a_lab import setup

from tests.flat_claims import own_flats

STATUSES = ("Available", "Hold", "Booked", "Sold", "Blocked")  # = services.counters.STATUSES (the counted ones)
TARGETS = ["Hold", "Blocked", "Not for sale", "Available"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--loops", type=int, default=200)
    ap.add_argument("--focused", action="store_true")  # the status writers flip Hold <-> Available only (both bookable)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only
    L = setup(a)
    import requests

    import tests.flat_claims as fc

    # one pooled session for everything: the container has only 1,024 ephemeral ports (TIME_WAIT runs out otherwise)
    sess = requests.Session()
    sess.mount("http://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=64))
    fc.requests = sess

    import os

    # the lab server runs with the suite's bypass token: the race's 30 writers + tower setup exceed 120 writes/min
    api = L.B + "/api"
    h = {
        "Authorization": f"Bearer {L.tok['owner']}",
        "X-Rate-Limit-Bypass": os.environ["LOGIN_RATE_LIMIT_BYPASS_TOKEN"],
    }

    def post(path, body):  # one key per write; a reset connection is retried with the same key (an idempotent replay)
        hdr = {**h, "Idempotency-Key": str(uuid.uuid4())}
        for k in range(4):
            try:
                return sess.post(api + path, json=body, headers=hdr, timeout=120)
            except requests.exceptions.ConnectionError:
                if k == 3:
                    raise
                time.sleep(1)

    cust = sess.get(api + "/customers", headers=h, params={"page_size": 20}, timeout=30).json()["items"]
    out = {"loops": 0, "drift": 0, "negative": 0, "lag_only": 0, "examples": []}
    import subprocess

    def tw():  # loopback TIME_WAIT sockets: the container has 1,024 ephemeral ports
        return subprocess.run(
            ["ss", "-tan", "state", "time-wait"], capture_output=True, text=True, check=False
        ).stdout.count("\n")

    for n in range(a.loops):
        if n and n % 25 == 0:  # a fresh website login (the access token lives ~15 min)
            L.people(("owner",))
            h["Authorization"] = f"Bearer {L.tok['owner']}"
        while tw() > 500:
            time.sleep(2)
        flats = own_flats(api, h, 30)
        ids, blk = [f["id"] for f in flats], flats[0]["block_id"]
        for i in range(10):  # the booked ones get their Flat cost on the website first (a booking needs it)
            cost_on_website(L, L.db.flats.find_one({"id": flats[i * 3]["id"]}, {"_id": 0}))

        def status(i, ids=ids):
            t = ("Hold", "Available")[i % 2] if a.focused else TARGETS[i % 4]
            return post("/inventory/status", {"flat_ids": ids, "status": t, "reason": "cnt1", "note": "cnt1",
                                              "hold_days": 2 if t == "Hold" else None}).status_code  # fmt: skip

        def book(i, flats=flats):
            f = flats[i * 3]
            return post("/bookings", {"flat_id": f["id"], "customer_id": cust[i % len(cust)]["id"], "booking_date": date.today().isoformat(),
                                      "plan_acceptance_mode": "In person", "price": {"p5": 0}}).status_code  # fmt: skip

        with cf.ThreadPoolExecutor(30) as ex:
            got = list(ex.map(lambda k: status(k) if k < 20 else book(k - 20), range(30)))
        for k, st in enumerate(got):  # proof the race really ran: answers per kind
            key = f"{'status' if k < 20 else 'booking'}_{st}"
            out[key] = out.get(key, 0) + 1
        first = True
        for _ in range(20):
            uc = L.db.blocks.find_one({"id": blk}, {"unit_counts": 1})["unit_counts"]
            sts = [f["status"] for f in L.db.flats.find({"block_id": blk, "is_active": True}, {"status": 1})]
            want = {s.lower(): sts.count(s) for s in STATUSES}  # recompute_block_counts' status keys
            bad = {k: (uc.get(k, 0), v) for k, v in want.items() if uc.get(k, 0) != v}
            if not bad:
                break
            first = False
            time.sleep(0.5)
        out["loops"] += 1
        neg = {k: v for k, v in uc.items() if isinstance(v, int | float) and v < 0}
        out["negative"] += bool(neg)
        if bad:
            out["drift"] += 1
            if len(out["examples"]) < 5:
                out["examples"].append({"loop": n, "block": blk, "counts_vs_flats": bad, "negative": neg})
        elif not first:
            out["lag_only"] += 1
        Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
