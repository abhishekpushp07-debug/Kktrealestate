"""phase-oa2 Q-243 (owner-app report speed, cold and warm, vs the website report's own p95) and Q-248 (website p95 while 20
devices each read reports at 60 calls a minute), on a volume copy behind --base.
python tools/lab/oa2_speed.py --base http://127.0.0.1:8052 --db kkt_oa2_vol --out F.json"""

import argparse
import json
import random
import sys
import threading
import time
import uuid
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import BY, V1, Lab, app_params, wait  # noqa: E402
from r3_speed_ab import screens  # noqa: E402

REPORTS = ["FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1"]


def p95(xs):
    s = sorted(xs)
    return round(s[max(0, int(len(s) * 0.95 + 0.5) - 1)], 1) if s else None


def timed(fn):
    t = time.perf_counter()
    r = fn()
    return (time.perf_counter() - t) * 1000, r


def q243(L, keys):
    out, d0 = {}, date(2025, 6, 1)
    for code in REPORTS:
        web, app, warm, k = [], [], [], iter(keys * 100)
        for i in range(40):  # interleaved: even dates on the website, odd dates in the app; each date is a fresh build
            day = (d0 + timedelta(days=i + 40 * REPORTS.index(code))).isoformat()
            f = {"from_date": day, "to_date": "2026-11-30"} if code == "FIN-2" else {"as_of": day}
            if i % 2 == 0:
                web.append(timed(lambda f=f, c=code: L.web("owner", c, f))[0])
            else:
                while True:
                    ms, (st, _, r) = timed(lambda f=f, c=code, k=k: L.app(next(k), c.lower(), app_params(f)))
                    if not wait(r):
                        break
                assert st == 200, (code, st, r.text[:200])
                app.append(ms)
        for _ in range(21):
            while True:
                ms, (st, _, r) = timed(lambda c=code, k=k: L.app(next(k), c.lower()))
                if not wait(r):
                    break
            warm.append(ms)
        out[code] = {"website_cold_p95": p95(web), "app_cold_p95": p95(app), "app_warm_p95": p95(warm[1:]),
                     "cold_ok": p95(app) <= p95(web) + 100, "warm_ok": p95(warm[1:]) <= 50, "n": [len(web), len(app), len(warm) - 1]}  # fmt: skip
        print("Q-243", code, out[code], flush=True)
    return out


def loaders(L, keys, stop, stats, kind="app"):
    sets = [
        {},
        {"projects": [p["id"] for p in L.opt["projects"][:1]]},
        {"towers": [t["id"] for t in L.opt["towers"][:2]]},
    ]

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        nxt = time.monotonic()
        while not stop.is_set():
            code = rnd.choice(REPORTS)
            f = rnd.choice(sets) | ({"from_date": "2026-10-01", "to_date": "2026-10-31"} if code == "FIN-2" else {})
            lv = rnd.choice(["company", "tower"])
            if kind == "app":
                r = s.get(
                    L.B + f"{V1}/reports/{code.lower()}",
                    params=app_params(f, level=lv),
                    headers={"Authorization": "Bearer " + key},
                    timeout=120,
                )
            else:  # control: the same reads as 20 website users of the same reports
                r = s.post(
                    L.B + f"/api/powerful/{code.split('-')[0].lower()}/{code}",
                    json={"filters": f},
                    headers={"Authorization": "Bearer " + L.tok["admin"], **BY},
                    timeout=120,
                )
            stats[r.status_code] = stats.get(r.status_code, 0) + 1
            nxt += 1.0  # 60 calls a minute per device
            time.sleep(max(0, nxt - time.monotonic()))

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


