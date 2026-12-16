"""phase-oadr Q-322 / JRN-820: the oa3a_speed Q-252 variant — website p95 while 20 phones read all 10 live reports and
drill their figures (about half of the calls are drill calls, 60 calls a minute per phone), ≤ +15 %. 1 trial.
python tools/lab/oadr_speed.py --base URL --db DB --out F.json [--secs 60]"""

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
from oa2_common import V1, Lab, app_params
from oadr_tieout import tokens

DRILL = ["FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1", "CUS-1", "SAL-1"]
CALLS = {"report": 0, "drill": 0}
SLOW: dict = {}  # 429s by call kind + message (which gate said no)


def loaders(L, keys, stop, stats, kind="app"):
    if kind != "app":
        return A.loaders(L, keys, stop, stats, kind)  # the control arm: 20 website users of the same reports
    pj, tw = [p["id"] for p in L.opt["projects"][:1]], [t["id"] for t in L.opt["towers"][:2]]

    def one(key, seed):
        rnd, s, toks = random.Random(seed), requests.Session(), []
        nxt = time.monotonic()
        while not stop.is_set():
            if toks and rnd.random() < 0.5:  # tap a figure of the last drillable answer
                code, tok = rnd.choice(toks)
                r = s.get(L.B + f"{V1}/reports/{code.lower()}/drill", params={"d": tok},
                          headers={"Authorization": "Bearer " + key}, timeout=120)  # fmt: skip
                CALLS["drill"] += 1
            else:
                code = rnd.choice(A.OA2 + A.NEW)
                f = {} if code in ("CASH-DAY", "HISTORY") else rnd.choice([{}, {"projects": pj}, {"towers": tw}])
                f2 = f | ({"from_date": "2026-10-01", "to_date": "2026-10-31"} if code == "FIN-2" else {})
                lv = rnd.choice(["company", "tower"] if code != "CASH-DAY" else ["company"])
                r = s.get(L.B + f"{V1}/reports/{code.lower()}", params=app_params(f2, level=lv),
                          headers={"Authorization": "Bearer " + key}, timeout=120)  # fmt: skip
                CALLS["report"] += 1
                if r.status_code == 200 and code in DRILL:
                    toks = [(code, t) for t in tokens(r.json()["data"])]
            stats[r.status_code] = stats.get(r.status_code, 0) + 1
            if r.status_code == 429:
                k = f"{'drill' if '/drill' in r.url else 'report'}: {r.json().get('detail')}"
                SLOW[k] = SLOW.get(k, 0) + 1
            nxt += 1.0
            time.sleep(max(0, nxt - time.monotonic()))

    return [threading.Thread(target=one, args=(k, i), daemon=True) for i, k in enumerate(keys)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--secs", type=int, default=60)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "admin"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^dev-(speeddr|loaddr)-"}}, {"$set": {"status": "unlinked"}}
    )
    keys = [L.link("owner", f"dev-speeddr-owner-{i}") for i in range(1)]
    L.opt = L.call("GET", V1 + "/catalog", keys[0])[1]["options"]
    S.loaders = loaders
    load_keys = [
        L.link("x", f"dev-loaddr-{i:02d}", phone=ph) for i, ph in enumerate(p for p in S.clones(L, 7) for _ in range(3))
    ][:20]
    R = {"q252": S.q248(L, load_keys, a.secs), "calls": dict(CALLS), "slow_down_by": dict(SLOW)}
    q = R["q252"]
    R["drill_share"] = round(CALLS["drill"] / max(1, sum(CALLS.values())), 3)
    R["PASS"] = q["all_change_pct"] <= 15 and set(q["load_calls"]) == {200} and R["drill_share"] >= 0.3
    R["PLAN_le_10pct"] = q["all_change_pct"] <= 10
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({k: v for k, v in R.items() if k != "q252"} | {"all_change_pct": q["all_change_pct"],
                                                                    "load_calls": q["load_calls"]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
