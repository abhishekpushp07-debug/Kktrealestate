"""phase-oa3a JRN-781/782 on a volume copy: every owner-app answer (every level, every page) of SAL-1, UNI-BOOK, CASH-DAY
and HISTORY vs the website's own API for the same person and filters (4 persons × their filter sets).
python tools/lab/oa3a_tieout.py --base http://127.0.0.1:8052 --db kkt_oa3a_vol --out F.json"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_tieout as T
from oa2_common import INV1, V1, Lab, app_params

REPORTS = ["SAL-1", "UNI-BOOK", "CASH-DAY", "HISTORY"]
VOLATILE = {"ms"}  # the universal run's own build time in ms: not a figure


def sets(code: str, o: dict, pid: str) -> list[dict]:
    pj, first = [p["id"] for p in o["projects"]], lambda k, n=1: [x["id"] for x in o.get(k, [])[:n]]
    tw = [t["id"] for t in o["towers"] if t["project_id"] == pj[0]][:1]
    if code == "SAL-1":
        return T.sets(o, pid)
    if code == "UNI-BOOK":
        return [{}, {"projects": pj[:1]}, {"projects": pj[1:3]}, {"towers": tw}, {"projects": [pid]},
                {"customer_type": ["Family"]}, {"plans": first("plans")}, {"methods": first("methods", 2)},
                {"as_of": "2026-06-30"}, {"receipt_from": "2026-08-01", "receipt_to": "2026-10-31"}]  # fmt: skip
    if code == "CASH-DAY":
        return [
            {},
            {"date_from": "2026-11-01", "date_to": "2026-11-30"},
            {"date_from": "2026-12-01", "date_to": "2026-12-09"},
            {"date_from": "2026-09-01", "date_to": "2026-11-30"},
            {"date_from": "2026-10-15", "date_to": "2026-10-15"},
            {"date_from": "2026-01-01", "date_to": "2026-12-09"},
        ]  # fmt: skip  (the last: > 92 days → 422 on both)
    return [{}, {"people": first("people", 2)}, {"modules": first("modules", 2)}, {"kinds": first("kinds")},
            {"projects": pj[:1]}, {"towers": tw}, {"date_from": "2026-11-01", "date_to": "2026-11-30"},
            {"modules": first("modules"), "date_from": "2026-10-01", "date_to": "2026-12-09"}]  # fmt: skip


def website(L: Lab, who: str, code: str, f: dict):
    t = L.tok[who]
    if code == "SAL-1":
        st, js, _ = L.call("POST", "/api/powerful/sal/SAL-1", t, {"filters": f})
        return st, {k: v for k, v in js.items() if k != "items"} if st == 200 else js
    if code == "UNI-BOOK":
        return L.call("POST", "/api/universal/run", t, {"filters": f})[:2]
    if code == "CASH-DAY":
        today = L.call("GET", V1 + "/health", None)[1]["server_time"][:10]
        q = f"date_from={f.get('date_from', today)}&date_to={f.get('date_to', today)}"
        return L.call("GET", f"/api/roznamcha/range?{q}", t)[:2]
    q = {k: ",".join(v) for k, v in f.items() if k in ("people", "modules", "kinds")}
    q |= {"project_id": f["projects"][0]} if f.get("projects") else {}
    q |= {"tower_id": f["towers"][0]} if f.get("towers") else {}
    q |= {k: f[k] for k in ("date_from", "date_to") if k in f}
    qs = "&".join(f"{k}={v}" for k, v in q.items())
    return L.call("GET", f"/api/history?limit=100&{qs}", t)[:2]


def drop(d, keys=VOLATILE):
    return {k: v for k, v in d.items() if k not in keys} if isinstance(d, dict) else d


class Run(T.Run):
    def combo(self, who, keys, code, f, amounts):
        st_w, w = website(self.L, who, code, f)
        levels = list(T.LEVELS[code])
        got = {lv: self.pages(keys, code.lower(), app_params(f), lv) for lv in levels}
        statuses = sorted({s for pg in got.values() for s, _, _ in pg})
        with self.lock:
            self.R["combos"] += 1
        if st_w != 200 or statuses != [200]:
            ok = st_w in (403, 422) and statuses == [st_w]
            self.R["by_status"].setdefault(f"{code} web {st_w} app {statuses}", 0)
            self.R["by_status"][f"{code} web {st_w} app {statuses}"] += 1
            if not ok:
                self.R["status_mismatch"].append((who, code, f, st_w, statuses))
            return
        paged = [p for lv in T.LEVELS[code].values() for p in lv]
        diffs = []
        for p in dict.fromkeys(paged):
            lv = next(lv for lv in levels if p in T.LEVELS[code][lv])
            rows = [x for _, js, _ in got[lv] for x in (_get(js["data"], p) or [])]
            if rows != (_get(w, p) or []):
                diffs.append((f"{lv}:{p}", f"{len(rows)} rows vs {len(_get(w, p) or [])}"))
        for lv, pg in got.items():
            for _, js, _ in pg:
                diffs += [
                    (f"{lv}:head{x}", m) for x, m in T.leaf_diff(_heads(code, drop(js["data"])), _heads(code, drop(w)))
                ]
        with self.lock:
            self.R["differences"] += len(diffs)
            self.R["diff_samples"] += [(who, code, f, d) for d in diffs[:3]]
            self.R["by_status"][f"{code} 200"] = self.R["by_status"].get(f"{code} 200", 0) + 1
            if who == "accounts":
                for pg in got.values():
                    for _, js, _ in pg:
                        self.R["q242_hits"] += [(code, h) for h in T.scan(js, amounts=amounts)]

    def person(self, who, keys, amounts):
        _, cat, _ = self.L.call("GET", V1 + "/catalog", keys[0])
        self.R["catalog"][who] = sorted(r["code"] for r in cat["reports"] if r["code"] in REPORTS)
        for code in REPORTS:
            for f in sets(code, cat["options"], self.pid):
                self.combo(who, keys, code, f, amounts)


def _get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _heads(code, d):
    from services.owner_app_reports import _head

    return _head(code, d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    from services.owner_app_reports import LEVELS

    T.LEVELS = LEVELS
    L.people()
    L.tick("accounts", add=("reports.project_statement.view", INV1))
    keys = {w: [L.link(w, f"dev-oa3a-{w}-{i}") for i in range(2)] for w in T.PERSONS}
    run = Run(L, {})
    run.pid, run.R["catalog"], run.R["by_status"] = L.user("partner")["project_scope"][0], {}, {}
    w1 = L.web("owner", "FIN-1", {})
    amounts = frozenset(
        v for v in [w1["totals"].get("p5")] + [t.get("p5") for t in w1["towers"]] if isinstance(v, int) and v > 100000
    )
    for who in T.PERSONS:  # one person at a time: HISTORY must not see another thread's "viewed" rows mid-combo
        run.person(who, keys[who], amounts)
    R = run.R
    R["PASS"] = R["differences"] == 0 and not R["status_mismatch"] and not R["q242_hits"] and R["pages_over_100kb"] == 0
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("diff_samples",)}, default=str)[:3000])
    print("diff samples:", R["diff_samples"][:12])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
