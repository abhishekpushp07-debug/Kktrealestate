"""phase-oabk Q-1450: the Q-252 method with the books variant — website p95 (the Q-252 screens, one measuring client)
while 20 phones build books (each: ask for a book, poll it every 2 s, fetch the file, ask for the next; Universal +
Powerful + history, PDF and XLSX), ≤ +15 % (Plan ≤ 10 %). r1 (orchestrator): every arm uses the Q-252 set-up — 20 load
clients, the Q-252 30 s warm-up (phones reading reports), 60 s arms — interleaved base → website-books (20 website users
building the same books through the website's own routes) → app-books → control (Q-252's own control: 20 website users
reading Powerful reports at 60/min) → q252 (Q-252's phone report reads, the sanity row), × trials.
python tools/lab/oabk_speed.py --base URL --db DB --out F.json [--secs 60] [--trials 2]"""

import argparse
import json
import random
import sys
import threading
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
import oa3a_speed as A
from oa2_common import BY, V1, Lab

KINDS = ["uni-book", "fin-1", "fin-2", "cus-1", "inv-1", "prj-1", "sal-1", "history"]
CALLS = {
    k: {"start": 0, "poll": 0, "ready": 0, "failed": 0, "cut_by_arm_end": 0, "conn_errors": 0}
    for k in ("app", "webbooks")
}
SLOW: dict = {}


def web_start(L, s, rnd):
    kind, fmt, h = rnd.choice(KINDS), rnd.choice(["pdf", "xlsx"]), {"Authorization": "Bearer " + L.tok["admin"], **BY}
    if kind == "uni-book":
        return (
            s.post(L.B + "/api/universal/books", json={"filters": {}, "format": fmt}, headers=h, timeout=120),
            "/api/universal/books/{}",
            h,
        )
    if kind == "history":
        return (
            s.post(L.B + "/api/history/exports", json={"format": fmt, "filters": {}}, headers=h, timeout=120),
            "/api/history/exports/{}",
            h,
        )
    code = kind.upper()
    url = L.B + f"/api/powerful/{code.split('-')[0].lower()}/{code}/export/{fmt}"
    return s.post(url, json={"filters": {}}, headers=h, timeout=120), "/api/powerful/books/{}", h  # fmt: skip


def loaders(L, keys, stop, stats, kind="app"):
    if kind in ("web", "q252"):
        return A.loaders(L, keys, stop, stats, "web" if kind == "web" else "app")

    def one(key, seed):
        while not stop.is_set():
            try:
                step(key, random.Random(seed := seed + 1000), requests.Session())
            except requests.RequestException:  # a reset under load is counted, the client carries on
                CALLS[kind]["conn_errors"] += 1
                time.sleep(1)

    def step(key, rnd, s):
        while not stop.is_set():
            if kind == "app":
                h = {"Authorization": "Bearer " + key}
                r = s.post(L.B + f"{V1}/books", json={"kind": rnd.choice(KINDS), "format": rnd.choice(["pdf", "xlsx"]),
                                                      "filters": {}}, headers=h, timeout=120)  # fmt: skip
                where = V1 + "/books/{}"
            else:  # website-books: the same books through the website's own routes
                r, where, h = web_start(L, s, rnd)
            CALLS[kind]["start"] += 1
            stats[r.status_code] = stats.get(r.status_code, 0) + 1
            if r.status_code == 429:
                SLOW[r.json().get("detail")] = SLOW.get(r.json().get("detail"), 0) + 1
                time.sleep(int(r.headers.get("Retry-After") or 5))
                continue
            js = r.json() if "json" in r.headers.get("content-type", "") else {}
            bid = js.get("book_id") or js.get("id")
            st = "ready" if r.status_code == 200 and not bid else "building"  # a small Powerful export answers at once
            while bid and not stop.is_set():
                time.sleep(2)
                p = s.get(L.B + where.format(bid), headers=h, timeout=120)
                CALLS[kind]["poll"] += 1
                st = (p.json().get("status") if p.status_code == 200 else "failed") or "failed"
                if st not in ("building", "queued", "running", "pending"):
                    break
            if st in ("ready", "done"):
                if bid:
                    f = s.get(L.B + where.format(bid) + "/file", headers=h, timeout=300)
                    CALLS[kind]["ready"] += f.status_code == 200
                else:
                    CALLS[kind]["ready"] += 1
            elif stop.is_set():
                CALLS[kind]["cut_by_arm_end"] += 1
            else:
                CALLS[kind]["failed"] += 1

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


ARMS = (("web_books", "webbooks"), ("app_books", "app"), ("control", "web"), ("q252", "q252"))


