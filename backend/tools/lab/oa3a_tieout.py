"""phase-oa3a JRN-781/782 on a volume copy: every owner-app answer (every level, every page) of CUS-1, SAL-1, UNI-BOOK,
CASH-DAY and HISTORY vs the website's own API for the same person and filters (4 persons × their filter sets).
python tools/lab/oa3a_tieout.py --base http://127.0.0.1:8052 --db kkt_oa3a_vol --out F.json"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_tieout as T
from oa2_common import INV1, V1, Lab, app_params, undrill

REPORTS = ["CUS-1", "SAL-1", "UNI-BOOK", "CASH-DAY", "HISTORY"]
VOLATILE = {"ms", "next_cursor"}  # universal build time; history page cursor (the rows are compared): not figures


def sets(code: str, o: dict, pid: str) -> list[dict]:
    pj, first = [p["id"] for p in o["projects"]], lambda k, n=1: [x["id"] for x in o.get(k, [])[:n]]
    tw = [t["id"] for t in o["towers"] if t["project_id"] == pj[0]][:1]
    if code == "SAL-1":
        return T.sets(o, pid)
    if code == "CUS-1":  # + live and cancelled bookings together (A2X: a cancelled booking that kept money)
        return T.sets(o, pid) + [
            {"statuses": [s["id"] for s in o.get("statuses", []) if s["id"] in ("Active", "Cancelled")]}
        ]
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
    if code in ("CUS-1", "SAL-1"):
        st, js, _ = L.call("POST", f"/api/powerful/{code[:3].lower()}/{code}", t, {"filters": f})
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
    st, js = L.call("GET", f"/api/history?limit=100&{qs}", t)[:2]
    if st == 200 and js.get("next_cursor"):  # REQ-1335: the app's pages must run on into the website's 2nd page
        st2, js2 = L.call("GET", f"/api/history?limit=100&{qs}&cursor={js['next_cursor']}", t)[:2]
        js = {**js2, "items": js["items"] + js2["items"]} if st2 == 200 else js
    return st, js


def drop(d, keys=VOLATILE):
    return {k: v for k, v in d.items() if k not in keys} if isinstance(d, dict) else d


class Run(T.Run):
    def pages(self, keys, rid, params, level):
        """HISTORY: follow the app's cursor through 2 website pages, then stop (the full history can be huge)."""
        if rid != "history":
            return super().pages(keys, rid, params, level)
        from services.owner_app_reports import cursor_offset

        out, cur, webs = [], None, 0
        while True:
            q = params + [("level", level)] + ([("cursor", cur)] if cur else [])
            st, js, r = self.L.app(keys[0], rid, q)
            js = undrill(js)
            with self.lock:
                self.R["calls"] += 1
                self.R["max_page_bytes"] = max(self.R["max_page_bytes"], len(r.content))
                self.R["pages_over_100kb"] += len(r.content) > 100_000
            out.append((st, js, len(r.content)))
            if st != 200 or not js["page"]["next"]:
                return out
            cur = js["page"]["next"]
            webs += cursor_offset(cur, level)[1] is not None and cursor_offset(cur, level)[0] == 0
            if webs == 2:
                return out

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
            for f in sets(code, cat["options"], self.pid)[SETS]:
                self.combo(who, keys, code, f, amounts)


def _get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _heads(code, d):
    from services.owner_app_reports import _head

    return _head(code, d)


SETS = slice(None)


def main():
    global REPORTS, SETS
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reports", default=",".join(REPORTS), help="a subset, so a long run can resume per report")
    ap.add_argument(
        "--persons", default=",".join(T.PERSONS), help="a subset (one person per run survives pod restarts)"
    )
    ap.add_argument("--sets", default=":", help="a slice of the filter sets, e.g. 0:2 (short runs)")
    a = ap.parse_args()
    ap_sets = [int(x) if x else None for x in a.sets.split(":")]
    REPORTS, persons, SETS = a.reports.split(","), a.persons.split(","), slice(*ap_sets)
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    from services.owner_app_reports import LEVELS

    T.LEVELS = LEVELS
    L.people()
    T.FLAT_WORDS.update(  # the villa "P5" is a flat number (real data), not a P5 hint: set aside as in oa2_tieout
        f["flat_number"]
        for f in L.db.flats.find({"company_id": L.home}, {"flat_number": 1})
        if T.P5_WORD.fullmatch(f["flat_number"] or "")
    )
    L.tick("accounts", add=("reports.project_statement.view", INV1))
    keys = {
        w: [L.link(w, f"dev-oa3a-{w}-{i}") for i in range(3)] for w in persons
    }  # 3 devices (the most a person may link): fewer 429 waits
    run = Run(L, {})
    run.pid, run.R["catalog"], run.R["by_status"] = L.user("partner")["project_scope"][0], {}, {}
    w1 = L.web("owner", "FIN-1", {})
    amounts = frozenset(
        v for v in [w1["totals"].get("p5")] + [t.get("p5") for t in w1["towers"]] if isinstance(v, int) and v > 100000
    )
    for who in persons:  # one person at a time: HISTORY must not see another thread's "viewed" rows mid-combo
        run.person(who, keys[who], amounts)
    R = run.R
    R["PASS"] = R["differences"] == 0 and not R["status_mismatch"] and not R["q242_hits"] and R["pages_over_100kb"] == 0
    for ks in keys.values():  # unlink the lab phones so the next short run on the same copy can link again
        for k in ks:
            L.call("POST", V1 + "/unlink", k)
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("diff_samples",)}, default=str)[:3000])
    print("diff samples:", R["diff_samples"][:12])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
