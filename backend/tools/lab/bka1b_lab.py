"""phase-bka1b Q-1454 (P07 part) / Q-1455 / JRN-881…884 on a scratch copy. Persons on linked phones: owner (P5 Owner,
real status), accounts (P5-less). Lab copy writes: PINs, role ticks, links, and 3 flats given a display override (a real
Booked/Hold flat shown as Available) so REQ-1488 is exercised.
- price: app vs the website's POST /flat-cost/{id}/price (owner: as sent; accounts: Account only, without the P5 keys,
  and a P5 split refused); breakdown-preview and plans: app vs website;
- cost-sheet: vs the website's breakdown-preview at the list price for the same person, + the plan schedule;
  COST_NOT_SET for a flat without cost, PLAN_NOT_APPLICABLE for a plan of another tower;
- Q-1455: every flat's present + cost-sheet answer: exactly the allow-list keys, no forbidden word or value (hold
  reasons/people, booking ids/numbers, customer names, P5/cash, discounts, versions); present.status = the display status.
python tools/lab/bka1b_lab.py --base http://127.0.0.1:8091 --db kkt_bka_lab --out F.json [--lock]"""

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bka1a_lab import diff, lock_check
from oa2_common import V1, Lab, wait

S = V1 + "/sales"
PERSONS = ("owner", "accounts")
P5_KEYS = {"p5", "total_p5", "cash_in_agreement", "agreement_base"}
WORDS = re.compile(r"\bp5\b|\bcash\b|\bhold\b|\bheld\b|\bbooking_id\b|\bbooking_number\b|\bcustomer\b|discount|"
                   r"\bversion\b|\breason\b|display_override|inventory_state", re.I)  # fmt: skip
P5_WORDS = re.compile(r"\bp5\b|\bcash\b|total_p5|agreement_base", re.I)
PRESENT = {"flat_number", "floor", "floor_label", "tower", "flat_type", "area_sqft", "facing", "is_corner", "status",
           "list_price_paise", "photos", "media", "floor_plan"}  # fmt: skip
SHEET = {"flat_number", "list_price_paise", "agreement_value_paise", "agreement_gst_percent", "agreement_gst_paise",
         "charges", "additional_charges_total_paise", "gst_total_paise", "total_final_value_paise", "plan", "plans"}  # fmt: skip