def q248(L, keys, secs):
    h = {"Authorization": "Bearer " + L.tok["admin"]}
    scr = {k: v for k, v in screens(L.B, h).items() if not v[0].startswith("POST")}
    c = requests.Session()
    res = {
        "base": {k: [] for k in scr},
        "load": {k: [] for k in scr},
        "web": {k: [] for k in scr},
        "load_status": {},
        "web_status": {},
        "reconnects": 0,
    }

    def measure(arm):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            for name, (path, params) in scr.items():
                while True:  # r1: an idle keep-alive the server closed (> 5 s between arms) is re-dialled, not timed
                    try:
                        ms, r = timed(
                            lambda path=path, params=params: c.get(L.B + path, params=params, headers=h, timeout=120)
                        )
                        break
                    except requests.ConnectionError:
                        res["reconnects"] += 1
                assert r.status_code == 200, (name, r.status_code)
                res[arm][name].append(ms)

    stop = (
        threading.Event()
    )  # warm-up: every report / filter set / level built once (steady state, as on a working day)
    ts = loaders(L, keys, stop, res["load_status"])
    [t.start() for t in ts]
    time.sleep(30)
    stop.set()
    [t.join() for t in ts]
    for rnd in range(2):  # base, app load, website load (control), interleaved twice
        measure("base")
        for arm, kind in (("load", "app"), ("web", "web")):
            stop = threading.Event()
            ts = loaders(L, keys, stop, res[f"{arm}_status" if arm == "web" else "load_status"], kind)
            [t.start() for t in ts]
            time.sleep(3)
            measure(arm)
            stop.set()
            [t.join() for t in ts]
        print("Q-248 round", rnd + 1, "done", res["load_status"], res["web_status"], flush=True)
    table = {}
    for name in scr:
        b, lo, we = p95(res["base"][name]), p95(res["load"][name]), p95(res["web"][name])
        table[name] = {
            "base_p95": b,
            "app_load_p95": lo,
            "change_pct": round((lo - b) * 100 / b, 1),
            "web_load_p95": we,
            "web_change_pct": round((we - b) * 100 / b, 1),
            "n": [len(res["base"][name]), len(res["load"][name])],
        }
    allb = p95([x for v in res["base"].values() for x in v])
    alll = p95([x for v in res["load"].values() for x in v])
    allw = p95([x for v in res["web"].values() for x in v])
    return {"screens": table, "all_base_p95": allb, "all_load_p95": alll, "all_change_pct": round((alll - allb) * 100 / allb, 1),
            "all_web_load_p95": allw, "all_web_change_pct": round((allw - allb) * 100 / allb, 1),
            "load_calls": res["load_status"], "web_calls": res["web_status"], "devices": len(keys), "reconnects": res["reconnects"]}  # fmt: skip


def clones(L, n):
    """Lab copy only: n more Super Admin people (copies of admin@kkt.in) so 20 devices can link (3 per person)."""
    adm = L.db.users.find_one({"email": "admin@kkt.in"}, {"_id": 0})
    out = []
    for i in range(n):
        u = {
            **adm,
            "id": str(uuid.uuid4()),
            "email": f"oa2load{i}@kkt.in",
            "name": f"Load person {i}",
            "pin_phone": f"90000001{i:02d}",
        }
        L.db.users.delete_many({"email": u["email"]})
        L.db.users.insert_one(dict(u))
        L.pin_login(u, f"90000001{i:02d}")
        out.append(f"90000001{i:02d}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    keys = [L.link("owner", f"dev-speed-owner-{i}") for i in range(3)]
    L.opt = L.call("GET", V1 + "/catalog", keys[0])[1]["options"]
    R = {"q243": q243(L, keys)}
    load_keys = [
        L.link("x", f"dev-load-{i:02d}", phone=ph) for i, ph in enumerate(p for p in clones(L, 7) for _ in range(3))
    ][:20]
    R["q248"] = q248(L, load_keys, a.secs)
    R["PASS_q243"] = all(v["cold_ok"] and v["warm_ok"] for v in R["q243"].values())
    R["PASS_q248"] = R["q248"]["all_change_pct"] <= 15 and set(R["q248"]["load_calls"]) == {200}
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps(R["q248"], indent=1))
    return 0 if R["PASS_q243"] and R["PASS_q248"] else 1


if __name__ == "__main__":
    sys.exit(main())
