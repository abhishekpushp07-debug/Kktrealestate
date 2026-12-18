"""phase-oahl REQ-1421/1422 on a scratch copy (fresh server = cold caches): the catalog headline of the 10 live
reports × 2 persons (P5 Owner, Account-only) — null while cold, then equal to the report's own figure once that
report was opened; catalog calls write no History row and build nothing; the Account-only catalog has no P5;
catalog p50/p95 (100 calls a person). Also runs on a tree without headlines (the speed baseline).
python tools/lab/oahl_check.py --base URL --db DB --out F.json"""

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_tieout as T
from oa2_common import V1, Lab, app_params, wait


def get(L, key, path, params=None):
    while True:
        st, js, r = L.call("GET", path, key, params=params)
        if not wait(r):
            return st, js, r


def dig(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    L = Lab(a.base, a.db)
    L.people(("owner", "accounts"))
    L.db.owner_app_links.update_many({"device_id": {"$regex": "^dev-oahl-"}}, {"$set": {"status": "unlinked"}})
    keys = {w: L.link(w, f"dev-oahl-{w}") for w in ("owner", "accounts")}
    R = {"cold_not_null": [], "warm_mismatch": [], "warm_null": [], "history_rows_by_catalog": 0, "p5_hits": [],
         "speed_ms": {}, "headlines": {}}  # fmt: skip
    hist = lambda: L.db.audit_logs.count_documents({"entity_type": "owner_app_link"})  # noqa: E731 — owner-app History
    for who, key in keys.items():
        h0 = hist()
        st, cat, _ = get(L, key, V1 + "/catalog")
        R["cold_not_null"] += [(who, r["code"], r.get("headline")) for r in cat["reports"] if r.get("headline")]
        R["history_rows_by_catalog"] += hist() - h0
        if who == "accounts":
            R["p5_hits"] += T.scan(cat)
        for r in cat["reports"]:
            st, js, _ = get(L, key, f"{V1}/reports/{r['id']}", app_params({}, level=r["levels"][0]))
            assert st == 200, (who, r["code"], st)
            R.setdefault("_answers", {})[(who, r["code"])] = js["data"]
        h1 = hist()
        st, cat2, _ = get(L, key, V1 + "/catalog")
        R["history_rows_by_catalog"] += hist() - h1
        if who == "accounts":
            R["p5_hits"] += T.scan(cat2)
        for r in cat2["reports"]:
            hl, data = r.get("headline"), R["_answers"][(who, r["code"])]
            R["headlines"][f"{who} {r['code']}"] = hl
            if "headline" not in r:
                continue  # the baseline tree has no headlines
            if r["code"] == "HISTORY":
                if hl is not None:
                    R["warm_mismatch"].append((who, "HISTORY", hl))
            elif hl is None:
                R["warm_null"].append((who, r["code"]))
            elif dig(data, hl["key"]) != hl["value"]:
                R["warm_mismatch"].append((who, r["code"], hl, dig(data, hl["key"])))
        ts = []
        for _ in range(100):
            t0 = time.perf_counter()
            get(L, key, V1 + "/catalog")
            ts.append((time.perf_counter() - t0) * 1000)
        ts.sort()
        R["speed_ms"][who] = {"p50": round(statistics.median(ts), 1), "p95": round(ts[94], 1)}
        R["reports"] = len(cat2["reports"])
    R.pop("_answers")
    has = any("headline" in r for r in cat2["reports"])
    R["tree_has_headlines"] = has
    R["PASS"] = (not R["cold_not_null"] and not R["warm_mismatch"] and not R["warm_null"] and not R["p5_hits"]
                 and R["history_rows_by_catalog"] == 0) if has else None  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps(R, default=str)[:2500])
    return 0 if R["PASS"] in (True, None) else 1


if __name__ == "__main__":
    sys.exit(main())
