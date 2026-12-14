"""phase-bka3d Q-1473 / Q-1474 / JRN-912…916 on a scratch copy (live-like, or the volume copy with --sample 300).
Each person on their own linked phones (owner = P5 Owner, accounts = Account-only, sales, partner = one project):
- the list: every website page (page_size 20) vs the app's parts of that page joined; all app pages joined vs the
  website's whole list (page_size 200); variants: a search, a status filter, a project filter, the compact view, page 2;
- every booking (or --sample N): detail, demands, actions, plan-timeline, ledger, cash-band, bundle,
  cancellation-preview, refunds: the app's parts joined vs the website's answer (status and body; byte-equal JSON);
  every part's other keys equal the whole answer's (totals never change);
- every app answer ≤ 60 KB; partner: a booking of another project → 404 (website too);
- --lock: the lock code locks the company → every booking route 409, 200 again after the unlock code.
python tools/lab/bka3d_lab.py --base URL --db DB --out F.json [--sample 300] [--lock]"""

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka1a_lab import diff
from oa2_common import V1, Lab, wait

S = V1 + "/sales/bookings"
PERSONS = ("owner", "accounts", "sales", "partner")
MAX = 60_000
LISTS = {"": ("demands", "payments"), "/demands": ("items",), "/plan-timeline": ("rows",), "/ledger": ("rows",),
         "/bundle": ("booking.demands", "booking.payments", "ledger.rows", "plan_timeline.rows"), "/refunds": ("items",),
         "/actions": (), "/cash-band": (), "/cancellation-preview": ()}  # fmt: skip
J = {"separators": (",", ":"), "ensure_ascii": False}


def _get(d, path):
    for k in path.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _put(d, path, v):
    k, _, rest = path.partition(".")
    return {**d, k: _put(d.get(k) or {}, rest, v) if rest else v}


