"""phase-oa2 Q-241 / Q-242 / Q-244 / JRN-656 on a volume copy: every owner-app answer (every level, every page) vs the
website report API for the same person and filters; 5 reports × 4 persons × 10 filter sets.
python tools/lab/oa2_tieout.py --base http://127.0.0.1:8052 --db kkt_oa2_vol --out F.json"""

import argparse
import json
import re
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import INV1, V1, Lab, app_params, undrill, wait

REPORTS = ["FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1"]
PERSONS = ["owner", "admin", "accounts", "partner"]
PAGED = {"FIN-1": ["projects", "towers", "top_due"], "FIN-2": ["days", "series", "receipts", "in_hand", "bounced"],
         "FIN-3": ["debtors", "customers"], "INV-1": ["board.projects", "towers", "rows"], "PRJ-1": ["towers"]}  # fmt: skip
P5_WORD = re.compile(r"\bp5\b|roznamcha|\bcash\b", re.IGNORECASE)
P5_KEY = re.compile(r"p5|cash|roznamcha", re.IGNORECASE)


def sets(opt: dict, partner_pid: str) -> list[dict]:
    """10 filter sets from the company's own lists (the catalog options)."""
    pj = [p["id"] for p in opt["projects"]]
    tw = lambda pid: [t["id"] for t in opt["towers"] if t["project_id"] == pid]
    first = lambda k, n=1: [o["id"] for o in opt[k][:n]]
    return [{}, {"projects": pj[:1]}, {"projects": pj[1:3]}, {"towers": tw(pj[0])[:1]},
            {"projects": [partner_pid], "towers": tw(partner_pid)[:2]}, {"flat_types": first("flat_types")},
            {"floor_bands": first("floor_bands", 2), "facing": first("facing")}, {"customer_type": ["Family"]},
            {"statuses": ["Active", "Completed"], "sales": first("sales")}, {"as_of": "2026-06-30"}]  # fmt: skip


def for_report(code: str, f: dict, i: int, opt: dict) -> dict:
    if code != "FIN-2":
        return f
    g = {k: v for k, v in f.items() if k != "as_of"} | {"from_date": "2026-10-01", "to_date": "2026-10-31"}
    if i == 9:  # the period set: three months, with payment filters
        g |= {
            "from_date": "2026-08-01",
            "modes": [m["id"] for m in opt["modes"]][:2],
            "clearing": [o["id"] for o in opt["clearing"]][:1],
        }
    if i == 8:
        g |= {"received_by": [o["id"] for o in opt["received_by"]][:1], "banks": [o["id"] for o in opt["banks"]][:1]}
    return g


def leaf_diff(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a.keys() | b.keys():
            leaf_diff(a.get(k, "<missing>"), b.get(k, "<missing>"), f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"len {len(a)} vs {len(b)}"))
        for i, (x, y) in enumerate(zip(a, b, strict=False)):
            leaf_diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append((path, f"{str(a)[:60]} vs {str(b)[:60]}"))
    return out


def split(d: dict, path: str):
    a, _, b = path.partition(".")
    return (d.get(a) or {}).get(b) if b else d.get(a)


def head_of(d: dict, paths) -> dict:
    h = {k: v for k, v in d.items() if k not in paths}
    for p in paths:
        a, _, b = p.partition(".")
        if b and isinstance(d.get(a), dict):
            h[a] = {k: v for k, v in d[a].items() if k != b}
    return h


FLAT_WORDS: set = set()  # flat numbers that look like the word (KKT has a villa "P5"): real data, not a P5 hint
ALLOWED_KEYS = {".person.p5"}  # REQ-1154 / JRN-652: the catalog says p5 false for this person


def unflat(s: str) -> str:
    return " ".join(t for t in re.split(r"(\s|·)", s) if t not in FLAT_WORDS)