class Run:
    def __init__(self, L, keys):
        self.L, self.keys = L, {w: itertools.cycle(k) for w, k in keys.items()}
        self.R = {"compared": 0, "differences": 0, "diffs": [], "q1455_scanned": 0, "q1455_hits": [],
                  "status_not_display": [], "codes": {}, "refused_split": None}  # fmt: skip

    def app(self, who, m, path, body=None):
        while True:
            st, js, r = self.L.call(m, S + path, next(self.keys[who]), body)
            if not wait(r):
                return st, js

    def web(self, who, m, path, body=None):
        while True:
            st, js, r = self.L.call(m, "/api" + path, self.L.tok[who], body)
            if st == 401:  # a website session outlives none of the volume sweep: sign in again
                self.L.tok[who] = self.L.login(who)
                continue
            if not wait(r):
                return st, js

    def same(self, who, what, a, w):
        self.R["compared"] += 1
        d = diff(a, w)
        if d:
            self.R["differences"] += 1
            self.R["diffs"].append({"who": who, "what": what, "fields": d[:8]})

    def scan(self, what, js, allowed, bad_values):
        self.R["q1455_scanned"] += 1
        names = {k: v for k, v in js.items() if k not in ("flat_number", "tower", "status")}  # a flat may be named "P5"
        text = json.dumps(names)
        words = P5_WORDS if what.startswith("price") else WORDS
        hits = sorted(set(js) - allowed) + words.findall(text) + [v for v in bad_values if v and v in text]
        if hits:
            self.R["q1455_hits"].append({"what": what, "hits": hits[:6]})

    def flats(self, bad_values, display_of):
        L = self.L
        for f in L.db.flats.find({"company_id": L.home, "is_active": True}, {"_id": 0}):
            st, js = self.app("owner", "GET", f"/flats/{f['id']}/present")
            self.R["codes"][f"present {st}"] = self.R["codes"].get(f"present {st}", 0) + 1
            if st == 200:
                self.scan(f"present {f['id']}", js, PRESENT, bad_values)
                if js["status"] != display_of(f):
                    self.R["status_not_display"].append([f["id"], f.get("status"), js["status"]])
            st, js = self.app("owner", "POST", f"/flats/{f['id']}/present/cost-sheet", {})
            self.R["codes"][f"sheet {st}"] = self.R["codes"].get(f"sheet {st}", 0) + 1
            if st != 200:
                continue
            self.scan(f"sheet {f['id']}", js, SHEET, bad_values)
            for who in PERSONS:  # the website's breakdown at the list price, for the same person
                wst, w = self.web(who, "POST", "/bookings/breakdown-preview",
                                  {"flat_id": f["id"], "agreement_value": f["price_paise"] / 100, "has_plan": bool(js["plan"])})  # fmt: skip
                ast, a = (
                    (st, js) if who == "owner" else self.app(who, "POST", f"/flats/{f['id']}/present/cost-sheet", {})
                )
                if wst != 200 or ast != 200:
                    self.same(who, f"sheet status {f['id']}", [ast, str(a)[:120]], [wst, str(w)[:120]])
                    continue
                keys = ("agreement_value_paise", "agreement_gst_percent", "agreement_gst_paise", "additional_charges_total_paise",
                        "gst_total_paise", "total_final_value_paise")  # fmt: skip
                lines = [{k: c.get(k) for k in ("name", "code", "base", "amount_paise", "gst_percent", "gst_paise",
                                                "total_paise", "demand_at")} for c in w["charges"]]  # fmt: skip
                self.same(who, f"sheet {f['id']}", {k: a[k] for k in keys} | {"charges": a["charges"]},
                          {k: w[k] for k in keys} | {"charges": lines})  # fmt: skip

    def wizard(self, sample):
        for f in sample:
            for who in PERSONS:
                body = {"p5": 0}
                a, w = (
                    self.app(who, "POST", f"/flats/{f['id']}/price", body),
                    self.web(who, "POST", f"/flat-cost/{f['id']}/price", body),
                )
                if who == "accounts" and w[0] == 200:
                    w = (w[0], {k: v for k, v in w[1].items() if k not in P5_KEYS})
                self.same(who, f"price {f['id']}", list(a), list(w))
                if who == "accounts" and a[0] == 200:
                    self.scan(f"price accounts {f['id']}", {k: 0 for k in a[1]}, set(a[1]) - P5_KEYS, [])
                b = {"flat_id": f["id"], "agreement_value": max(1, (f.get("price_paise") or 100) / 100)}
                self.same(who, f"breakdown {f['id']}", unline(self.app(who, "POST", "/bookings/breakdown-preview", b)),
                          unline(self.web(who, "POST", "/bookings/breakdown-preview", b)))  # fmt: skip
                self.same(who, f"plans {f['id']}", list(self.app(who, "GET", f"/flats/{f['id']}/plans")),
                          list(self.web(who, "GET", f"/projects/{f['project_id']}/blocks/{f['block_id']}/payment-plans")))  # fmt: skip
        f = sample[0]
        self.R["refused_split"] = self.app("accounts", "POST", f"/flats/{f['id']}/price", {"p5": 100})[0]
        self.R["owner_split"] = self.app("owner", "POST", f"/flats/{f['id']}/price", {"p5": 100})[0]

    def cms_edit(self):
        """bka1b cache: a CMS edit on the website shows in Present within 30 s (the data stamp moves at once)."""
        import time

        f = self.L.db.flats.find_one({"company_id": self.L.home, "is_active": True}, {"id": 1, "project_id": 1})
        self.app("owner", "GET", f"/flats/{f['id']}/present")  # warm the cache
        st, w = self.web("owner", "GET", f"/cms/projects/{f['project_id']}/website")
        mark = f"https://example.invalid/bka1b-{int(time.time())}.jpg"
        body = {"hero_images": [mark] + list(w["website"].get("hero_images") or []), "version": w["version"]}
        pst = self.web("owner", "PATCH", f"/cms/projects/{f['project_id']}/website", body)[0]
        t0, seen = time.monotonic(), None
        while time.monotonic() - t0 < 30:
            st, js = self.app("owner", "GET", f"/flats/{f['id']}/present")
            if st == 200 and mark in js["media"]["hero_images"]:
                seen = round(time.monotonic() - t0, 1)
                break
            time.sleep(1)
        self.R["cms_edit"] = {"patch": pst, "seen_after_s": seen}

    def errors(self):
        L = self.L
        nocost = L.db.flats.find_one({"company_id": L.home, "is_active": True, "cost_ready": {"$ne": True}}, {"id": 1})
        f = L.db.flats.find_one({"company_id": L.home, "is_active": True, "cost_ready": True},
                                {"id": 1, "block_id": 1, "project_id": 1})  # fmt: skip
        ok = {
            p["id"]
            for p in self.web("owner", "GET", f"/projects/{f['project_id']}/blocks/{f['block_id']}/payment-plans")[1][
                "items"
            ]
        }
        other = L.db.payment_plans.find_one(
            {"company_id": L.home, "is_active": True, "id": {"$nin": list(ok)}}, {"id": 1}
        )
        self.R["cost_not_set"] = (
            list(self.app("owner", "POST", f"/flats/{nocost['id']}/present/cost-sheet", {})) if nocost else None
        )
        self.R["plan_not_applicable"] = list(self.app("owner", "POST", f"/flats/{f['id']}/present/cost-sheet",
                                                      {"payment_plan_id": (other or {}).get("id") or "nope"}))  # fmt: skip


