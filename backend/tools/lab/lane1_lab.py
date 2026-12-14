"""phase-lane1 lab on a scratch copy (two trees on the same copy: BEFORE = phase-bka3c, AFTER = lane1).
  lane   (Q-1490): device() + reader end to end, in-process, of the tree in --tree (the BKA3d LANE1 meter; the reader's
          rate-limit doc is emptied outside the timer so 300 calls stay under the limit).
  replay (Q-1491): every owner-app route, BEFORE vs AFTER, for Owner, Sales, Accounts, a one-project person, a locked
          company and an unlinked phone: status, body (no request_id) and headers.
  flips  (Q-1492): 200 lock / rights / unlink flips under 10 concurrent phones on AFTER: calls served after a flip commits.
  burst  (Q-1493): 3× the reader limit across two AFTER workers in one window, 5 runs: calls allowed beyond the limit.
python tools/lab/lane1_lab.py PART --base URL [--after URL --after2 URL] --db DB --out F.json [--tree DIR]"""

import argparse
import asyncio
import json
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import ADM, BY, LINK, V1, Lab

S = V1 + "/sales"
SKIP_H = {"date", "x-request-id", "server-timing", "x-response-time", "content-length"}
LOCK, UNLOCK = "482915", "7391046285"


def lane(a, L):
    sys.path.insert(0, f"{a.tree}/backend")
    key = L.link("owner", "dev-lane1-lane")

    async def go():
        import inspect

        from starlette.requests import Request

        import core.company_scope as cs
        from routers import owner_app as OA

        req = Request({"type": "http", "method": "GET", "path": S + "/projects", "headers":
                       [(b"authorization", f"Bearer {key}".encode())], "client": ("127.0.0.1", 1), "query_string": b""})  # fmt: skip
        home = await OA._home()
        link = (await OA._check(req, home, key))[0]
        new = "request" in inspect.signature(OA.reader).parameters

        async def whole():
            agen = OA.turn()
            await agen.__anext__()
            await (OA.reader(req, None) if new else OA.reader(await OA.device(req, None)))
            await agen.aclose()

        out = []
        with cs.use_company(home, "lane1 lab"):
            await whole()
            for _ in range(a.n):
                await OA.db.rate_limits.delete_many({"bucket": f"ownerapp-reports:{link['id']}"})
                t0 = time.perf_counter()
                await whole()
                out.append((time.perf_counter() - t0) * 1000)
        return {"tree": a.tree, "lane1": new, "n": a.n, "median_ms": round(statistics.median(out), 3),
                "p95_ms": round(sorted(out)[int(a.n * 0.95)], 3)}  # fmt: skip

    return asyncio.new_event_loop().run_until_complete(go())


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k != "request_id"}
    return [strip(v) for v in x] if isinstance(x, list) else x


def routes(L, who, key):
    """Every owner-app GET this person can reach, with real ids from the copy; plus the writes' refusals."""
    from services import owner_app_reports as OR

    db, home = L.db, L.home
    proj = db.projects.find_one({"company_id": home, "status": {"$ne": "archived"}}, {"id": 1})
    blk = db.blocks.find_one({"company_id": home, "project_id": proj["id"]}, {"id": 1}) or {}
    flat = db.flats.find_one({"company_id": home, "project_id": proj["id"]}, {"id": 1}) or {}
    cust = db.customers.find_one({"company_id": home}, {"id": 1, "phone": 1}) or {}
    g = ["/catalog", "/me", "/lock-state", "/health"] + [f"/reports/{r}" for r in OR.registry()]
    g += [
        f"/sales/{x}" for x in ("projects", "hold-reasons", "parking", "sales-users", "settings/bookings", "customers")
    ]
    g += [f"/sales/projects/{proj['id']}/towers", f"/sales/towers/{blk.get('id')}/grid", f"/sales/customers/{cust.get('id')}",
          f"/sales/customers/check-duplicate?phone={cust.get('phone', '')}"]  # fmt: skip
    g += [f"/sales/flats/{flat.get('id')}/{x}" for x in ("card", "plans", "present", "hold")]
    calls = [("GET", p, None, {}) for p in g]
    calls += [("POST", "/sales/bookings", {}, {"Idempotency-Key": f"lane1-{who}"}), ("POST", "/sales/customers", {}, {}),
              ("POST", f"/sales/flats/{flat.get('id')}/hold", {}, {}), ("POST", "/unlock", {"pin": "000000"}, {})]  # fmt: skip
    return calls


