"""phase-lane1 lab on a scratch copy (two trees on the same copy: BEFORE = phase-bka3c, AFTER = lane1).
  lane   (Q-1490): device() + reader end to end, in-process, of the tree in --tree (the BKA3d LANE1 meter; the reader's
          rate-limit doc is emptied every 100 calls, outside the timer, so 300 calls stay under the limit).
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
T0 = ["9"]  # replay start (UTC ISO)
VOLATILE = (
    "request_id",
    "server_time",
    "generated_at",
    "ms",
    "age_s",
)  # per call / per build: the clock and build time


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

        out, same = [], []
        with cs.use_company(home, "lane1 lab"):
            if new:  # the one round trip gives exactly data_stamp() and _still_on(), on this copy's real data
                from services import ttlcache

                off = L.db.users.find_one({"company_id": home, "id": {"$ne": link["user_id"]}}, {"id": 1})
                L.db.users.update_one({"id": off["id"]}, {"$set": {"is_active": False}})  # one person off for the check
                for uid in (link["user_id"], off["id"], "nobody"):
                    same.append([uid[:8], await OA._fresh(home, uid) == (await ttlcache._data_stamp_read(),
                                                                         await OA._still_on(home, uid))])  # fmt: skip
                L.db.users.update_one({"id": off["id"]}, {"$set": {"is_active": True}})
            await whole()
            for i in range(a.n):
                if i % 100 == 0:  # under the 120/min limit; a journaled delete, then let it settle (outside the timer)
                    await OA.db.rate_limits.delete_many({"bucket": f"ownerapp-reports:{link['id']}"})
                    await asyncio.sleep(0.2)
                t0 = time.perf_counter()
                await whole()
                out.append((time.perf_counter() - t0) * 1000)
        return {"tree": a.tree, "lane1": new, "n": a.n, "fresh_same": same, "median_ms": round(statistics.median(out), 3),
                "p95_ms": round(sorted(out)[int(a.n * 0.95)], 3)}  # fmt: skip

    return asyncio.new_event_loop().run_until_complete(go())


def strip(x):
    """The answer without request IDs, the clock, and drill tokens (a token carries its answer's build time)."""
    if isinstance(x, dict):
        return {k: ({f: "<token>" for f in v} if k == "drill" and isinstance(v, dict) else strip(v))
                for k, v in x.items() if k not in VOLATILE and not (k == "drill" and isinstance(v, str))}  # fmt: skip
    if isinstance(x, list):  # HISTORY: rows the lab's own calls wrote (after T0) are not compared
        return [strip(v) for v in x if not (isinstance(v, dict) and str(v.get("at", "")) >= T0[0])]
    return x


def routes(L, who, key):
    """Every owner-app GET this person can reach, with real ids from the copy; plus the writes' refusals."""
    from services import owner_app_reports as OR

    db, home = L.db, L.home
    proj = db.projects.find_one({"company_id": home, "status": {"$ne": "archived"}}, {"id": 1})
    blk = db.blocks.find_one({"company_id": home, "project_id": proj["id"]}, {"id": 1}) or {}
    flat = db.flats.find_one({"company_id": home, "project_id": proj["id"]}, {"id": 1}) or {}
    cust = db.customers.find_one({"company_id": home}, {"id": 1, "phone": 1}) or {}
    g = ["/catalog", "/me", "/lock-state", "/health"] + [f"/reports/{r}" for r in OR.registry()]
    st, js, _ = L.call("GET", V1 + "/reports/HISTORY", key)
    if st == 200 and js["data"].get("next_cursor"):  # HISTORY's next page (older rows: fixed)
        g.append(f"/reports/HISTORY?cursor={js['data']['next_cursor']}")
    g += [
        f"/sales/{x}" for x in ("projects", "hold-reasons", "parking", "sales-users", "settings/bookings", "customers")
    ]
    g += [f"/sales/projects/{proj['id']}/towers", f"/sales/towers/{blk.get('id')}/grid", f"/sales/customers/{cust.get('id')}",
          f"/sales/customers/check-duplicate?phone={cust.get('phone', '')}"]  # fmt: skip
    g += [f"/sales/flats/{flat.get('id')}/{x}" for x in ("card", "plans", "present", "hold")]
    calls = [("GET", p, None, {}) for p in g]
    calls += [("POST", "/sales/bookings", {}, {"Idempotency-Key": "new"}), ("POST", "/sales/customers", {}, {}),
              ("POST", f"/sales/flats/{flat.get('id')}/hold", {}, {}), ("POST", "/unlock", {"pin": "582913"}, {})]  # fmt: skip
    return calls


def where(b, f, path="") -> list:
    """The paths where two answers differ (a few)."""
    if isinstance(b, dict) and isinstance(f, dict):
        return [p for k in sorted(set(b) | set(f), key=str) for p in where(b.get(k), f.get(k), f"{path}/{k}")][:6]
    if isinstance(b, list | tuple) and isinstance(f, list | tuple) and len(b) == len(f):
        return [p for i, (x, y) in enumerate(zip(b, f, strict=True)) for p in where(x, y, f"{path}/{i}")][:6]
    return [] if b == f else [f"{path}: {str(b)[:60]} | {str(f)[:60]}"]


def found(x) -> list:
    """Every drill token anywhere in an answer."""
    if isinstance(x, dict):
        own = [v for v in ([x["drill"]] if isinstance(x.get("drill"), str) else []) if v]
        return own + [t for v in x.values() for t in found(v)]
    return [t for v in x for t in found(v)] if isinstance(x, list) else []


def drills(L, key) -> list:
    """OA-DR: per report, its first drill token's rows. Each backend drills with the token from its own answer (a
    token carries its answer's build time); the reports are opened on both, so both are equally warm."""
    from services import owner_app_reports as OR

    return [("DRILL", rid, None, {}) for rid in OR.registry()]


def moving(c, b, f) -> bool:
    """HISTORY page 1 moves with every call (each call is a History row): the rows both pages hold must be equal and in
    the same order, the rest of the answer equal apart from the next-page cursor. Its next page is compared exactly."""
    if c[1] != "/reports/HISTORY" or b[0] != 200 or (b[0], b[2]) != (f[0], f[2]):
        return False
    bi, fi = b[1]["data"].get("items", []), f[1]["data"].get("items", [])
    ids = {r["id"] for r in bi} & {r["id"] for r in fi}
    rest = [
        {**x, "data": {k: v for k, v in x["data"].items() if k not in ("items", "next_cursor")}} for x in (b[1], f[1])
    ]
    return (
        rest[0] == rest[1] and [r for r in bi if r["id"] in ids] == [r for r in fi if r["id"] in ids] and len(ids) > 0
    )


def one(L, base, key, c):
    m, p, body, h = c
    if m == "DRILL":
        r = L.s.get(f"{base}{V1}/reports/{p}", headers={"Authorization": "Bearer " + key}, timeout=300)
        tok = r.status_code == 200 and next(iter(found(r.json())), None)
        if not tok:
            return "no drill", r.status_code
        m, p = "GET", f"/reports/{p}/drill?d={tok}"
    h = {k: (__import__("uuid").uuid4().hex if v == "new" else v) for k, v in h.items()}
    r = L.s.request(m, base + V1 + p, json=body, headers={**h, "Authorization": "Bearer " + key}, timeout=300)
    try:
        b = strip(r.json())
    except ValueError:
        b = r.text
    hd = {k.lower(): v for k, v in r.headers.items() if k.lower() not in SKIP_H}
    if "etag" in hd:  # the ETag middleware's sha1 of the body (the body is compared): it must be that sha1 on both
        hd["etag"] = hd["etag"] == '"' + __import__("hashlib").sha1(r.content).hexdigest()[:32] + '"'
    return r.status_code, b, hd


def replay(a, L):
    from datetime import UTC, datetime

    T0[0] = datetime.now(UTC).isoformat()
    L.people(("owner", "accounts", "partner", "sales"))
    keys = {w: L.link(w, f"dev-lane1-{w}") for w in ("owner", "accounts", "partner", "sales")}
    R = {"compared": 0, "equal": 0, "diffs": [], "per_person": {}, "status": {}, "equal_on_repeat": []}

    def cmp(tag, key, calls):
        n = 0
        for c in calls:
            L.db.rate_limits.delete_many({"bucket": {"$regex": "^ownerapp-reports:"}})  # the limit: see burst
            b, f = one(L, a.base, key, c), one(L, a.after, key, c)
            R["compared"] += 1
            R["status"][str(b[0])] = R["status"].get(str(b[0]), 0) + 1
            if b != f:  # a stamp / ETag moved between the two calls, or a first refusal: the same call again on both
                b2, f2 = one(L, a.base, key, c), one(L, a.after, key, c)
                if b2 == f2:
                    R["equal_on_repeat"].append({"who": tag, "call": c[:2], "first": where(b, f)[:2]})
                    b, f = b2, f2
            if b == f or moving(c, b, f):
                R["equal"] += 1
            else:
                R["diffs"].append({"who": tag, "call": c[:2], "where": where(b, f)})
            n += 1
        R["per_person"][tag] = n

    for w, k in keys.items():
        cmp(w, k, routes(L, w, k) + drills(L, k))
    owner_calls = routes(L, "owner", keys["owner"])
    lock(L, LOCK)
    time.sleep(3)  # EL1: the other backend's lock loop (every 2 s) — both locked before comparing
    cmp("locked_company", keys["owner"], owner_calls)
    cmp("locked_sales", keys["sales"], routes(L, "sales", keys["sales"]))
    lock(L, UNLOCK)
    time.sleep(3)
    gone = L.link("sales", "dev-lane1-gone")
    one(L, a.after, gone, ("POST", "/unlink", None, {}))
    cmp("unlinked_phone", gone, routes(L, "sales", gone))
    R["PASS"] = R["compared"] == R["equal"] and not R["diffs"]
    return R


def lock(L, pin):
    """JRN-916 (lab copy only): the lock / unlock code at the staff sign-in."""
    import os

    if pin == LOCK and not getattr(L, "codes_set", False):  # the lab's codes, once (a locked company has no sign-in)
        st, js, _ = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"},
                           hdr=BY)  # fmt: skip
        assert st == 200, ("staff login", st, str(js)[:300])
        tok = js["access_token"]
        if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):  # (the run script empties the copy's codes)
            st, js, _ = L.call("PUT", "/api/emergency-lock", tok, {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"],
                                                                   "lock_code": LOCK, "unlock_code": UNLOCK})  # fmt: skip
            assert st == 200, ("codes", st, str(js)[:300])
        L.codes_set = True
    st = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": pin}, hdr=BY)[0]
    if pin == UNLOCK:
        L.tok["owner"] = L.login("owner")  # the lock ended every website session
    return st


