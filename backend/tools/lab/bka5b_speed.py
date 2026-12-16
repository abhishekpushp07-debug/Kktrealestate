"""phase-bka5b Q-1543 (the Q-252 method): website p95 (the Q-252 screens, one measuring client) while 10 phones each
open a booking document every 10 s (statement, cost sheet, allotment, receipt or demand letter: request + file) and
browse the booking list / a booking in the other seconds. The website-only control opens the same PDFs through the
website's own routes and browses the same screens. ≤ +15 % (Plan ≤ 10 %), app ≤ control + 5 points.
python tools/lab/bka5b_speed.py --base URL --db DB --out F.json [--secs 60]"""

import argparse
import json
import random
import sys
import time
import uuid
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab

A = V1 + "/sales"
WEB_ONLY = [False]
NO_DOCS = [False]
PVB = [False]  # PDF1 Q-1551 (meter of 2026-12-15): the "app" arm = website browse-only, the "web" arm = browse + PDFs
DOCS = ("statement", "cost_sheet", "allotment", "receipt", "demand_letter")
WEB = {"statement": "/bookings/{b}/statement.pdf", "cost_sheet": "/bookings/{b}/cost-sheet.pdf",
       "allotment": "/bookings/{b}/allotment.pdf", "receipt": "/payments/{p}/receipt.pdf",
       "demand_letter": "/bookings/{b}/demands/{d}/letter.pdf"}  # fmt: skip


def loaders(L, keys, stop, stats, kind="app"):
    import threading

    nodocs = NO_DOCS[0]
    if kind == "app" and PVB[0]:
        kind, nodocs = "web", True
    elif kind == "app" and WEB_ONLY[0]:  # PDF1 Q-1551: the website-only control arm; the app arm runs unloaded
        return []

    q = {"company_id": L.home, "status": "Active", "booking_date": {"$lte": date.today().isoformat()}}
    bks = [b["id"] for b in L.db.bookings.find(q, {"id": 1})]
    pays = [(p["id"], p["booking_id"]) for p in L.db.payments.find({"company_id": L.home, "booking_id": {"$in": bks}},
                                                                    {"id": 1, "booking_id": 1}).limit(2000)]  # fmt: skip
    dems = [(x["id"], x["booking_id"]) for x in L.db.demands.find({"company_id": L.home, "booking_id": {"$in": bks}},
                                                                  {"id": 1, "booking_id": 1}).limit(2000)]  # fmt: skip

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        h = {"Authorization": "Bearer " + (key if kind == "app" else L.tok["admin"]), **({} if kind == "app" else BY)}
        base = L.B + (A if kind == "app" else "/api")
        nxt, tick = time.monotonic(), seed
        while not stop.is_set():
            tick += 1
            try:
                if tick % 10 == 0 and not nodocs:  # a document
                    k, b = rnd.choice(DOCS), rnd.choice(bks)
                    p, _ = rnd.choice(pays)
                    d, db_ = rnd.choice(dems)
                    ids = {"receipt": {"payment_id": p}, "demand_letter": {"booking_id": db_, "demand_id": d}}.get(
                        k, {"booking_id": b}
                    )
                    if kind == "app":
                        r = s.post(base + "/documents/request", json={"kind": k, **ids}, headers=h, timeout=120)
                        if r.status_code == 200:
                            r = s.get(L.B + r.json()["file"], headers=h, timeout=120)
                    else:
                        r = s.get(base + WEB[k].format(b=ids.get("booking_id"), p=p, d=d), headers=h, timeout=120)
                    stats["docs"] = stats.get("docs", 0) + 1
                else:  # browse
                    path = "/bookings" if rnd.random() < 0.5 else f"/bookings/{rnd.choice(bks)}"
                    r = s.get(base + path, headers=h, timeout=120)
                stats[r.status_code] = stats.get(r.status_code, 0) + 1
            except requests.RequestException:
                stats["conn_error"] = stats.get("conn_error", 0) + 1
            nxt += 1.0
            time.sleep(max(0, nxt - time.monotonic()))

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