def scan(x, path="", hits=None, amounts=frozenset()):
    """Q-242: any P5 key, P5 word or a P5 amount anywhere in an answer."""
    hits = [] if hits is None else hits
    if isinstance(x, dict):
        for k, v in x.items():
            if P5_KEY.search(k) and f"{path}.{k}" not in ALLOWED_KEYS:
                hits.append(f"key {path}.{k}")
            scan(v, f"{path}.{k}", hits, amounts)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            scan(v, f"{path}[{i}]", hits, amounts)
    elif isinstance(x, str) and P5_WORD.search(unflat(x)):
        hits.append(f"word {path}: {x[:60]}")
    elif isinstance(x, int) and not isinstance(x, bool) and x in amounts:
        hits.append(f"amount {path}: {x}")
    return hits


class Run:
    def __init__(self, L: Lab, opt: dict):
        self.L, self.opt, self.lock = L, opt, threading.Lock()
        self.R = {"combos": 0, "differences": 0, "diff_samples": [], "calls": 0, "max_page_bytes": 0, "pages_over_100kb": 0,
                  "pages_over_60kb": 0, "matches_website_false": 0, "status_mismatch": [], "q242_hits": [], "inv1_flat": []}  # fmt: skip
        self.answers: dict = {}

    def pages(self, keys, rid, params, level):
        out, cur, n = [], None, 0
        while True:
            q = params + [("level", level)] + ([("cursor", cur)] if cur else [])
            while True:
                st, js, r = self.L.app(keys[n % len(keys)], rid, q)
                js = undrill(js)
                n += 1
                if not wait(r):
                    break
            with self.lock:
                self.R["calls"] += 1
                self.R["max_page_bytes"] = max(self.R["max_page_bytes"], len(r.content))
                self.R["pages_over_100kb"] += len(r.content) > 100_000
                self.R["pages_over_60kb"] += len(r.content) > 60_000
            out.append((st, js, len(r.content)))
            if st != 200 or not js["page"]["next"]:
                return out
            cur = js["page"]["next"]

    def combo(self, who, keys, code, f, amounts):
        st_w, w, _ = self.L.call(
            "POST", f"/api/powerful/{code.split('-')[0].lower()}/{code}", self.L.tok[who], {"filters": f}
        )
        levels = {"FIN-1": ["company", "project", "tower", "flat", "customer"], "FIN-2": ["company", "project", "tower", "flat", "customer"],
                  "FIN-3": ["company", "project", "tower", "flat", "customer"], "INV-1": ["company", "project", "tower", "flat"],
                  "PRJ-1": ["company", "project", "tower"]}[code]  # fmt: skip
        got = {lv: self.pages(keys, code.lower(), app_params(f), lv) for lv in levels}
        diffs, first = [], got["company"][0]
        if st_w != 200 or any(s != 200 for pg in got.values() for s, _, _ in pg):
            ok = st_w in (403, 422) and all(s == st_w for pg in got.values() for s, _, _ in pg)
            with self.lock:
                self.R["combos"] += 1
                if not ok:
                    self.R["status_mismatch"].append(
                        (who, code, f, st_w, sorted({s for pg in got.values() for s, _, _ in pg}))
                    )
            return
        head = head_of(first[1]["data"], PAGED[code])
        rebuilt = dict(head)
        for lv, pg in got.items():
            for _, js, _ in pg:
                diffs += [(f"{lv}:head{p}", m) for p, m in leaf_diff(head_of(js["data"], PAGED[code]), head)]
                diffs += [
                    (f"{lv}:envelope", "matches_website") for _ in [0] if js["matches_website"]["ok"] != w["ties_ok"]
                ]
        for p in PAGED[code]:
            lv = next(lv for lv in levels if p in LEVELS[code][lv])
            rows = [x for _, js, _ in got[lv] for x in split(js["data"], p)]
            a, _, b = p.partition(".")
            rebuilt[a] = {**rebuilt.get(a, {}), b: rows} if b else rows
        diffs += leaf_diff(rebuilt, w)
        with self.lock:
            self.R["combos"] += 1
            self.R["differences"] += len(diffs)
            self.R["diff_samples"] += [(who, code, f, d) for d in diffs[:3]]
            self.R["matches_website_false"] += sum(
                1 for pg in got.values() for _, js, _ in pg if not js["matches_website"]["ok"]
            )
            if who == "accounts":
                for lv, pg in got.items():
                    for _, js, _ in pg:
                        self.R["q242_hits"] += [(code, lv, h) for h in scan(js, amounts=amounts)]
            if code == "INV-1" and not f:
                fl = got["flat"]
                self.R["inv1_flat"].append({"who": who, "pages": len(fl), "max_bytes": max(b for _, _, b in fl),
                                            "rows": sum(len(js["data"]["rows"]) for _, js, _ in fl), "website_rows": len(w["rows"]),
                                            "last_next": fl[-1][1]["page"]["next"]})  # fmt: skip

    def person(self, who, keys, amounts):
        st, cat, _ = self.L.call("GET", V1 + "/catalog", keys[0])  # each person's filters come from their own lists
        self.R["sets"][who] = [
            for_report(c, f, i, cat["options"]) for c in REPORTS for i, f in enumerate(sets(cat["options"], self.pid))
        ]
        for code in REPORTS:
            for i, f in enumerate(sets(cat["options"], self.pid)):
                self.combo(who, keys, code, for_report(code, f, i, cat["options"]), amounts)