def flips(a, L):
    """10 phones (Sales 3, Accounts 3, Partner 2, Owner 2; at most 3 a person) call /sales/projects about 1.5 times a
    second each (under the 120/min reader limit); 200 flips: 100 lock→unlock, 60 rights (Sales loses the projects right
    → 403 → given back), 40 unlinks (a phone revoked → 401 → a new phone linked). A call sent after a flip's commit
    returned and answered before its undo began must not be 200 (rights: Sales phones; unlink: that phone)."""
    right = "masters.project.view"
    L.people(("owner", "accounts", "partner", "sales"))  # the replay's phones (one PIN phone per person)
    L.tick("sales", add=(LINK, right))
    who = ["sales"] * 3 + ["accounts"] * 3 + ["partner"] * 2 + ["owner"] * 2
    seq = [0]
    phones = [{"key": L.link(w, f"dev-lane1-f{i}"), "dev": f"dev-lane1-f{i}", "who": w} for i, w in enumerate(who)]
    log, stop, mu = [], threading.Event(), threading.Lock()

    def phone(i):
        while not stop.is_set():
            k = phones[i]["key"]
            t0 = time.monotonic()
            st = one(L, a.after, k, ("GET", "/sales/projects", None, {}))[0]
            with mu:
                log.append((phones[i]["who"], k, t0, time.monotonic(), st))
            time.sleep(0.6)

    def relink(i):
        with mu:
            seq[0] += 1
            dev = f"dev-lane1-f{i}-{seq[0]}"
        phones[i] = {"key": L.link(who[i], dev), "dev": dev, "who": who[i]}

    def window(kind, k=None, w=None):
        t1 = time.monotonic()
        time.sleep(0.5)
        wins.append((kind, k, w, t1, time.monotonic()))

    wins = []
    ex = ThreadPoolExecutor(10)
    futs = [ex.submit(phone, i) for i in range(10)]
    plan = ["lock"] * 100 + ["rights"] * 60 + ["unlink"] * 40
    __import__("random").Random(7).shuffle(plan)
    for n, kind in enumerate(plan):
        if kind == "lock":
            assert lock(L, LOCK) in (200, 401, 409), kind
            window(kind)
            lock(L, UNLOCK)
        elif kind == "rights":
            L.tick("sales", drop=(right,))
            window(kind, w="sales")
            L.tick("sales", add=(right,))
        else:
            i = n % 10
            k = phones[i]["key"]
            lid = L.db.owner_app_links.find_one({"device_id": phones[i]["dev"]}, sort=[("asked_at", -1)])["id"]
            assert L.call("POST", f"{ADM}/links/{lid}/revoke", L.tok["owner"])[0] == 200
            window(kind, k=k)
            relink(i)
        time.sleep(0.3)
    stop.set()
    [f.result() for f in futs]
    judged, served, bad, by = 0, 0, [], {}
    for kind, k, w, t1, t2 in wins:
        for pw, key, s0, s1, st in log:
            if s0 > t1 and s1 < t2 and (k is None or key == k) and (w is None or pw == w):
                judged += 1
                by.setdefault(kind, {}).setdefault(str(st), 0)
                by[kind][str(st)] += 1
                if st == 200:
                    served += 1
                    bad.append((kind, pw, st))
    stat = {}
    for *_, st in log:
        stat[str(st)] = stat.get(str(st), 0) + 1
    return {"flips": len(wins), "calls": len(log), "judged_after_commit": judged, "served_after_commit": served,
            "judged_by_kind": by, "bad": bad[:20], "status": stat, "PASS": served == 0 and judged > 0}  # fmt: skip


