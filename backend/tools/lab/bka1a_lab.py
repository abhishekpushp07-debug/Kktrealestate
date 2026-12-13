"""phase-bka1a Q-1454 / JRN-878…880 / JRN-884 on a scratch copy. Each person on their own linked phone: owner (P5 Owner),
accounts (Accounts made P5-less), partner (Project Admin, one project), sales (no real-status right). For each person, the
app's /sales answer vs the website's own answer for that person (website session):
- projects (+ each project's /inventory/summary), towers of every project, the grid of every tower (all floor pages
  joined; the wizard's bookable_for/with_unavailable on the first towers), the cards of 200 flats spread over the copy;
- every response ≤ 60 KB; partner: a tower/grid/card of a project outside the scope → 404;
- a locked company → 409 on every sales route, 200 again after the unlock code.
python tools/lab/bka1a_lab.py --base http://127.0.0.1:8091 --db kkt_bka_lab --out F.json [--lock]"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, wait

S = V1 + "/sales"
PERSONS = ("owner", "accounts", "partner", "sales")
MAX = 60_000


def diff(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += (
                diff(a.get(k, "<absent>"), b.get(k, "<absent>"), f"{path}.{k}")
                if k in a and k in b
                else [f"{path}.{k}"]
            )
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}[len {len(a)}≠{len(b)}]"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in diff(x, y, f"{path}[{i}]")]
    return [] if a == b else [path]


class Run:
    def __init__(self, L: Lab, keys: dict):
        self.L, self.keys = L, keys
        self.R = {"compared": 0, "differences": 0, "diffs": [], "max_bytes": 0, "over_60k": [], "grid_pages": 0,
                  "scope_404": {}, "statuses": {}}  # fmt: skip

    def app(self, who, path, params=None):
        while True:  # 429 SLOW_DOWN → wait Retry-After, as the app does
            st, js, r = self.L.call("GET", S + path, self.keys[who], params=params)
            if not wait(r):
                break
        self.R["max_bytes"] = max(self.R["max_bytes"], len(r.content))
        if len(r.content) > MAX:
            self.R["over_60k"].append([who, path, len(r.content)])
        return st, js

    def web(self, who, path, params=None):
        return self.L.call("GET", "/api" + path, self.L.tok[who], params=params)[:2]

    def same(self, who, what, a, w):
        self.R["compared"] += 1
        d = diff(a, w)
        if d:
            self.R["differences"] += 1
            self.R["diffs"].append({"who": who, "what": what, "fields": d[:8]})

    def grid(self, who, bid, params=None):
        floors, cur, last = [], 0, None
        while cur is not None:
            st, js = self.app(who, f"/towers/{bid}/grid", {**(params or {}), "floor_cursor": cur})
            if st != 200:
                return st, js
            self.R["grid_pages"] += 1
            floors += js.pop("floors")
            cur, last = js.pop("next_floor_cursor"), js
        return 200, {**last, "floors": floors}

    def person(self, who, flat_ids):
        tally = self.R["statuses"].setdefault(who, {})
        st, a = self.app(who, "/projects", {"page_size": 200})
        wst, w = self.web(who, "/projects", {"page_size": 200})
        tally[f"projects {st}/{wst}"] = tally.get(f"projects {st}/{wst}", 0) + 1
        if st != 200 or wst != 200:
            self.same(who, "projects status", st, wst)
            return []
        for p in a["items"]:
            inv = p.pop("inventory_summary")
            self.same(who, f"summary {p['id']}", inv, self.web(who, "/inventory/summary", {"project_id": p["id"]})[1])
        self.same(who, "projects", a, w)
        towers = []
        for p in w["items"]:
            st, a = self.app(who, f"/projects/{p['id']}/towers", {"page_size": 200})
            wst, wt = self.web(who, "/blocks", {"project_id": p["id"], "page_size": 200})
            self.same(who, f"towers {p['id']}", [st, a], [wst, wt])
            towers += [b["id"] for b in wt.get("items", [])]
        for i, bid in enumerate(towers):
            variants = [None] + (
                [{"bookable_for": ""}, {"bookable_for": "", "with_unavailable": "true"}] if i < 3 else []
            )
            for v in variants:
                st, a = self.grid(who, bid, v)
                wst, wg = self.web(who, f"/blocks/{bid}/grid", v)
                self.same(who, f"grid {bid} {v}", [st, a], [wst, wg])
        for fid in flat_ids:
            st, a = self.app(who, f"/flats/{fid}/card")
            wst, wc = self.web(who, f"/inventory/flat-card/{fid}")
            if who == "partner" and st == 404 and wst == 200:  # the app keeps the project scope (website gap, reported)
                self.R["scope_404"]["card_outside_scope"] = self.R["scope_404"].get("card_outside_scope", 0) + 1
                continue
            self.same(who, f"card {fid}", [st, a], [wst, wc])
        return towers

    def scope(self, partner_towers):
        """JRN-880: the partner asks for a project / tower outside the scope → 404 (website too)."""
        L, home = self.L, self.L.home
        mine = set(L.user("partner").get("project_scope") or [])
        other_p = L.db.projects.find_one({"company_id": home, "is_active": True, "id": {"$nin": list(mine)}}, {"id": 1})
        other_b = L.db.blocks.find_one({"company_id": home, "is_active": True, "project_id": other_p["id"]}, {"id": 1})
        other_f = L.db.flats.find_one({"company_id": home, "is_active": True, "project_id": other_p["id"]}, {"id": 1})
        got = {"towers": self.app("partner", f"/projects/{other_p['id']}/towers")[0],
               "grid": self.app("partner", f"/towers/{other_b['id']}/grid")[0],
               "card": self.app("partner", f"/flats/{other_f['id']}/card")[0],
               "website_grid": self.web("partner", f"/blocks/{other_b['id']}/grid")[0],
               "website_card": self.web("partner", f"/inventory/flat-card/{other_f['id']}")[0]}  # fmt: skip
        self.R["scope_404"] |= got
        return got


def lock_check(L, key) -> dict:
    """JRN-884 (lab copy only): the lock code at the staff sign-in locks the company → every sales route 409."""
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
    st = L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lock})[0]
    time.sleep(2)
    one = L.db.flats.find_one({"company_id": L.home, "is_active": True}, {"id": 1, "block_id": 1, "project_id": 1})
    p, b, f = one["project_id"], one["block_id"], one["id"]
    paths = ["/projects", f"/projects/{p}/towers", f"/towers/{b}/grid", f"/flats/{f}/card"]
    time.sleep(61)  # an empty rate window first, so a 429 can't stand in for the 409
    got = [L.call("GET", S + x, key)[0] for x in paths]
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": unlock})
    time.sleep(2)
    return {"lock_answer": st, "locked": got, "after_unlock": [L.call("GET", S + x, key)[0] for x in paths]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--flats", type=int, default=200)
    ap.add_argument("--lock", action="store_true")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = Lab(a.base, a.db)
    L.people(PERSONS)
    ids = [L.user(w)["id"] for w in PERSONS]
    L.db.owner_app_links.update_many({"user_id": {"$in": ids}, "status": {"$in": ["pending", "approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    keys = {w: L.link(w, f"dev-bka1a-{w}") for w in PERSONS}
    every = [f["id"] for f in L.db.flats.find({"company_id": L.home, "is_active": True}, {"id": 1}).sort("id", 1)]
    step = max(1, len(every) // a.flats)
    flat_ids = every[::step][: a.flats]
    run = Run(L, keys)
    perms = {w: set(L.db.roles.find_one({"id": L.user(w).get("role_id")}).get("permissions") or []) for w in PERSONS}
    run.R["persons"] = {w: {"real_status": "inventory.real_status.view" in perms[w] or w == "owner",
                            "scope": len(L.user(w).get("project_scope") or [])} for w in PERSONS}  # fmt: skip
    t0 = time.time()
    for w in PERSONS:
        run.person(w, flat_ids)
    run.scope(None)
    if a.lock:
        run.R["lock"] = lock_check(L, keys["owner"])
    R = run.R
    R["seconds"] = round(time.time() - t0)
    sc = R["scope_404"]
    R["PASS"] = (R["differences"] == 0 and not R["over_60k"] and R["compared"] > 0
                 and sc["towers"] == sc["grid"] == sc["card"] == 404
                 and (not a.lock or (set(R["lock"]["locked"]) == {409} and set(R["lock"]["after_unlock"]) == {200})))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: R[k] for k in ("PASS", "compared", "differences", "max_bytes", "grid_pages", "scope_404",
                                        "persons", "seconds")} | {"over_60k": len(R["over_60k"]), "lock": R.get("lock"),
                                                                  "diffs": R["diffs"][:5]}))  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