def one(L, base, key, c):
    m, p, body, h = c
    r = L.s.request(m, base + V1 + p, json=body, headers={**h, "Authorization": "Bearer " + key}, timeout=300)
    try:
        b = strip(r.json())
    except ValueError:
        b = r.text
    return r.status_code, b, {k: v for k, v in r.headers.items() if k.lower() not in SKIP_H}


def replay(a, L):
    L.people(("owner", "accounts", "partner", "sales"))
    keys = {w: L.link(w, f"dev-lane1-{w}") for w in ("owner", "accounts", "partner", "sales")}
    R = {"compared": 0, "equal": 0, "diffs": [], "per_person": {}, "status": {}}

    def cmp(tag, key, calls):
        n = 0
        for c in calls:
            b, f = one(L, a.base, key, c), one(L, a.after, key, c)
            R["compared"] += 1
            R["status"][str(b[0])] = R["status"].get(str(b[0]), 0) + 1
            if b == f:
                R["equal"] += 1
            else:
                R["diffs"].append({"who": tag, "call": c[:2], "before": str(b)[:300], "after": str(f)[:300]})
            n += 1
        R["per_person"][tag] = n

    for w, k in keys.items():
        cmp(w, k, routes(L, w, k))
    owner_calls = routes(L, "owner", keys["owner"])
    lock(L, LOCK)
    cmp("locked_company", keys["owner"], owner_calls)
    cmp("locked_sales", keys["sales"], routes(L, "sales", keys["sales"]))
    lock(L, UNLOCK)
    gone = L.link("sales", "dev-lane1-gone")
    one(L, a.after, gone, ("POST", "/unlink", None, {}))
    cmp("unlinked_phone", gone, routes(L, "sales", gone))
    R["PASS"] = R["compared"] == R["equal"] and not R["diffs"]
    return R


def lock(L, pin):
    """JRN-916 (lab copy only): the lock / unlock code at the staff sign-in."""
    import os

    st, js, _ = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"},
                       hdr=BY)  # fmt: skip
    tok = js["access_token"]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call("PUT", "/api/emergency-lock", tok, {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": LOCK,
                                                    "unlock_code": UNLOCK})  # fmt: skip
    st = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": pin}, hdr=BY)[0]
    return st


