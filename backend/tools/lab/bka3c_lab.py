"""phase-bka3c Q-1468 / Q-1469 / Q-1470 / JRN-905…911 on scratch copies (/root/ka/tools/bka3a_srv.sh, fake storage only).
Persons on linked phones: owner (P5), sales (booking create), accounts (no create). Lab copy writes: PINs, links,
customers, holds, bookings, one lock + unlock.
- twins (Q-1468): 40 inputs; each booked once on the website and once on the app (after /unlock) on two Available
  flats with the same project, price and cost, for two twin customers (the same name; phones differ). Varied: plan,
  discount + reason, P5 / Account split, cash in agreement, co-applicants, broker, remarks, sales person, a flat held
  for the customer first, the booking date. Compared: the answer, the booking, the flat, and every row tied to the
  booking (ledger_entries, demands, generated_documents, letter_queue, notifications, leads, audit_logs); the app's
  audit rows carry after.via = "owner_app";
- races (Q-1469): 100 flats, phone vs phone (owner / sales) and phone vs website through a barrier → one booking;
  replays: 20 keys × 10 (half concurrent) → one booking per key, no PIN for a replay;
- JRN-906 no PIN / an old PIN → 401 PIN_REQUIRED, nothing written; JRN-907 accounts → the website's 403;
  JRN-909 locked → 409; in-flight lock: 10 creates in flight (2 phones, 8 website) while the company is locked → each whole or absent;
- Q-1470: every booking number made in the run is unique and gap-free.
python tools/lab/bka3c_lab.py --base URL --db DB --out F.json --part twins|races"""

import argparse
import json
import random
import re
import sys
import threading
import time
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import V1, Lab, wait

S = V1 + "/sales"
PIN = "582913"
TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
TIED = ("ledger_entries", "demands", "generated_documents", "letter_queue", "notifications", "leads", "audit_logs")
VOLATILE = {
    "bytes",  # PDFs: the mapped numbers / names differ in length
    "line_id",
    "lead_number",
    "floor",  # twin flats: other floor / position by construction
    "floor_label",
    "position",
    "_id",
    "id",
    "created_at",
    "updated_at",
    "request_id",
    "user_agent",
    "ip",
    "hash",
    "prev_hash",
    "seq",
    "batch_id",
    "undo_token",
    "undo_expires_at",
    "status_changed_at",
    "propagated",
    "snapshot",
    "snapshot_before",
    "snapshot_ctx",
    "snapshot_timing",
    "ttl_dt",
    "token",
    "file_id",
    "storage_key",
    "sha256",
    "size",
    "rendered_at",
    "sent_at",
    "queued_at",
    "member_no",
    "_laps",
}
R = random.Random(time.time_ns())


class BookLab(Lab):
    def unlock(self, who):
        return self.call("POST", V1 + "/unlock", self.key[who], {"pin": PIN})[0]

    def app(self, path, who, body, idem=None, pin=True):
        if pin:
            self.unlock(who)
        while True:
            st, js, r = self.call(
                "POST", S + path, self.key[who], body, hdr={"Idempotency-Key": idem or uuid.uuid4().hex}
            )
            if not wait(r):
                return st, js, r

    def web(self, path, who, body):
        while True:
            st, js, r = self.call("POST", "/api" + path, self.tok[who], body, hdr={"Idempotency-Key": uuid.uuid4().hex})
            if not wait(r):
                return st, js, r