def drain(L, cap=1200):
    """r2: books an arm started keep building after it ends; the next arm starts only when none is building (else
    app-books met 'Three books are already building' and measured 429s, not books)."""
    t = time.monotonic()
    q = {"company_id": L.home, "status": {"$in": ["running", "queued"]}}
    while (
        L.db.report_books.count_documents(q) or L.db.history_exports.count_documents(q)
    ) and time.monotonic() - t < cap:
        time.sleep(2)
    return round(time.monotonic() - t, 1)


def run(L, keys, secs, trials, arms=ARMS):
    h = {"Authorization": "Bearer " + L.tok["admin"]}
    scr = {k: v for k, v in S.screens(L.B, h).items() if not v[0].startswith("POST")}
    c, res = requests.Session(), {a: {k: [] for k in scr} for a in ("base", *(a for a, _ in arms))}
    status = {a: {} for a, _ in arms}
    drained = {}

    def measure(arm):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            for name, (path, params) in scr.items():
                while True:  # an idle keep-alive the server closed between arms is re-dialled, not timed
                    try:
                        ms, r = S.timed(
                            lambda path=path, params=params: c.get(L.B + path, params=params, headers=h, timeout=120)
                        )
                        break
                    except requests.ConnectionError:
                        pass
                if r.status_code == 401:  # r3: the 15-minute access token ran out (arms + drains last longer)
                    L.tok["admin"] = L.login("admin")
                    h["Authorization"] = "Bearer " + L.tok["admin"]
                    continue
                assert r.status_code == 200, (name, r.status_code)
                res[arm][name].append(ms)

    stop = threading.Event()  # the Q-252 warm-up: phones reading reports, 30 s
    ts = loaders(L, keys, stop, {}, "q252")
    [t.start() for t in ts]
    time.sleep(30)
    stop.set()
    [t.join() for t in ts]
    trial = []
    for n in range(trials):
        snap = {a: {k: len(v) for k, v in res[a].items()} for a in res}
        measure("base")
        for arm, kind in arms:
            stop = threading.Event()
            ts = loaders(L, keys, stop, status[arm], kind)
            [t.start() for t in ts]
            time.sleep(3)
            measure(arm)
            stop.set()
            [t.join() for t in ts]
            drained[arm] = drain(L)
        allp = {a: S.p95([x for k, v in res[a].items() for x in v[snap[a][k] :]]) for a in res}
        trial.append(
            {a: {"p95": allp[a], "change_pct": round((allp[a] - allp["base"]) * 100 / allp["base"], 1)} for a in res}
        )
        print("trial", n + 1, json.dumps(trial[-1]), flush=True)
    allp = {a: S.p95([x for v in res[a].values() for x in v]) for a in res}
    screens = {k: {a: S.p95(res[a][k]) for a in res} for k in scr}
    return {"trials": trial, "all": {a: {"p95": allp[a], "change_pct": round((allp[a] - allp["base"]) * 100 / allp["base"], 1),
                                         "n": sum(len(v) for v in res[a].values())} for a in res},
            "screens_p95": screens, "load_calls": status, "drain_s_last_trial": drained}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    ap.add_argument("--trials", type=int, default=2)
    ap.add_argument("--skip", default="", help="arms to leave out (e.g. app_books on a tree without OA-BK)")
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-(speedbk|loadbk)-"}}, {"$set": {"status": "unlinked"}}
    )
    keys = [L.link("owner", "dev-speedbk-owner-0")]
    L.opt = L.call("GET", V1 + "/catalog", keys[0])[1]["options"]
    load_keys = [
        L.link("x", f"dev-loadbk-{i:02d}", phone=ph) for i, ph in enumerate(p for p in S.clones(L, 7) for _ in range(3))
    ][:20]
    arms = tuple(x for x in ARMS if x[0] not in a.skip.split(","))
    R = {"q1450": run(L, load_keys, a.secs, a.trials, arms), "calls": CALLS, "slow_down_by": SLOW}
    if "app_books" not in R["q1450"]["all"]:
        Path(a.out).write_text(json.dumps(R, indent=1))
        print(json.dumps({"all": R["q1450"]["all"], "calls": CALLS}))
        return 0
    ab = R["q1450"]["all"]["app_books"]["change_pct"]
    R["PASS"] = (
        ab <= 15 and not set(R["q1450"]["load_calls"]["app_books"]) - {200, 202, 429} and CALLS["app"]["ready"] > 0
    )
    R["PLAN_le_10pct"] = ab <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({"PASS": R["PASS"], "all": R["q1450"]["all"], "calls": CALLS}))
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