def main():
    global REPORTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reports", default=",".join(REPORTS), help="a subset, so a long run can resume per report")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)  # before any app import (Lab binds it too)
    L = Lab(a.base, a.db)
    global LEVELS
    REPORTS = a.reports.split(",")
    from services.owner_app_reports import LEVELS

    L.people()
    L.tick("accounts", add=("reports.project_statement.view", INV1))  # so every person opens all 5 reports
    keys = {w: [L.link(w, f"dev-tie-{w}-{i}") for i in range(3)] for w in PERSONS}
    st, cat, _ = L.call("GET", V1 + "/catalog", keys["owner"][0])
    st2, cat_acc, _ = L.call("GET", V1 + "/catalog", keys["accounts"][0])
    pid = L.user("partner")["project_scope"][0]
    run = Run(L, cat["options"])
    run.pid, run.R["sets"] = pid, {}
    FLAT_WORDS.update(
        f["flat_number"]
        for f in L.db.flats.find({"company_id": L.home}, {"flat_number": 1})
        if P5_WORD.fullmatch(f["flat_number"] or "")
    )
    run.R["flat_numbers_set_aside"] = sorted(FLAT_WORDS)
    w1 = L.web("owner", "FIN-1", {})
    w2 = L.web("owner", "FIN-2", {"from_date": "2026-08-01", "to_date": "2026-10-31"})
    amounts = frozenset(v for v in [w1["totals"].get("p5"), w2["totals"].get("cash")] + [t.get("p5") for t in w1["towers"]]
                        if isinstance(v, int) and v > 100000)  # fmt: skip
    run.R["q242_hits"] += [("catalog", "", h) for h in scan(cat_acc, amounts=amounts)]
    run.R["catalog_accounts_p5"] = cat_acc["person"]["p5"]
    ts = [threading.Thread(target=run.person, args=(w, keys[w], amounts)) for w in PERSONS]
    [t.start() for t in ts]
    [t.join() for t in ts]
    R = run.R
    own, acc = L.web("owner", "FIN-1", {}), L.app(keys["accounts"][0], "fin-1", [("level", "tower")])[1]["data"]
    R["control_diffs_owner_web_vs_accounts_app"] = len(
        leaf_diff(head_of(acc, PAGED["FIN-1"]), head_of(own, PAGED["FIN-1"]))
    )
    R["PASS"] = (R["control_diffs_owner_web_vs_accounts_app"] > 0 and R["combos"] == 40 * len(REPORTS) and R["differences"] == 0
                 and not R["status_mismatch"] and not R["q242_hits"]
                 and R["pages_over_100kb"] == 0 and R["matches_website_false"] == 0 and R["catalog_accounts_p5"] is False
                 and all(x["rows"] == x["website_rows"] and x["last_next"] is None and x["max_bytes"] <= 100_000 for x in R["inv1_flat"]))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("diff_samples", "sets")}, default=str)[:3000])
    print("diff samples:", R["diff_samples"][:10])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