def q3(L, keys, secs):
    """BKA5b Q-1543 (meter of 2026-12-15): base, browse-only, website PDF arm (control), app arm — interleaved, twice."""
    import threading
    import time

    import requests

    h = {"Authorization": "Bearer " + L.tok["admin"]}
    scr = {k: v for k, v in S.screens(L.B, h).items() if not v[0].startswith("POST")}
    c = requests.Session()
    arms = ("base", "browse", "web", "app")
    res = {a: [] for a in arms} | {"status": {}, "reconnects": 0}

    def measure(arm):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            for path, params in scr.values():
                while True:
                    try:
                        ms, r = S.timed(
                            lambda path=path, params=params: c.get(L.B + path, params=params, headers=h, timeout=120)
                        )
                        break
                    except requests.ConnectionError:
                        res["reconnects"] += 1
                assert r.status_code == 200, (path, r.status_code)
                res[arm].append(ms)

    def loaded(arm, kind, nodocs):
        NO_DOCS[0] = nodocs
        stop = threading.Event()
        ts = loaders(L, keys, stop, res["status"].setdefault(arm, {}), kind)
        [t.start() for t in ts]
        time.sleep(3)
        measure(arm)
        stop.set()
        [t.join() for t in ts]

    stop = threading.Event()
    ts = loaders(L, keys, stop, {}, "app")
    [t.start() for t in ts]
    time.sleep(30)
    stop.set()
    [t.join() for t in ts]
    for _ in range(2):
        measure("base")
        loaded("browse", "web", True)
        loaded("web", "web", False)
        loaded("app", "app", False)
    NO_DOCS[0] = False
    p = {a: S.p95(res[a]) for a in arms}
    pct = {a: round((p[a] - p["base"]) * 100 / p["base"], 1) for a in arms[1:]}
    return {"p95": p, "change_pct": pct, "app_over_control_points": round(pct["app"] - pct["web"], 1),
            "status": res["status"], "reconnects": res["reconnects"], "devices": len(keys)}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    ap.add_argument("--web-only", action="store_true")
    ap.add_argument("--pdf-vs-browse", action="store_true")
    ap.add_argument("--three", action="store_true")
    ap.add_argument("--no-docs", action="store_true")  # diagnosis: the same browsing, no PDFs
    a = ap.parse_args()
    WEB_ONLY[0] = a.web_only
    NO_DOCS[0] = a.no_docs
    PVB[0] = a.pdf_vs_browse
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})  # other labs' phones
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-bka5b-load-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    S.loaders = loaders
    nolinks = a.web_only or a.pdf_vs_browse
    keys = (
        [f"none-{i}" for i in range(10)]
        if nolinks
        else [
            L.link("x", f"dev-bka5b-load-{i:02d}-{uuid.uuid4().hex[:4]}", phone=ph)
            for i, ph in enumerate(p for p in S.clones(L, 4) for _ in range(3))
        ][:10]
    )
    t0 = time.time()
    if a.three:
        R = {"q1543": q3(L, keys, a.secs)}
        d = R["q1543"]["app_over_control_points"]
        R["PASS"], R["PLAN"] = d <= 5, d <= 2
        Path(a.out).write_text(json.dumps(R, indent=1))
        print(json.dumps({"PASS": R["PASS"], "PLAN": R["PLAN"], "points": d, "change_pct": R["q1543"]["change_pct"]}))
        return 0 if R["PASS"] else 1
    R = {"q1543": S.q248(L, keys, a.secs)}
    q = R["q1543"]
    R["seconds"] = round(time.time() - t0)
    if a.pdf_vs_browse:
        R["browse_only_pct"], R["pdf_arm_pct"] = q["all_change_pct"], q["all_web_change_pct"]
        R["pdf_points"] = round(q["all_web_change_pct"] - q["all_change_pct"], 1)
    R["PASS"] = (
        (R["pdf_points"] <= 5)
        if a.pdf_vs_browse
        else q["all_web_change_pct"] <= 15
        if a.web_only
        else q["all_change_pct"] <= 15 and q["all_change_pct"] <= q["all_web_change_pct"] + 5
    )
    R["PLAN"] = q["all_change_pct"] <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    extra = {k: R[k] for k in ("browse_only_pct", "pdf_arm_pct", "pdf_points") if k in R}
    print(json.dumps(extra | {"PASS": R["PASS"], "PLAN": R["PLAN"], "all_change_pct": q["all_change_pct"],
                      "all_web_change_pct": q["all_web_change_pct"], "all_base_p95": q["all_base_p95"],
                      "all_load_p95": q["all_load_p95"], "load_calls": q["load_calls"], "web_calls": q["web_calls"]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