def unline(r):
    """line_id is a fresh id on every breakdown call (services.breakdown._line), not a figure."""
    st, js = r
    if isinstance(js, dict) and isinstance(js.get("charges"), list):
        js = {**js, "charges": [{k: v for k, v in c.items() if k != "line_id"} for c in js["charges"]]}
    return [st, js]


def bad_values(L) -> list[str]:
    out = set()
    for b in L.db.bookings.find({"company_id": L.home}, {"id": 1, "booking_number": 1}):
        out |= {b.get("id"), b.get("booking_number")}
    for c in L.db.customers.find({"company_id": L.home}, {"full_name": 1}):
        out.add(c.get("full_name"))
    for f in L.db.flats.find({"company_id": L.home, "status": "Hold"}, {"hold": 1, "status_reason": 1}):
        out |= {(f.get("hold") or {}).get("note"), f.get("status_reason")}
    for r in L.db.hold_reasons.find({"company_id": L.home}, {"name": 1}):
        out.add(r.get("name"))
    return [v for v in out if isinstance(v, str) and len(v) >= 4]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lock", action="store_true")
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    from services import inventory as inv

    L = Lab(a.base, a.db)
    L.people(PERSONS)
    L.tick("accounts", add=("sales.booking.create", "masters.payment_plan.view", "masters.project.view"))
    ids = [L.user(w)["id"] for w in PERSONS]
    L.db.owner_app_links.update_many({"user_id": {"$in": ids}, "status": {"$in": ["pending", "approved", "linked"]}},
                                     {"$set": {"status": "unlinked"}})  # fmt: skip
    keys = {w: [L.link(w, f"dev-bka1b-{w}-{i}") for i in range(3)] for w in PERSONS}
    masked = [f["id"] for f in L.db.flats.find({"company_id": L.home, "is_active": True, "status": {"$in": ["Booked", "Hold", "Sold"]}},
                                              {"id": 1}).limit(3)]  # fmt: skip
    L.db.flats.update_many(
        {"id": {"$in": masked}}, {"$set": {"display_override": True, "display_state": "Show as Available"}}
    )
    run = Run(L, keys)
    run.R["masked_flats"] = len(masked)
    sample = list(L.db.flats.find({"company_id": L.home, "is_active": True, "cost_ready": True}, {"_id": 0}).limit(40))
    run.wizard(sample)
    run.flats(bad_values(L), lambda f: inv.DISPLAY_TO_STATUS[inv.effective_display(f)])
    run.errors()
    run.cms_edit()
    if a.lock:
        run.R["lock"] = lock_check(L, next(run.keys["owner"]))
    R = run.R
    R["PASS"] = (R["differences"] == 0 and not R["q1455_hits"] and not R["status_not_display"] and R["refused_split"] == 403
                 and R["owner_split"] == 200 and (R["cost_not_set"] or [409])[0] == 409
                 and R["plan_not_applicable"][0] == 409 and R["q1455_scanned"] > 0
                 and R["cms_edit"]["patch"] == 200 and R["cms_edit"]["seen_after_s"] is not None
                 and (not a.lock or set(R["lock"]["locked"]) == {409}))  # fmt: skip
    Path(a.out).write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: R.get(k) for k in ("PASS", "compared", "differences", "q1455_scanned", "codes", "masked_flats",
                                            "refused_split", "owner_split", "cost_not_set", "plan_not_applicable", "lock", "cms_edit")}
                     | {"q1455_hits": R["q1455_hits"][:5], "status_not_display": R["status_not_display"][:5],
                        "diffs": R["diffs"][:5]}, default=str)[:4000])  # fmt: skip
    return 0 if R["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
