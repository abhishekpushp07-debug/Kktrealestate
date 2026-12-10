"""phase-oa3a speed (volume copy): Q-243 cold/warm p95 for the 5 new reports vs their website call, and Q-252 (website p95
while 20 phones read all 10 live reports at 60 calls a minute, ≤ +15 %). Reuses oa2_speed; only the report list, filters and
website calls differ. python tools/lab/oa3a_speed.py --base URL --db DB --out F.json"""

import argparse
import json
import random
import sys
import threading
import time
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_speed as S
from oa2_common import BY, V1, Lab, app_params, wait

NEW = ["CUS-1", "SAL-1", "UNI-BOOK", "CASH-DAY", "HISTORY"]
OA2 = list(S.REPORTS)


def cold(code: str, day: str) -> dict:
    if code == "CASH-DAY":
        return {"date_from": day, "date_to": day}
    if code == "HISTORY":
        return {"date_from": day, "date_to": "2026-11-30"}
    return {"as_of": day}


def web_req(base, tok, code, f, s=requests):
    h = {"Authorization": "Bearer " + tok, **BY}
    if code == "UNI-BOOK":
        return s.post(base + "/api/universal/run", json={"filters": f}, headers=h, timeout=120)
    if code == "CASH-DAY":
        q = {
            "date_from": f.get("date_from", date.today().isoformat()),
            "date_to": f.get("date_to", date.today().isoformat()),
        }
        return s.get(base + "/api/roznamcha/range", params=q, headers=h, timeout=120)
    if code == "HISTORY":
        return s.get(base + "/api/history", params={"limit": 100, **f}, headers=h, timeout=120)
    if code == "FIN-2" and not f.get("from_date"):
        f = f | {"from_date": "2026-10-01", "to_date": "2026-10-31"}
    return s.post(
        base + f"/api/powerful/{code.split('-')[0].lower()}/{code}", json={"filters": f}, headers=h, timeout=120
    )


def q243(L, keys, codes, dates):
    out, d0 = {}, date(2025, 6, 1)
    for code in codes:
        web, app, warm, k = [], [], [], iter(keys * 100)
        for i in range(
            dates
        ):  # interleaved: even dates on the website, odd dates in the app; each date is a fresh build
            f = cold(code, (d0 + timedelta(days=i + 40 * NEW.index(code))).isoformat())
            if i % 2 == 0:
                ms, r = S.timed(lambda f=f, c=code: web_req(L.B, L.tok["owner"], c, f))
                assert r.status_code == 200, (code, r.status_code, r.text[:200])
                web.append(ms)
                continue
            while True:
                ms, (st, _, r) = S.timed(lambda f=f, k=k, c=code: L.app(next(k), c.lower(), app_params(f)))
                if not wait(r):
                    break
            assert st == 200, (code, st, r.text[:200])
            app.append(ms)
        for _ in range(21):
            while True:
                ms, (st, _, r) = S.timed(lambda k=k, c=code: L.app(next(k), c.lower()))
                if not wait(r):
                    break
            warm.append(ms)
        out[code] = {"website_cold_p95": S.p95(web), "app_cold_p95": S.p95(app), "app_warm_p95": S.p95(warm[1:]),
                     "cold_ok": S.p95(app) <= S.p95(web) + 100, "warm_ok": S.p95(warm[1:]) <= 50,
                     "n": [len(web), len(app), len(warm) - 1]}  # fmt: skip
        print("Q-243", code, out[code], flush=True)
    return out


def loaders(L, keys, stop, stats, kind="app"):
    pj, tw = [p["id"] for p in L.opt["projects"][:1]], [t["id"] for t in L.opt["towers"][:2]]
    sets = {c: [{}] for c in ("CASH-DAY", "HISTORY")}

    def one(key, seed):
        rnd, s = random.Random(seed), requests.Session()
        nxt = time.monotonic()
        while not stop.is_set():
            code = rnd.choice(OA2 + NEW)
            f = rnd.choice(sets.get(code, [{}, {"projects": pj}, {"towers": tw}]))
            if kind == "app":
                f2 = f | ({"from_date": "2026-10-01", "to_date": "2026-10-31"} if code == "FIN-2" else {})
                lv = rnd.choice(["company", "tower"] if code != "CASH-DAY" else ["company"])
                r = s.get(L.B + f"{V1}/reports/{code.lower()}", params=app_params(f2, level=lv),
                          headers={"Authorization": "Bearer " + key}, timeout=120)  # fmt: skip
            else:  # control: the same reads as 20 website users of the same reports
                r = web_req(L.B, L.tok["admin"], code, f, s)
            stats[r.status_code] = stats.get(r.status_code, 0) + 1
            nxt += 1.0
            time.sleep(max(0, nxt - time.monotonic()))

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    ap.add_argument("--reports", default=",".join(NEW), help="Q-243 for these reports ('' = none)")
    ap.add_argument("--dates", type=int, default=40, help="cold dates per report (half website, half app)")
    ap.add_argument("--load", action="store_true", help="also run Q-252 (20 phones, all 10 reports)")
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    keys = [L.link("owner", f"dev-speed3a-owner-{i}") for i in range(3)]
    L.opt = L.call("GET", V1 + "/catalog", keys[0])[1]["options"]
    codes = [c for c in a.reports.split(",") if c]
    R = {"q243": q243(L, keys, codes, a.dates)}
    R["PASS_q243"] = all(v["cold_ok"] and v["warm_ok"] for v in R["q243"].values())
    if not a.load:
        Path(a.out).write_text(json.dumps(R, indent=1))
        print(json.dumps(R))
        return 0 if R["PASS_q243"] else 1
    S.loaders = loaders  # Q-252: the 20-phone mix now reads all 10 live reports
    load_keys = [
        L.link("x", f"dev-load3a-{i:02d}", phone=ph) for i, ph in enumerate(p for p in S.clones(L, 7) for _ in range(3))
    ][:20]
    R["q252"] = S.q248(L, load_keys, a.secs)
    R["PASS_q252"] = R["q252"]["all_change_pct"] <= 15 and set(R["q252"]["load_calls"]) == {200}
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(
        json.dumps({k: v for k, v in R.items() if k != "q252"} | {"q252_all_change_pct": R["q252"]["all_change_pct"]})
    )
    return 0 if R["PASS_q243"] and R["PASS_q252"] else 1


if __name__ == "__main__":
    sys.exit(main())