class Run:
    def __init__(self, L, keys):
        self.L, self.keys, self.lock = L, keys, threading.Lock()
        self.R = {"compared": 0, "byte_equal": 0, "differences": 0, "diffs": [], "max_bytes": 0, "over_60k": [],
                  "parts": 0, "multi_part_answers": 0, "heads_changed": 0, "statuses": {}, "scope_404": {}}  # fmt: skip
        self.n = 0

    def key(self, who):
        with self.lock:
            self.n += 1
            return self.keys[who][self.n % len(self.keys[who])]

    def app(self, who, path, params=None):
        key = self.key(who)
        while True:  # 429 SLOW_DOWN → wait Retry-After, as the app does
            st, js, r = self.L.call("GET", S + path, key, params=params)
            if not wait(r):
                break
        with self.lock:
            h = r.headers.get("X-Answer", "-")
            self.R.setdefault("answers", {})[h] = self.R.setdefault("answers", {}).get(h, 0) + 1
            self.R["max_bytes"] = max(self.R["max_bytes"], len(r.content))
            if len(r.content) > MAX:
                self.R["over_60k"].append([who, path, len(r.content)])
        return st, js

    def parts(self, who, path, lists, params=None):
        """The app's answer, its parts joined; every part's other keys must be the first part's."""
        st, js = self.app(who, path, params)
        if st != 200 or not lists:
            return st, js
        whole, n = js, 1
        head = lambda x: {k: v for k, v in _blank(x, lists).items() if k != "next_part"}  # noqa: E731
        h0 = head(js)
        while js.get("next_part"):
            st, js = self.app(who, path, {**(params or {}), "part": js["next_part"]})
            if st != 200:
                return st, js
            n += 1
            if head(js) != h0:
                with self.lock:
                    self.R["heads_changed"] += 1
            for p in lists:
                if isinstance(_get(whole, p), list):
                    whole = _put(whole, p, _get(whole, p) + _get(js, p))
        with self.lock:
            self.R["parts"] += n
            self.R["multi_part_answers"] += n > 1
        return 200, {k: v for k, v in whole.items() if k != "next_part"}

    def web(self, who, path, params=None):
        st, js, _ = self.L.call("GET", "/api/bookings" + path, self.L.tok[who], params=params)
        if st == 401:  # the website session's 15-minute token ran out on a long run: sign in again, as the site does
            with self.lock:
                self.L.tok[who] = self.L.login(who)
            st, js, _ = self.L.call("GET", "/api/bookings" + path, self.L.tok[who], params=params)
        return st, js

    def same(self, who, what, a, w):
        a, w = _counts(a), _counts(w)
        eq = json.dumps(a, **J) == json.dumps(w, **J)
        d = [] if eq else diff(a, w) or ["(key order)"]
        with self.lock:
            self.R["compared"] += 1
            self.R["byte_equal"] += eq
            t = self.R["statuses"].setdefault(who, {})
            k = f"{what.split(' ')[0]} {a[0]}/{w[0]}"
            t[k] = t.get(k, 0) + 1
            if d:
                self.R["differences"] += 1
                self.R["diffs"].append({"who": who, "what": what, "fields": d[:8]})

    def booking(self, who, bid):
        for r, lists in LISTS.items():
            a = self.parts(who, f"/{bid}{r}", lists)
            if r == "/demands":
                wst, wd = self.web(who, f"/{bid}")
                w = (wst, {"booking_id": wd["id"], "items": wd.get("demands") or []} if wst == 200 else wd)
            else:
                w = self.web(who, f"/{bid}{r}")
            self.same(who, f"{r or '/detail'} {bid}", list(a), list(w))
            again = self.parts(who, f"/{bid}{r}", lists)  # asked again at once: the kept answer (warm)
            self.same(who, f"{r or '/detail'} {bid} warm", list(again), list(w))

    def lists(self, who):
        web_all, page = [], 1
        while True:
            wst, w = self.web(who, "", {"page_size": 200, "page": page})
            web_all += w.get("items", [])
            if wst != 200 or len(web_all) >= w.get("total", 0) or not w.get("items"):
                break
            page += 1
        app_all, page = [], 1
        while True:
            a = self.parts(who, "", ("items",), {"page_size": 20, "page": page})
            w = self.web(who, "", {"page_size": 20, "page": page})
            self.same(who, f"list p{page}", list(a), list(w))
            self.same(who, f"list p{page} warm", list(self.parts(who, "", ("items",), {"page_size": 20, "page": page})),
                      list(w))  # fmt: skip
            app_all += (a[1] or {}).get("items", []) if a[0] == 200 else []
            if a[0] != 200 or not a[1].get("items") or len(app_all) >= a[1].get("total", 0):
                break
            page += 1
        self.R.setdefault("whole_list", {})[who] = {
            "items": len(app_all), "byte_equal_to_website_page_size_200": json.dumps(app_all, **J) == json.dumps(web_all, **J),
            "same_items_any_order": sorted(json.dumps(x, **J) for x in app_all) == sorted(json.dumps(x, **J) for x in web_all)}  # fmt: skip
        some = web_all[0] if web_all else {}
        pid = self.L.db.bookings.find_one({"id": some.get("id")}, {"project_id": 1}) if some else None
        for v in ({"search": (some.get("customer_name") or "a")[:4]}, {"status": "Active"}, {"view": "compact"},
                  {"project_id": (pid or {}).get("project_id")}, {"status": "Active,Cancelled", "page": 2, "page_size": 10},
                  {"search": "BK-", "view": "compact", "page": 2}):  # fmt: skip
            v = {k: x for k, x in v.items() if x}
            self.same(who, f"list {v}", list(self.parts(who, "", ("items",), v)), list(self.web(who, "", v)))
        return [x["id"] for x in web_all]


def _counts(x):
    """The list's status_counts come from a Mongo $group, whose key order differs call to call on the website too:
    compared with sorted keys (values equal)."""
    if isinstance(x, list) and len(x) == 2 and isinstance(x[1], dict) and isinstance(x[1].get("status_counts"), dict):
        return [x[0], {**x[1], "status_counts": dict(sorted(x[1]["status_counts"].items()))}]
    if isinstance(x, list) and len(x) == 2 and isinstance(x[0], int) and x[0] >= 400 and isinstance(x[1], dict):
        b = {k: v for k, v in x[1].items() if k != "request_id"}  # a refusal: its request id is per call
        if isinstance(b.get("error"), dict):
            b["error"] = {k: v for k, v in b["error"].items() if k != "request_id"}
        return [x[0], b]
    return x


def _blank(x, lists):
    for p in lists:
        if isinstance(_get(x, p), list):
            x = _put(x, p, [])
    return x


def no_ledger_right(L, run, bid) -> dict:
    """JRN-913 (lab copy): the Owner takes finance.ledger.view off the Sales role on the website → the ledger (and the
    bundle, which needs it) refuse on the app as on the website; the right back → 200 again."""
    L.tok["owner"], L.tok["sales"] = L.login("owner"), L.login("sales")  # fresh sessions after a long sweep
    L.tick("sales", drop=("finance.ledger.view",))
    out = {}
    for r in ("/ledger", "/bundle"):
        a, w = run.app("sales", f"/{bid}{r}"), run.web("sales", f"/{bid}{r}")
        out[r] = {"app": [a[0], a[1].get("code")], "website": [w[0], w[1].get("code")],
                  "same": _counts(list(a)) == _counts(list(w))}  # fmt: skip
    L.tick("sales", add=("finance.ledger.view",))
    out["after"] = [run.app("sales", f"/{bid}/ledger")[0], run.web("sales", f"/{bid}/ledger")[0]]
    return out