def flips(a, L):
    """10 phones of Sales call /sales/projects nonstop; 200 flips: 100 lock→unlock, 60 rights (the inventory right
    dropped → 403 → given back), 40 unlinks (a phone revoked → 401 → a new phone linked). A call sent after a flip's
    commit returned and answered before its undo began must not be 200 (for an unlink: that phone's calls)."""
    from oa2_common import INV1

    L.people(("owner", "sales"))
    L.tick("sales", add=(LINK, INV1))
    seq = [0]
    phones = [{"key": L.link("sales", f"dev-lane1-f{i}"), "dev": f"dev-lane1-f{i}"} for i in range(10)]
    log, stop, mu = [], threading.Event(), threading.Lock()

    def phone(i):
        while not stop.is_set():
            k = phones[i]["key"]
            t0 = time.monotonic()
            st = one(L, a.after, k, ("GET", "/sales/projects", None, {}))[0]
            with mu:
                log.append((i, k, t0, time.monotonic(), st))

    def relink(i):
        with mu:
            seq[0] += 1
            dev = f"dev-lane1-f{i}-{seq[0]}"
        phones[i] = {"key": L.link("sales", dev), "dev": dev}

    wins = []
    ex = ThreadPoolExecutor(10)
    futs = [ex.submit(phone, i) for i in range(10)]
    plan = ["lock"] * 100 + ["rights"] * 60 + ["unlink"] * 40
    __import__("random").Random(7).shuffle(plan)
    for n, kind in enumerate(plan):
        if kind == "lock":
            assert lock(L, LOCK) in (200, 401, 409), kind
            t1 = time.monotonic()
            time.sleep(0.3)
            t2 = time.monotonic()
            lock(L, UNLOCK)
            wins.append((kind, None, t1, t2))
        elif kind == "rights":
            L.tick("sales", drop=(INV1,))
            t1 = time.monotonic()
            time.sleep(0.3)
            t2 = time.monotonic()
            L.tick("sales", add=(INV1,))
            wins.append((kind, None, t1, t2))
        else:
            i = n % 10
            k = phones[i]["key"]
            lid = L.db.owner_app_links.find_one({"device_id": phones[i]["dev"]}, sort=[("asked_at", -1)])["id"]
            assert L.call("POST", f"{ADM}/links/{lid}/revoke", L.tok["owner"])[0] == 200
            t1 = time.monotonic()
            time.sleep(0.3)
            t2 = time.monotonic()
            relink(i)
            wins.append((kind, k, t1, t2))
        time.sleep(0.2)
    stop.set()
    [f.result() for f in futs]
    judged, served, bad = 0, 0, []
    for kind, k, t1, t2 in wins:
        for i, key, s0, s1, st in log:
            if s0 > t1 and s1 < t2 and (k is None or key == k):
                judged += 1
                if st == 200:
                    served += 1
                    bad.append((kind, st))
    stat = {}
    for *_, st in log:
        stat[str(st)] = stat.get(str(st), 0) + 1
    return {"flips": len(wins), "calls": len(log), "judged_after_commit": judged, "served_after_commit": served,
            "bad": bad[:20], "status": stat, "PASS": served == 0 and judged > 0}  # fmt: skip


def burst(a, L):
    """5 runs: one phone, 360 calls (3× the 120/min reader limit) split over two AFTER workers inside one window."""
    L.people(("owner",))
    key = L.link("owner", "dev-lane1-burst")
    runs = []
    for _ in range(5):
        time.sleep(60 - time.time() % 60 + 0.5)  # the start of a fresh window
        t0 = time.time()
        with ThreadPoolExecutor(24) as ex:
            got = list(ex.map(lambda i: L.s.get((a.after, a.after2)[i % 2] + S + "/hold-reasons",
                                                headers={"Authorization": "Bearer " + key}, timeout=60), range(360)))  # fmt: skip
        ok = sum(r.status_code == 200 for r in got)
        slow = [r for r in got if r.status_code == 429]
        runs.append({"seconds": round(time.time() - t0, 1), "allowed": ok, "beyond": max(0, ok - 120), "429": len(slow),
                     "other": sorted({r.status_code for r in got} - {200, 429}),
                     "slow_down": all(r.json().get("code") == "SLOW_DOWN" and r.headers.get("retry-after") for r in slow),
                     "same_window": int(t0 // 60) == int(time.time() // 60)})  # fmt: skip
    return {"runs": runs, "PASS": all(r["beyond"] == 0 and r["allowed"] == 120 and r["slow_down"] and not r["other"]
                                      and r["same_window"] for r in runs)}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("lane", "replay", "flips", "burst"))
    ap.add_argument("--base", required=True)
    ap.add_argument("--after")
    ap.add_argument("--after2")
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tree", default="/root/lane1wt")
    ap.add_argument("--n", type=int, default=300)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    if a.part == "lane":
        L.people(("owner",))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-lane1"}}, {"$set": {"status": "unlinked"}})
    R = globals()[a.part](a, L)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("diffs", "bad")} | {"diffs": len(R.get("diffs", []))}))


if __name__ == "__main__":
    sys.exit(main())