def norm(x, m):
    if isinstance(x, dict):
        if x.get("field") in VOLATILE:
            return None
        return {k: norm(v, m) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [y for y in (norm(v, m) for v in x) if y is not None]
    if isinstance(x, datetime):
        return "<ts>"
    if isinstance(x, str):
        if TS.match(x) and x not in m:
            return "<ts>"
        for a, b in m.items():
            x = x.replace(a, b)
        return x
    return x


def diffs(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        return [
            d
            for k in sorted(set(a) | set(b))
            for d in diffs(a.get(k, "<missing>"), b.get(k, "<missing>"), f"{path}.{k}")
        ]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (p, q) in enumerate(zip(a, b, strict=True)) for d in diffs(p, q, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: {str(a)[:90]} ≠ {str(b)[:90]}"]


STAMPS = ("created_at", "posted_at", "generated_at", "at")  # demands made at booking carry posted_at only


def tied(L, bid, fid, cid, since) -> dict:
    """The rows this request made (the copy's flats carry older audit / notification history of their own)."""
    out = {}
    for n in TIED:
        tie = [{"booking_id": bid}, {"entity_id": {"$in": [bid, fid]}}]
        if n == "audit_logs":  # lead conversion: the lead's own History row
            tie.append({"entity_id": {"$in": [x["id"] for x in L.db.leads.find({"booking_id": bid}, {"id": 1})]}})
        q = {"$and": [{"$or": tie}, {"$or": [{k: {"$gte": since}} for k in STAMPS]}]}
        if n == "leads":
            q = {"$or": [{"booking_id": bid}, {"customer_id": cid}]}
        rows = list(L.db[n].find(q, {"_id": 0}))
        out[n] = sorted(
            rows,
            key=lambda r: json.dumps(
                [
                    r.get("action"),
                    r.get("type"),
                    r.get("kind"),
                    r.get("entry_type"),
                    r.get("due_date"),
                    r.get("amount_paise"),
                    r.get("title"),
                ],
                default=str,
            ),
        )
    return out


def strip_via(rows):
    n = 0
    for y in rows:
        if isinstance(y.get("after"), dict) and y["after"].get("via") == "owner_app":
            n += 1
            y["after"] = {k: v for k, v in y["after"].items() if k != "via"}
        y["changed_fields"] = [c for c in y.get("changed_fields") or [] if c.get("field") != "via"]
    return n


KEEP = {
    "_id",
    "id",
    "company_id",
    "created_at",
    "updated_at",
    "created_by",
    "flat_number",
    "floor",
    "floor_label",
    "position",
    "block_id",
    "project_id",
    "status",
    "status_changed_at",
    "status_changed_by",
    "booking_id",
    "hold",
    "display_state",
    "display_override",
    "deleted_at",
    "is_active",
}


def make_twin(L, a, b):
    """Lab copy only: flat b takes flat a's pricing (cost, areas, type, price) and version, so the same inputs price
    the same; the real data has no two Available flats with the same price."""
    L.db.flats.update_one({"id": b["id"]}, {"$set": {k: v for k, v in a.items() if k not in KEEP}})
    return L.db.flats.find_one({"id": b["id"]}, {"_id": 0})


def cost_on_website(L, f) -> dict:
    tok, path = L.tok["owner"], f"/api/flat-cost/{f['id']}"
    if not f.get("saleable_sqft"):
        L.call("PATCH", f"/api/flats/{f['id']}", tok, {"saleable_sqft": 1000, "version": f.get("version")})
    fc = L.call("GET", path, tok)[1]
    amount = round((f.get("price_paise") or 500_000_000) / 100)
    line = {"mode": "fixed", "rate": None, "amount": amount}
    L.call("PUT", path, tok, {"flat": line, "parking": None, "maintenance": None, "others": [], "version": fc.get("version")},
           hdr={"Idempotency-Key": uuid.uuid4().hex})  # fmt: skip
    return L.db.flats.find_one({"id": f["id"]}, {"_id": 0})


def priced_pool(L) -> list[dict]:
    """Available flats, each made bookable from a cost-ready template of its own project (lab copy)."""
    q = {"company_id": L.home, "status": "Available", "is_active": True, "bookable": {"$ne": False}}  # saleable share
    fl = list(L.db.flats.find(q, {"_id": 0}))
    tpl = {}
    for f in fl:  # a template from the flat's own tower, else from its project (lab copy: enough flats for 131 creates)
        if f.get("cost_ready") and f.get("price_paise") and f.get("saleable_sqft"):
            tpl.setdefault(f["block_id"], f)
            tpl.setdefault(f["project_id"], f)
    out = []
    for f in fl:
        t = tpl.get(f["block_id"]) or tpl.get(f["project_id"])
        if t and not (f.get("cost_ready") and f.get("price_paise") and f.get("saleable_sqft")):
            f = make_twin(L, t, f)
        elif not t:  # a project with no costed flat: the Owner sets its Flat cost on the website (as the suite does)
            f = cost_on_website(L, f)
        if f.get("cost_ready") and f.get("price_paise") and f.get("saleable_sqft"):
            out.append(f)
    R.shuffle(out)
    return out


def twin_flats(L, n):
    pool, pairs = priced_pool(L), []
    by = {}
    for f in pool:  # the same tower (construction stage, plans, charges) and the same count of own attached slots
        own = L.db.parking_slots.count_documents({"flat_id": f["id"], "is_active": True, "status": {"$ne": "Allotted"}})
        by.setdefault((f["block_id"], own), []).append(f)
    for g in by.values():
        pairs += [(g[i], make_twin(L, g[i], g[i + 1])) for i in range(0, len(g) // 2 * 2, 2)]
    R.shuffle(pairs)
    return pairs[:n]


def slot_pair(L, project_id):
    g = {}
    for x in L.db.parking_slots.find({"project_id": project_id, "status": "Available", "is_active": True,
                                      "flat_id": None}, {"_id": 0}):  # fmt: skip
        g.setdefault((x.get("type"), x.get("level"), x.get("price")), []).append(x["id"])
    return next((v[:2] for v in g.values() if len(v) >= 2), None)


def twin_customers(L, i):
    name = f"Bk Twin {i:02d} {R.choice(['Rao', 'Das', 'Iyer'])}"
    ids = []
    for _ in range(2):
        _, js, _ = L.call(
            "POST", "/api/customers", L.tok["owner"], {"full_name": name, "phone": f"9{uuid.uuid4().int % 10**9:09d}"}
        )
        ids.append(js)
    return ids


def inputs(L, i, f, plans, users):
    p = f["price_paise"] // 100
    b = {"booking_date": (date.today() - timedelta(days=i % 3)).isoformat(), "plan_acceptance_mode": "In person"}
    pr = {"p5": 0}
    if i % 4 == 1:
        pr |= {"discount_mode": "total", "discount_total": 50000}
        b["discount_reason"] = "festival offer"
    if i % 3 == 2:
        pr |= {"p5": int(p * 0.2 // 1000 * 1000)}
    if i % 5 == 3:
        pr |= {"cash_in_agreement": "include"}
    b["price"] = pr
    if plans.get(f["block_id"]) and i % 2 == 0:
        b["payment_plan_id"] = R.choice(plans[f["block_id"]])
    if i % 6 == 4:
        b["co_applicants"] = [{"name": "Co Twin", "relation": "Spouse"}]
    if i % 7 == 5:
        b |= {"broker_name": "Prime Realty", "remarks": "twin remark"}
    if i % 8 == 6:
        b["sales_user_id"] = users["sales"]
    return b


def twins(L, n=40) -> dict:
    res, plans = {"inputs": 0, "booked": 0, "differences": [], "refusals_equal": 0}, {}
    for f in L.db.flats.find({"company_id": L.home, "status": "Available"}, {"block_id": 1, "project_id": 1}):
        if f["block_id"] not in plans:
            q = {
                "project_id": f["project_id"],
                "is_active": True,
                "$or": [{"block_id": f["block_id"]}, {"block_id": None}],
            }
            ids = [a["payment_plan_id"] for a in L.db.payment_plan_assignments.find(q, {"payment_plan_id": 1})]
            plans[f["block_id"]] = [
                p["id"] for p in L.db.payment_plans.find({"id": {"$in": ids}, "is_active": True}, {"id": 1})
            ]
    users = {"sales": L.user("sales")["id"]}
    for i, (fw, fa) in enumerate(twin_flats(L, n)):
        cw, ca = twin_customers(L, i)
        who = "sales" if i % 5 == 0 else "owner"
        body = inputs(L, i, fw, plans, users)
        if i % 10 == 8:  # lead conversion: an open lead of the customer is converted by the booking
            for c, k in ((cw, "w"), (ca, "a")):
                _, ld, _ = L.web("/leads", "owner", {"name": c["full_name"], "phone": c["phone"],
                                                     "project_id": fw["project_id"], "source": "Walk-in"})  # fmt: skip
                body = {**body, f"lead_{k}": ld["id"]}
        if i % 5 == 2:  # an extra parking slot chosen in the wizard (two free slots alike: type, level, price)
            pair = slot_pair(L, fw["project_id"])
            if pair:
                body = {**body, "slot_w": pair[0], "slot_a": pair[1]}
        if i % 9 == 7:  # a flat held for this customer first (the website), then booked
            res["held"] = res.get("held", 0) + 1
            for f, c in ((fw, cw), (fa, ca)):
                L.web(
                    "/inventory/status",
                    who,
                    {
                        "flat_ids": [f["id"]],
                        "status": "Hold",
                        "hold_days": 2,
                        "for_customer_id": c["id"],
                        "note": "for twin",
                    },
                )
        since = datetime.now(UTC).isoformat()
        per = {k: body.pop(k) for k in ("lead_w", "lead_a", "slot_w", "slot_a") if k in body}
        bw_ = {**body, "flat_id": fw["id"], "customer_id": cw["id"]}
        ba_ = {**body, "flat_id": fa["id"], "customer_id": ca["id"]}
        if "lead_w" in per:
            bw_["lead_id"], ba_["lead_id"] = per["lead_w"], per["lead_a"]
        if "slot_w" in per:
            bw_["parking_slot_ids"], ba_["parking_slot_ids"] = [per["slot_w"]], [per["slot_a"]]
        st_w, w, _ = L.web("/bookings", who, bw_)
        st_a, a, _ = L.app("/bookings", who, ba_)
        res["inputs"] += 1
        if st_w != 201 or st_a != 201:
            same = st_w == st_a and w.get("code") == a.get("code")
            res["refusals_equal"] += same
            k = f"{st_w} {w.get('code')} {str(w.get('detail'))[:60]}"
            res.setdefault("refusals", {})[k] = res.setdefault("refusals", {}).get(k, 0) + 1
            if not same:
                res["differences"].append(f"#{i} {st_w}/{st_a} {str(w)[:150]} | {str(a)[:150]}")
            continue
        res["booked"] += 1
        settle(
            L, since, w["id"], a["id"], fw["id"], fa["id"], cw["id"], ca["id"]
        )  # after-commit letters / notifications land
        m = {
            a["id"]: w["id"],
            a["booking_number"]: w["booking_number"],
            fa["id"]: fw["id"],
            fa["flat_number"]: fw["flat_number"],
            fa["block_id"]: fw["block_id"],
            ca["id"]: cw["id"],
            ca["customer_code"]: cw["customer_code"],
            ca["phone"]: cw["phone"],
        }
        bw, ba = (
            L.db.bookings.find_one({"id": w["id"]}, {"_id": 0}),
            L.db.bookings.find_one({"id": a["id"]}, {"_id": 0}),
        )
        if "slot_w" in per:
            m[per["slot_a"]] = per["slot_w"]
            sn = {
                x["id"]: x["number"] for x in L.db.parking_slots.find({"id": {"$in": [per["slot_w"], per["slot_a"]]}})
            }
            m[sn[per["slot_a"]]] = sn[per["slot_w"]]
            res["parking"] = res.get("parking", 0) + 1
        if "lead_w" in per:
            res["lead_conversions"] = res.get("lead_conversions", 0) + 1
        if bw.get("lead_id") and ba.get("lead_id"):
            m[ba["lead_id"]] = bw["lead_id"]
        tw, ta = tied(L, w["id"], fw["id"], cw["id"], since), tied(L, a["id"], fa["id"], ca["id"], since)
        for k in TIED:
            res.setdefault("rows_compared", {}).setdefault(k, 0)
            res["rows_compared"][k] += len(tw[k])
        for x, y in zip(tw["demands"], ta["demands"], strict=False):  # gap-free demand numbers: twins take two
            m |= {y["id"]: x["id"], y.get("demand_number") or "-": x.get("demand_number") or "-"}
        for x, y in zip(tw["generated_documents"], ta["generated_documents"], strict=False):
            m |= {y["id"]: x["id"], str(y.get("number") or "-"): str(x.get("number") or "-")}
        req = [x for x in ta["audit_logs"] if isinstance(x.get("after"), dict) and x["action"] != "document.generated"]
        if strip_via(ta["audit_logs"]) != len(req):  # document.generated: the background letter worker, not the request
            res["differences"].append(f"#{i} not every app audit row has via")
        d = diffs(norm(w, {}), norm(a, m), "answer")
        d += diffs(
            norm(L.db.bookings.find_one({"id": w["id"]}, {"_id": 0}), {}),
            norm(L.db.bookings.find_one({"id": a["id"]}, {"_id": 0}), m),
            "booking",
        )
        d += diffs(
            norm(
                L.db.flats.find_one(
                    {"id": fw["id"]}, {"_id": 0, "status": 1, "booking_id": 1, "hold": 1, "version": 1}
                ),
                {},
            ),
            norm(
                L.db.flats.find_one(
                    {"id": fa["id"]}, {"_id": 0, "status": 1, "booking_id": 1, "hold": 1, "version": 1}
                ),
                m,
            ),
            "flat",
        )
        for n_ in TIED:
            x, y = norm(tw[n_], {}), norm(ta[n_], m)
            d += diffs(x, y, n_) if len(x) == len(y) else [f"{n_}: {len(x)} ≠ {len(y)} rows"]
        res["differences"] += [f"#{i} {x}" for x in d]
    return res


def settle(L, since, *ids):
    """Wait until the rows tied to both twins stop growing (the background letter worker, ≤ 15 s)."""
    bw, ba, fw, fa, cw, ca = ids
    last = None
    for _ in range(30):
        now = [len(v) for t in (tied(L, bw, fw, cw, since), tied(L, ba, fa, ca, since)) for v in t.values()]
        if now == last and now[: len(TIED)] == now[len(TIED) :]:
            return
        last = now
        time.sleep(0.5)


def gap_check(L, since) -> dict:
    """Q-1470: the booking and demand numbers made in this run (website and app, failures mixed in): unique, no gap from the first
    to the last of them (the copy's older history has its own, pre-existing gaps)."""
    made, every = {}, {}
    for coll, k, at in (("bookings", "booking_number", "created_at"), ("demands", "demand_number", "posted_at")):
        for b in L.db[coll].find({"company_id": L.home, k: {"$type": "string"}}, {k: 1, at: 1}):  # forms: the BK no.
            pre, n = b[k].rsplit("-", 1)
            every.setdefault(pre, []).append(int(n))
            if str(b.get(at)) >= since:
                made.setdefault(pre, []).append(int(n))
    out = {}
    for pre, v in made.items():
        lo, hi = min(v), max(v)
        inside = [x for x in every[pre] if lo <= x <= hi]
        out[pre] = {"made": len(v), "first": lo, "last": hi, "unique": len(set(inside)) == len(inside),
                    "gaps": sorted(set(range(lo, hi + 1)) - set(inside))[:10]}  # fmt: skip
    return out


def races(L, n=100) -> dict:
    flats = priced_pool(L)
    cust = [c["id"] for c in L.db.customers.find({"company_id": L.home, "is_active": True}, {"id": 1}).limit(200)]
    out = {"races": 0, "one_booking": 0, "losers": {}, "bad": []}
    for i, f in enumerate(flats[:n]):
        body = {
            "flat_id": f["id"],
            "customer_id": R.choice(cust),
            "booking_date": date.today().isoformat(),
            "price": {"p5": 0},
        }
        bar, got = threading.Barrier(2), {}
        L.unlock("owner"), L.unlock("sales")

        def go(name, fn, bar=bar, got=got):
            bar.wait()
            got[name] = fn()

        if i % 2 == 0:
            p = [
                ("owner", lambda b=body: L.app("/bookings", "owner", b, pin=False)[:2]),
                ("sales", lambda b=body: L.app("/bookings", "sales", b, pin=False)[:2]),
            ]
        else:
            p = [
                ("app", lambda b=body: L.app("/bookings", "sales", b, pin=False)[:2]),
                ("web", lambda b=body: L.web("/bookings", "owner", b)[:2]),
            ]
        ts = [threading.Thread(target=go, args=x) for x in p]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        won = [k for k, (st, _) in got.items() if st == 201]
        out["races"] += 1
        if len(won) == 1 and L.db.bookings.count_documents({"flat_id": f["id"], "status": {"$ne": "Cancelled"}}) == 1:
            out["one_booking"] += 1
        else:
            out["bad"].append([f["flat_number"], {k: [st, js.get("code")] for k, (st, js) in got.items()}])
        for k, (st, js) in got.items():
            if k not in won:
                out["losers"][f"{st} {js.get('code')}"] = out["losers"].get(f"{st} {js.get('code')}", 0) + 1
    return out


def replays(L) -> dict:
    flats = priced_pool(L)
    cust = L.db.customers.find_one({"company_id": L.home, "is_active": True})["id"]
    out = {"keys": 0, "per_key": [], "statuses": {}}
    for i, f in enumerate(flats[:20]):
        k, body, ans = (
            uuid.uuid4().hex,
            {"flat_id": f["id"], "customer_id": cust, "booking_date": date.today().isoformat(), "price": {"p5": 0}},
            [],
        )
        L.unlock("owner")
        if i % 2:
            ts = [
                threading.Thread(
                    target=lambda a=ans, b=body, k=k: a.append(L.app("/bookings", "owner", b, k, pin=False)[:2])
                )
                for _ in range(10)
            ]
            for t in ts:
                t.start()
            for t in ts:
                t.join()
        else:
            ans = [L.app("/bookings", "owner", body, k, pin=False)[:2] for _ in range(10)]
        out["keys"] += 1
        out["per_key"].append(L.db.bookings.count_documents({"flat_id": f["id"]}))
        for st, js in ans:
            out["statuses"][f"{st} {js.get('code', '')}".strip()] = (
                out["statuses"].get(f"{st} {js.get('code', '')}".strip(), 0) + 1
            )
    return out


def pin_and_rights(L) -> dict:
    f = L.db.flats.find_one(
        {"company_id": L.home, "status": "Available", "is_active": True, "cost_ready": True}, {"_id": 0}
    )
    cust = L.db.customers.find_one({"company_id": L.home, "is_active": True})["id"]
    body = {"flat_id": f["id"], "customer_id": cust, "booking_date": date.today().isoformat(), "price": {"p5": 0}}
    L.db.owner_app_links.update_many({"id": {"$in": [L.link_id("owner")]}}, {"$unset": {"pin_ok_at": ""}})
    no_pin = L.app("/bookings", "owner", body, pin=False)[:2]
    L.unlock("owner")
    L.db.owner_app_links.update_one(
        {"id": L.link_id("owner")}, {"$set": {"pin_ok_at": datetime.now(UTC) - timedelta(seconds=130)}}
    )
    old = L.app("/bookings", "owner", body, pin=False)[:2]
    st_w, w, _ = L.web("/bookings", "accounts", body)
    st_a, a, _ = L.app("/bookings", "accounts", body)
    return {
        "no_pin": [no_pin[0], no_pin[1].get("code")],
        "old_pin": [old[0], old[1].get("code")],
        "no_right": [st_w, w.get("code"), st_a, a.get("code"), w.get("detail") == a.get("detail")],
        "written": L.db.bookings.count_documents({"flat_id": f["id"]}),
    }


def lock(L) -> dict:
    """JRN-909 + in flight: 10 creates sent, the company locked while they run; each booking whole or absent."""
    import os

    lk, ul = "482915", "7391046285"
    tok = L.call("POST", "/api/auth/staff/login", body={"code": L.code, "phone": L.phone["owner"], "pin": PIN})[1][
        "access_token"
    ]
    if not L.call("GET", "/api/emergency-lock", tok)[1].get("set"):
        L.call(
            "PUT",
            "/api/emergency-lock",
            tok,
            {"password": os.environ["OWNER_BOOTSTRAP_PASSWORD"], "lock_code": lk, "unlock_code": ul},
        )
    flats = priced_pool(L)
    cust = L.db.customers.find_one({"company_id": L.home, "is_active": True})["id"]
    got = []

    def one(f, i):
        b = {"flat_id": f["id"], "customer_id": cust, "booking_date": date.today().isoformat(), "price": {"p5": 0}}
        who = ("owner", "sales")[i] if i < 2 else None  # two phones (a PIN each) and eight website creates in flight
        got.append([f["id"], (L.app("/bookings", who, b, pin=False) if who else L.web("/bookings", "owner", b))[0]])

    L.unlock("owner"), L.unlock("sales")
    n = min(10, len(flats) - 1)  # the copy's last bookable flats after 100 races + 20 replay keys
    assert n >= 4, len(flats)
    ts = [threading.Thread(target=one, args=(f, i)) for i, f in enumerate(flats[:n])]
    for t in ts:
        t.start()
    time.sleep(0.15)
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": lk})
    for t in ts:
        t.join()
    time.sleep(2)
    L.unlock("owner")
    st, js, _ = L.call(
        "POST",
        S + "/bookings",
        L.key["owner"],
        {"flat_id": flats[n]["id"], "customer_id": cust, "booking_date": date.today().isoformat(), "price": {"p5": 0}},
        hdr={"Idempotency-Key": uuid.uuid4().hex},
    )
    locked_written = L.db.bookings.count_documents({"flat_id": flats[n]["id"]})
    L.call("POST", "/api/auth/staff/login", body={"code": "", "phone": "", "pin": ul})
    time.sleep(3)
    whole = absent = partial = 0
    for fid, _ in got:
        b = L.db.bookings.find_one({"flat_id": fid}, {"_id": 0, "id": 1})
        f = L.db.flats.find_one({"id": fid}, {"_id": 0, "status": 1, "booking_id": 1})
        if b and f["booking_id"] == b["id"] and L.db.ledger_entries.count_documents({"booking_id": b["id"]}):
            whole += 1
        elif not b and f["status"] == "Available" and not f.get("booking_id"):
            absent += 1
        else:
            partial += 1
    return {
        "locked": [st, js.get("code")],
        "locked_written": locked_written,
        "in_flight": {"sent": n, "whole": whole, "absent": absent, "partial": partial},
        "statuses": sorted(s for _, s in got),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--part", required=True, choices=["twins", "races"])
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    L = BookLab(a.base, a.db)
    L.db.users.update_many({"pin_phone": {"$regex": "^90000000"}}, {"$unset": {"pin_phone": ""}})
    L.people(("owner", "accounts", "sales"))
    L.db.owner_app_links.update_many(
        {"device_id": {"$regex": "^bka3c-"}, "status": "linked"}, {"$set": {"status": "unlinked"}}
    )
    L.key = {w: L.link(w, f"bka3c-{w}-{uuid.uuid4().hex[:4]}") for w in ("owner", "sales", "accounts")}
    L.link_id = lambda w: L.db.owner_app_links.find_one({"device_id": {"$regex": f"^bka3c-{w}-"}, "status": "linked"})[
        "id"
    ]
    t0, out = time.time(), {}
    since = datetime.now(UTC).isoformat()
    if a.part == "twins":
        out["twins"] = twins(L)
        out["pin_and_rights"] = pin_and_rights(L)
    else:
        out["races"] = races(L)
        out["replays"] = replays(L)
        out["lock"] = lock(L)
    out["gap"] = gap_check(L, since)
    out["website_claims_on_app_paths"] = L.db.idempotency_claims.count_documents(
        {"path": {"$regex": "^/api/owner-app/"}, "created_at": {"$gte": datetime.fromtimestamp(t0 - 5, UTC)}}
    )
    out["seconds"] = round(time.time() - t0)
    Path(a.out).write_text(json.dumps(out, indent=1, default=str))
    print(
        json.dumps({k: v for k, v in out.items() if k != "twins"}, default=str)[:3000],
        (out.get("twins") or {}).get("differences", [])[:20],
        {k: v for k, v in (out.get("twins") or {}).items() if k != "differences"},
    )


if __name__ == "__main__":
    main()
