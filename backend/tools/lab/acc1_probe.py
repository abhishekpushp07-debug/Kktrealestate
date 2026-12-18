"""ACC1 on a fresh copy (replica set or standalone): while the Owner sets Sales' access again and again (the same body:
Sales' roles + a direct DENY of sales.customer.view, which the Sales role grants), Sales reads.
wrong-allow = GET /api/customers answered 200 (the deny was missing); wrong-deny = GET /api/bookings (the role grants it,
nothing in the body touches it) answered 403. Must: 0 wrong-allows.
python tools/lab/acc1_probe.py --base URL --db DB --out F.json"""

import argparse
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka5a_lab import setup
from oa2_common import ip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # a copy only (refuses the preview)
    L = setup(a)
    su = L.user("sales")
    body = {
        "role_ids": su.get("role_ids") or [su["role_id"]],
        "direct": [{"code": "sales.customer.view", "effect": "deny", "reason": "acc1 probe"}],
    }
    put = lambda: L.call("PUT", f"/api/admin/access/users/{su['id']}", L.tok["owner"], body)[0]
    get = lambda p: L.call("GET", p, L.tok["sales"], params={"page_size": 1}, hdr=ip())[0]
    first = put()
    quiet = {"customers": get("/api/customers"), "bookings": get("/api/bookings")}
    stop, sets = threading.Event(), []

    def writer():
        while not stop.is_set() and len(sets) < 300:
            sets.append(put())

    t = threading.Thread(target=writer)
    t.start()
    seen = {"customers": [], "bookings": []}
    while t.is_alive():
        seen["customers"].append(get("/api/customers"))
        seen["bookings"].append(get("/api/bookings"))
    stop.set()
    t.join()
    out = {"first_put": first, "quiet": quiet, "sets": len(sets), "set_statuses": sorted(set(sets)),
           "reads": len(seen["customers"]) * 2, "wrong_allow": seen["customers"].count(200),
           "wrong_deny": seen["bookings"].count(403), "other": sorted({s for v in seen.values() for s in v} - {200, 403})}  # fmt: skip
    out["PASS"] = quiet == {"customers": 403, "bookings": 200} and out["wrong_allow"] == 0
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