def lock_check(L, key, bid) -> dict:
    """JRN-916 (lab copy only): the lock code at the staff sign-in locks the company → every booking route 409."""
    import os

    lock, unlock = "482915", "7391046285"
    st, js, _ = L.call(
        "POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": "582913"}
    )
    assert st == 200, (st, js)
    tok = js["access_token"]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        st, js, _ = L.call("PUT", "/api/emergency-lock", tok, {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"],
                                                               "lock_code": lock, "unlock_code": unlock})  # fmt: skip
        assert st == 200, (st, js)
    paths = ["", *(f"/{bid}{r}" for r in LISTS)]
    before = [L.call("GET", S + x, key)[0] for x in paths]
    time.sleep(61)  # an empty rate window first, so a 429 can't stand in for the 409
    st = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lock})[0]
    time.sleep(2)
    got = [L.call("GET", S + x, key)[0] for x in paths]
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": unlock})
    time.sleep(2)
    after = [L.call("GET", S + x, key)[0] for x in paths]
    return {"lock_answer": st, "routes": len(paths), "before": before, "locked": got, "after_unlock": after}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int, default=0, help="0 = every booking")
    ap.add_argument("--lock", action="store_true")
    ap.add_argument("--passes", type=int, default=1)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    L.people(PERSONS)
    ids = [L.user(w)["id"] for w in PERSONS]
    L.db.owner_app_links.update_many({"user_id": {"$in": ids}, "status": {"$in": ["pending", "approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    keys = {w: [L.link(w, f"dev-bka3d-{w}-{i}") for i in range(3)] for w in PERSONS}
    run, t0 = Run(L, keys), time.time()
    every = [b["id"] for b in L.db.bookings.find({"company_id": L.home}, {"id": 1}).sort("id", 1)]
    step = max(1, len(every) // a.sample) if a.sample else 1
    picked = every[::step][: a.sample or None]
    run.R["bookings"] = {"company": len(every), "checked": len(picked)}
    for n in range(a.passes):  # each answer is asked cold, then again at once (kept: warm), both vs the website
        c0 = run.R["compared"]
        for w in PERSONS:
            seen = set(run.lists(w))
            mine = [b for b in picked if b in seen] if w == "partner" else picked
            with ThreadPoolExecutor(6) as ex:
                list(ex.map(lambda b, w=w: run.booking(w, b), mine))
            run.R.setdefault("per_person", {})[w] = {"bookings": len(mine)}
        run.R.setdefault("passes", []).append({"pass": n + 1, "compared": run.R["compared"] - c0,
                                               "answers": dict(run.R.get("answers", {}))})  # fmt: skip
    mine = set(L.user("partner").get("project_scope") or [])
    other = L.db.bookings.find_one({"company_id": L.home, "project_id": {"$nin": list(mine)}}, {"id": 1})
    run.R["scope_404"] = {r or "/detail": [run.app("partner", f"/{other['id']}{r}")[0], run.web("partner", f"/{other['id']}{r}")[0]]
                          for r in LISTS}  # fmt: skip
    run.R["jrn913"] = no_ledger_right(L, run, picked[0])
    if a.lock:
        run.R["lock"] = lock_check(L, keys["owner"][0], picked[0])
    R = run.R
    R["seconds"] = round(time.time() - t0)
    lk = R.get("lock")
    R["PASS"] = (R["differences"] == 0 and R["compared"] > 0 and R["byte_equal"] == R["compared"] and not R["over_60k"]
                 and R["heads_changed"] == 0 and all(x[0] == x[1] for x in R["scope_404"].values())
                 and R["scope_404"]["/detail"] == [404, 404]
                 and all(R["jrn913"][r]["same"] and R["jrn913"][r]["app"][0] == 403 for r in ("/ledger", "/bundle"))
                 and (not lk or (set(lk["locked"]) == {409} and lk["after_unlock"] == lk["before"])))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: R[k] for k in ("PASS", "compared", "byte_equal", "differences", "max_bytes", "parts",
                                        "multi_part_answers", "heads_changed", "scope_404", "bookings", "seconds", "passes")}
                     | {"over_60k": len(R["over_60k"]), "lock": lk, "jrn913": R["jrn913"], "whole_list": R.get("whole_list"),
                        "diffs": R["diffs"][:5]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