def burst(a, L):
    """5 runs: one phone, 360 calls (3× the 120/min reader limit) split over two AFTER workers inside one window."""
    L.people(("owner",))
    key = L.link("owner", "dev-lane1-burst")
    runs = []
    for _ in range(5):
        time.sleep(60 - time.time() % 60 + 0.5)  # the start of a fresh window
        t0 = time.time()
        with ThreadPoolExecutor(
            4
        ) as ex:  # 2 in flight per worker: under the lane's per-phone cap (its 429 is not the limit)
            got = list(ex.map(lambda i: L.s.get((a.after, a.after2)[i % 2] + S + "/hold-reasons",
                                                headers={"Authorization": "Bearer " + key}, timeout=60), range(360)))  # fmt: skip
        ok = sum(r.status_code == 200 for r in got)
        slow = [r for r in got if r.status_code == 429]
        runs.append({"seconds": round(time.time() - t0, 1), "allowed": ok, "beyond": max(0, ok - 120), "429": len(slow),
                     "429_limit": sum("Too many report calls" in r.text for r in slow),
                     "other": sorted({r.status_code for r in got} - {200, 429}),
                     "slow_down": all(r.json().get("code") == "SLOW_DOWN" and r.headers.get("retry-after") for r in slow),
                     "same_window": int(t0 // 60) == int(time.time() // 60)})  # fmt: skip
    return {"runs": runs, "PASS": all(r["beyond"] == 0 and r["slow_down"] and not r["other"] and r["same_window"]
                                      for r in runs)}  # fmt: skip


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
    from tools._env import bind_db

    bind_db(a.db)  # the lab copy, before any app import
    L = Lab(a.base, a.db)
    if a.part == "lane":
        L.people(("owner",))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-lane1"}}, {"$set": {"status": "unlinked"}})
    R = globals()[a.part](a, L)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("diffs", "bad", "equal_on_repeat")}
                     | {"diffs": len(R.get("diffs", [])), "equal_on_repeat": len(R.get("equal_on_repeat", []))}))  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
