"""phase-le1 lab (scratch copy only): JRN-1177…1181 and the SEC2-style /link rows (Q-1709): enumeration matrix 20 tries
per case with timing, the shared PIN lock both orders, cross-company, 422, and "a refused request links nothing".
Lab DB writes: PINs / emails of lab people, their links. python tools/lab/le1_lab.py --base URL --db DB --out F.json"""

import argparse
import json
import random
import statistics
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oa2_common import ADM, V1, Lab, ip

PIN, R = "582913", {}


def check(name, ok, info=""):
    R[name] = {"ok": bool(ok), "info": info}
    print(("PASS " if ok else "FAIL ") + name, str(info)[:300])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--base")
    a.add_argument("--db")
    a.add_argument("--out")
    o = a.parse_args()
    from tools._env import bind_db

    bind_db(o.db)  # the lab copy, before any app import (test_lab_db_guard)
    L = Lab(o.base, o.db)
    from services.staff_auth import hash_pin

    db, home, code = L.db, L.home, L.code
    h = hash_pin(PIN)
    sa = db.users.find_one({"company_id": home, "email": "admin@kkt.in"})
    sales_role = db.roles.find_one({"company_id": home, "name": "Sales"})["id"]
    tag = uuid.uuid4().hex[:5]

    def person(k, role=None, pin=True):
        doc = {**{k2: v for k2, v in sa.items() if k2 not in ("_id", "pin_hash", "pin_phone")}, "id": str(uuid.uuid4()),
               "name": f"le1 {k}", "email": f"le1.{k}.{tag}@kkt.in", "phone": f"97{random.randint(10**7, 10**8 - 1)}",
               "pin_failed": 0, "pin_locked_until": None, "pin_temp": False, "is_active": True}  # fmt: skip
        if pin:
            doc |= {"pin_hash": h, "pin_phone": doc["phone"]}
        if role:
            doc |= {"role_id": role, "role_ids": [role]}
        db.users.insert_one(doc)
        return doc

    boss, nopin, sales = person("boss"), person("nopin", pin=False), person("sales", sales_role)
    owner = L.owner
    db.users.update_one({"id": owner["id"]}, {"$set": {"pin_hash": h, "pin_temp": False, "pin_failed": 0, "pin_locked_until": None,
                                                       "pin_phone": owner.get("pin_phone") or "9876598001"}})  # fmt: skip
    owner = db.users.find_one({"id": owner["id"]})
    other = db.companies.find_one({"company_code": "TS7101"}) or db.companies.find_one({"id": {"$ne": home}})
    ouser = db.users.find_one({"company_id": other["id"], "pin_hash": {"$exists": True}, "is_active": True})

    def reset(u):
        db.users.update_one(
            {"id": u["id"]}, {"$set": {"pin_failed": 0, "pin_locked_until": None}, "$unset": {"pin_fail_since": 1}}
        )

    def link(**kw):
        body = {"pin": PIN, "device_id": f"le1-{uuid.uuid4().hex[:12]}", "device_name": "LE1 lab phone"} | kw
        t = time.perf_counter()
        st, js, r = L.call("POST", V1 + "/link", body=body, hdr=ip())
        return st, js, (time.perf_counter() - t) * 1000

    def shape(st, js):
        return (st, json.dumps({k: v for k, v in js.items() if k not in ("request_id", "error")}, sort_keys=True),
                json.dumps({k: v for k, v in (js.get("error") or {}).items() if k != "request_id"}, sort_keys=True))  # fmt: skip

    # ---- JRN-1177: the Owner by email (mixed case, spaces) → pending → card → approve → poll → key → /me
    st, js, _ = link(company_code=f" {code.lower()} ", email=f"  {owner['email'].upper()}  ")
    poll = js.get("poll_secret")
    otok = L.login("owner")
    _, card, _ = L.call("GET", ADM + "/links", otok)
    row = next((x for x in card.get("pending", []) if x.get("identifier") == owner["email"]), {})
    s2, _, _ = L.call("POST", f"{ADM}/links/{row.get('id')}/approve", otok)
    s3, got, _ = L.call("GET", V1 + "/link", poll)
    s4, me, _ = L.call("GET", V1 + "/me", got.get("token"))
    hist = list(db.audit_logs.find({"entity_id": row.get("id")}, {"_id": 0, "action": 1, "after": 1}))
    check("JRN-1177 email link → pending, card shows email + device, approve → key → /me",
          st == 200 and js.get("state") == "pending" and row.get("identified_by") == "email" and row.get("device_name") == "LE1 lab phone"
          and s2 == 200 and s3 == 200 and got.get("token") and s4 == 200 and me.get("user_id") == owner["id"],
          {"st": st, "card_row": {k: row.get(k) for k in ("person", "identified_by", "identifier", "device_name")},
           "approve": s2, "poll": s3, "me": s4})  # fmt: skip
    check("history records identified_by + identifier, never the PIN",
          hist and all(PIN not in json.dumps(x) for x in hist) and any((x.get("after") or {}).get("identifier") == owner["email"] for x in hist),
          [x["action"] for x in hist])  # fmt: skip

    # ---- Q-1709 / JRN-1178: 20 tries per case, interleaved; same status + body; median timing within one bucket
    links0 = db.owner_app_links.count_documents({})
    cases = {
        "unknown email": lambda: dict(company_code=code, email=f"nobody.{uuid.uuid4().hex[:6]}@kkt.in"),
        "email with no PIN": lambda: dict(company_code=code, email=nopin["email"]),
        "wrong PIN": lambda: dict(company_code=code, email=boss["email"], pin="000000"),
        "another company's code": lambda: dict(company_code=other["company_code"], email=boss["email"]),
        "no Owner-app right": lambda: dict(company_code=code, email=sales["email"]),
        "unknown code": lambda: dict(company_code="NOPE99", email=boss["email"]),
        "other company's person": lambda: dict(
            company_code=other["company_code"], email=(ouser or {}).get("email", "x@y.z")
        ),
    }
    seen, ms = {}, {k: [] for k in cases}
    for _ in range(20):
        for k, make in cases.items():
            reset(boss)
            st, js, t = link(**make())
            seen.setdefault(shape(st, js), []).append(k)
            ms[k].append(t)
    reset(boss)
    med = {k: round(statistics.median(v), 1) for k, v in ms.items()}
    p90 = {k: round(sorted(v)[17], 1) for k, v in ms.items()}
    shapes = [{"status": s[0], "body": s[1], "n": len(v)} for s, v in seen.items()]
    check(
        "Q-1709 one refusal: every wrong case, 20 tries each → identical status + body",
        len(seen) == 1 and shapes[0]["status"] == 401,
        shapes,
    )
    spread = max(med.values()) - min(med.values())
    check(
        "Q-1709 timing: case medians within one ±150 ms bucket",
        spread <= 150,
        {"median_ms": med, "p90_ms": p90, "spread_ms": round(spread, 1)},
    )
    check(
        "a refused request links nothing",
        db.owner_app_links.count_documents({}) == links0,
        db.owner_app_links.count_documents({}) - links0,
    )

    # ---- JRN-1179: the shared lock, both orders
    def lock_run(first, second, n1):
        reset(boss)
        seq = [
            link(company_code=code, **{first: boss[first if first == "email" else "phone"]}, pin="000000")[0]
            for _ in range(n1)
        ]
        seq += [
            link(company_code=code, **{second: boss[second if second == "email" else "phone"]}, pin="000000")[0]
            for _ in range(5 - n1)
        ]
        right = [link(company_code=code, email=boss["email"])[:2], link(company_code=code, phone=boss["phone"])[:2]]
        locked = db.users.find_one({"id": boss["id"]}).get("pin_locked_until")
        reset(boss)
        return seq, [(s, j.get("code")) for s, j in right], locked

    seq, right, locked = lock_run("email", "phone", 3)
    check(
        "JRN-1179 3 wrong by email + 2 by phone → locked; the right PIN refused on both paths",
        seq == [401] * 4 + [423] and right == [(423, "PIN_LOCKED")] * 2 and locked,
        {"seq": seq, "right": right},
    )
    seq, right, locked = lock_run("phone", "email", 3)
    check(
        "lock order reversed: 3 by phone + 2 by email → locked on both paths",
        seq == [401] * 4 + [423] and right == [(423, "PIN_LOCKED")] * 2 and locked,
        {"seq": seq, "right": right},
    )

    # ---- JRN-1180: the APK v2 phone body, exactly as 12.2.3
    st, js, _ = link(company_code=code, phone=boss["phone"])
    bad = link(company_code=code, phone=boss["phone"], pin="000000")
    reset(boss)
    oth = link(company_code=other["company_code"], phone=boss["phone"])
    check("JRN-1180 phone body: pending; wrong PIN → 401 phone wording; other company's code → 404 (as 12.2.3)",
          st == 200 and js.get("state") == "pending" and bad[0] == 401 and bad[1]["detail"] == "Company code, phone or PIN is wrong" and oth[0] == 404,
          {"st": st, "bad": bad[:2], "other": oth[0]})  # fmt: skip

    # ---- JRN-1181: both / neither → 422, plain words
    rows = [link(company_code=code, email=boss["email"], phone=boss["phone"]), link(company_code=code),
            link(company_code=code, email=" ", phone="")]  # fmt: skip
    check(
        "JRN-1181 both / neither → 422 with a plain message",
        all(r[0] == 422 and "email or your phone" in r[1]["detail"] for r in rows),
        [(r[0], r[1].get("detail")) for r in rows],
    )

    # ---- JRN-1182: openapi shows the email body
    spec = L.s.get(L.B + "/api/openapi.json", timeout=60).json()
    props = spec["components"]["schemas"]["LinkIn"]["properties"]
    check(
        "JRN-1182 /api/openapi.json LinkIn has email + phone (optional) + pin",
        {"email", "phone", "pin"} <= set(props),
        sorted(props),
    )

    db.users.delete_many({"id": {"$in": [boss["id"], nopin["id"], sales["id"]]}})
    json.dump(R, open(o.out, "w"), indent=1, default=str)
    print(f"{sum(1 for v in R.values() if v['ok'])}/{len(R)} pass")


main()
