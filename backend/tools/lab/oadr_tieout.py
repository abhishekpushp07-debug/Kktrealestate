"""phase-oadr Q-321 / JRN-818 / JRN-819 on a scratch copy: every drill token of the 7 drillable reports (every level,
every page, the head figures and the rows) → the app's drill pages vs the website's POST /api/powerful/…/drill for the
same person, figure and filters (owner = P5, accounts = Account-only). Then the refusals: a borrowed token (the Owner's,
from the Account-only phone), another report's, another company's, a changed one and an expired one.
python tools/lab/oadr_tieout.py --base http://127.0.0.1:8061 --db kkt_oadr_lab --out F.json [--reports FIN-1,INV-1]"""

import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oa2_tieout as T
from oa2_common import INV1, V1, Lab, app_params, wait

REPORTS = ["FIN-1", "FIN-2", "FIN-3", "INV-1", "PRJ-1", "CUS-1", "SAL-1"]
PERSONS = ["owner", "accounts"]
SEC = {"FIN": "fin", "INV": "inv", "PRJ": "prj", "CUS": "cus", "SAL": "sal"}


def tokens(x, path="", out=None):
    """Every drill token of an answer: data.drill {figure: token} and each row's "drill"."""
    out = {} if out is None else out
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "drill" and isinstance(v, str):
                out.setdefault(v, path)
            elif k == "drill" and isinstance(v, dict):
                for fig, t in v.items():
                    out.setdefault(t, fig)
            else:
                tokens(v, f"{path}.{k}", out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            tokens(v, f"{path}[{i}]", out)
    return out


def payload(tok: str):
    import base64

    b = tok.split(".")[0]
    return json.loads(base64.b32decode(b + "=" * (-len(b) % 8)))


class Run:
    def __init__(self, L: Lab):
        self.L, self.lock = L, threading.Lock()
        self.R = {"figures": 0, "differences": 0, "diff_samples": [], "drill_calls": 0, "drill_pages": 0,
                  "max_drill_page_bytes": 0, "drill_pages_over_100kb": 0, "max_report_page_bytes": 0,
                  "report_pages_over_100kb": 0, "lost_or_repeated": 0, "status_mismatch": [], "p5_hits": [],
                  "per_report": {}, "figures_without_token": []}  # fmt: skip
        self.toks: dict = {}

    def get(self, keys, path, params):
        n = 0
        while True:
            k = keys[n % len(keys)]
            st, js, r = self.L.call("GET", path, k, params=params)
            n += 1
            if not wait(r):
                r.key = k
                return st, js, r

    def report_tokens(self, keys, code, f, who="", amounts=frozenset()):
        found = {}
        for lv in self.levels[code]:
            cur = None
            while True:
                q = app_params(f, level=lv) + ([("cursor", cur)] if cur else [])
                st, js, r = self.get(keys, f"{V1}/reports/{code.lower()}", q)
                assert st == 200, (code, f, lv, st, r.text[:300])
                with self.lock:
                    self.R["max_report_page_bytes"] = max(self.R["max_report_page_bytes"], len(r.content))
                    self.R["report_pages_over_100kb"] += len(r.content) > 100_000
                if who == "accounts":  # the P5 scan also over the report pages WITH their tokens
                    with self.lock:
                        self.R["p5_hits"] += [(code, lv, "report", h) for h in T.scan(js, amounts=amounts)]
                if lv == "company" and not cur:  # REQ-1396: every drillable head figure present carries its token
                    from services.owner_app_drill import DRILLS, _get

                    miss = [
                        p
                        for p in DRILLS[code]["figs"]
                        if _get(js["data"], p) is not None and p not in js["data"]["drill"]
                    ]
                    with self.lock:
                        self.R["figures_without_token"] += [(code, f, p) for p in miss]
                for t, where in tokens(js["data"]).items():  # a token is this phone's: drilled with the key that got it
                    found.setdefault(tuple(payload(t)[3:5]), (t, f"{lv}{where}", r.key))
                cur = js["page"]["next"]
                if not cur:
                    break
        return found

    def drill_pages(self, key, code, tok):
        rows, cur, pages = [], None, []
        while True:
            st, js, r = self.get(
                [key], f"{V1}/reports/{code.lower()}/drill", [("d", tok)] + ([("cursor", cur)] if cur else [])
            )
            pages.append(len(r.content))
            if st != 200:
                return st, js, pages
            rows += js["rows"]
            cur = js["next_cursor"]
            if not cur:
                return st, {"rows": rows, "total": js["total"], "columns": js["columns"]}, pages

    def added(self, rows, wrows):
        """BKA3d: a row the website sends with a booking_number and no booking_id carries the booking's id, last; the
        row without it must be byte-equal to the website's (keys, order, values)."""
        out, b = (
            [],
            self.R.setdefault("booking_id", {"added": 0, "wrong": 0, "missing": 0, "not_last": 0, "bytes_differ": 0}),
        )
        for a, w in zip(rows, wrows, strict=False):
            if isinstance(a, dict) and isinstance(w, dict) and "booking_id" not in w and w.get("booking_number"):
                if "booking_id" not in a:
                    b["missing"] += 1
                else:
                    b["added"] += 1
                    b["not_last"] += list(a)[-1] != "booking_id"
                    a = dict(a)
                    bid = a.pop("booking_id")
                    b["wrong"] += not self.L.db.bookings.find_one({"id": bid, "booking_number": w["booking_number"]})
            if isinstance(a, dict) and isinstance(w, dict):
                b["bytes_differ"] += json.dumps(a) != json.dumps(w)
            out.append(a)
        return out + rows[len(wrows) :]

    def combo(self, who, keys, code, f, amounts):
        found = self.report_tokens(keys, code, f, who, amounts)
        diffs = []
        for (by, did), (tok, where, key) in sorted(found.items(), key=lambda x: str(x[0])):
            st_w, w, _ = self.L.call("POST", f"/api/powerful/{SEC[code[:3]]}/{code}/drill", self.L.tok[who],
                                     {"filters": f, "by": by, "id": did})  # fmt: skip
            st, got, pages = self.drill_pages(key, code, tok)
            with self.lock:
                self.R["figures"] += 1
                self.R["drill_calls"] += len(pages)
                self.R["drill_pages"] += len(pages)
                self.R["max_drill_page_bytes"] = max([self.R["max_drill_page_bytes"], *pages])
                self.R["drill_pages_over_100kb"] += sum(p > 100_000 for p in pages)
                pr = self.R["per_report"].setdefault(code, {"figures": 0, "rows": 0, "differences": 0})
                pr["figures"] += 1
            if st_w != 200 or st != 200:
                if st_w != st:
                    with self.lock:
                        self.R["status_mismatch"].append((who, code, f, by, did, st_w, st))
                continue
            got = {**got, "rows": self.added(got["rows"], w["rows"])}
            d = T.leaf_diff(got["rows"], w["rows"])
            if got["total"] != w["count"] or len(got["rows"]) != got["total"]:
                d.append(("total", f"{got['total']} / {len(got['rows'])} vs {w['count']}"))
            ids = [json.dumps(r, sort_keys=True) for r in got["rows"]]
            lost = len(ids) != len(w["rows"])
            with self.lock:
                pr["rows"] += len(got["rows"])
                pr["differences"] += len(d)
                self.R["lost_or_repeated"] += lost
                if who == "accounts":
                    self.R["p5_hits"] += [(code, by, did, h) for h in T.scan(got, amounts=amounts)]
            diffs += [(where, by, did, x) for x in d[:2]]
        with self.lock:
            self.R["differences"] += len(diffs)
            self.R["diff_samples"] += [(who, code, f, x) for x in diffs[:3]]
        return found

    def person(self, who, keys, sets, amounts):
        for code in REPORTS:
            for f in sets(code):
                found = self.combo(who, keys, code, f, amounts)
                if not f:
                    self.toks[(who, code)] = found


def refusals(L: Lab, run: Run, keys: dict) -> dict:
    """JRN-819: tokens that are not this phone's, this report's or this company's answer 422 BAD_DRILL, no rows."""
    from deps import JWT_SECRET
    from services import owner_app_drill as DR

    own, _, own_key = next(iter(run.toks[("owner", "FIN-1")].values()))
    acc = keys["accounts"][0]
    other_owner = next(k for k in keys["owner"] if k != own_key)
    out = {}

    def call(key, code, tok):
        st, js, _ = run.get([key], f"{V1}/reports/{code.lower()}/drill", [("d", tok)])
        return {"status": st, "code": js.get("code"), "rows": "rows" in js}

    out["borrowed_owner_token_on_accounts_phone"] = call(acc, "FIN-1", own)
    out["owner_token_on_another_owner_phone"] = call(other_owner, "FIN-1", own)
    out["fin1_token_on_fin3"] = call(own_key, "FIN-3", own)
    body, mac = own.split(".")
    out["changed_token"] = call(own_key, "FIN-1", body[:-2] + ("AA" if body[-2:] != "AA" else "BB") + "." + mac)
    from services.owner_app import sha

    lid = L.db.owner_app_links.find_one({"key_hash": sha(own_key)})["id"]
    pl = payload(own)
    other = DR.Signer(JWT_SECRET, lid, "another-company-id", "FIN-1", pl[5], pl[2], pl[1])(pl[3], pl[4])
    out["another_company_token"] = call(own_key, "FIN-1", other)
    old = DR.Signer(JWT_SECRET, lid, L.home, "FIN-1", pl[5], pl[2], time.time() - 400)(pl[3], pl[4])
    out["expired_token"] = call(own_key, "FIN-1", old)
    fresh = DR.Signer(JWT_SECRET, lid, L.home, "FIN-1", pl[5], pl[2], time.time())(pl[3], pl[4])
    out["control_fresh_token_signed_the_same_way"] = call(own_key, "FIN-1", fresh)
    out["PASS"] = all(v == {"status": 422, "code": "BAD_DRILL", "rows": False} for k, v in out.items()
                      if not k.startswith("control")) and out["control_fresh_token_signed_the_same_way"]["status"] == 200  # fmt: skip
    return out


def main():
    global REPORTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reports", default=",".join(REPORTS))
    ap.add_argument("--sets", default="2", help="filter sets per report: 1 = all data; 2 = + the first project")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    os.environ.setdefault("DB_NAME", a.db)
    L = Lab(a.base, a.db)
    REPORTS = a.reports.split(",")
    L.people(("owner", "accounts"))
    L.tick("accounts", add=("reports.project_statement.view", INV1))
    ids = [L.user(w)["id"] for w in PERSONS]  # a rerun on the same scratch copy: its old lab phones end first
    L.db.owner_app_links.update_many({"user_id": {"$in": ids}, "status": {"$in": ["pending", "approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    keys = {w: [L.link(w, f"dev-oadr-{w}-{i}") for i in range(3)] for w in PERSONS}
    cat = L.call("GET", V1 + "/catalog", keys["owner"][0])[1]
    pj = [p["id"] for p in cat["options"]["projects"]][:1]

    def sets(code):
        base = [{}, {"projects": pj}][: int(a.sets)]
        return [T.for_report(code, f, 0, cat["options"]) for f in base]

    T.FLAT_WORDS.update(  # flat numbers that look like the word (KKT has a villa "P5"): real data, not a P5 hint
        f["flat_number"]
        for f in L.db.flats.find({"company_id": L.home}, {"flat_number": 1})
        if T.P5_WORD.fullmatch(f["flat_number"] or "")
    )
    w1 = L.web("owner", "FIN-1", {})
    amounts = frozenset(v for v in [w1["totals"].get("p5")] + [t.get("p5") for t in w1["towers"]]
                        if isinstance(v, int) and v > 100000)  # fmt: skip
    run = Run(L)
    run.levels = {r["code"]: r["levels"] for r in cat["reports"]}
    ts = [threading.Thread(target=run.person, args=(w, keys[w], sets, amounts)) for w in PERSONS]
    [t.start() for t in ts]
    [t.join() for t in ts]
    R = run.R
    R["flat_numbers_set_aside"] = sorted(T.FLAT_WORDS)
    R["owner_vs_accounts_fin1_tokens"] = [
        len(run.toks.get(("owner", "FIN-1"), {})),
        len(run.toks.get(("accounts", "FIN-1"), {})),
    ]
    R["refusals"] = refusals(L, run, keys) if "FIN-1" in REPORTS else {"PASS": True, "skipped": "FIN-1 not in this run"}
    bk = R.get("booking_id") or {}
    added_ok = not any(bk.get(k) for k in ("wrong", "missing", "not_last", "bytes_differ"))
    R["PASS"] = (added_ok and R["differences"] == 0 and not R["status_mismatch"] and not R["p5_hits"] and R["lost_or_repeated"] == 0
                 and R["drill_pages_over_100kb"] == 0 and R["report_pages_over_100kb"] == 0 and R["figures"] > 0
                 and all(v["figures"] > 0 for v in R["per_report"].values()) and set(R["per_report"]) == set(REPORTS)
                 and R["refusals"]["PASS"] and not R["figures_without_token"])  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items() if k != "diff_samples"}, default=str)[:3000])
    print("diff samples:", R["diff_samples"][:10])
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
