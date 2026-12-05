"""phase-oa1 lab (scratch copy only): JRN-632…648, Q-235 secrets grep, Q-236 brute force + IP limit, Q-237 revoke speed.
python tools/lab/oa1_lab.py --base http://127.0.0.1:8051 --db kkt_oa1_lab --out F.json"""

import argparse
import itertools
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
V1, ADM = "/api/owner-app/v1", "/api/owner-app/admin"
BY = {"x-rate-limit-bypass": "kkt-test-bypass-local"}
PIN = "582913"
IPS = itertools.count(1)
SECRETS: list[str] = []
R = {"checks": [], "revoke_ms": []}


def ip():
    n = next(IPS)
    return {"X-Forwarded-For": f"10.77.{n // 250}.{n % 250 + 1}, 10.0.0.1, 10.0.0.2"}


def check(name, ok, info=""):
    R["checks"].append({"name": name, "ok": bool(ok), "info": str(info)[:300]})
    print(("PASS " if ok else "FAIL ") + name, "" if ok else info, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from tools._env import bind_db

    bind_db(a.db)
    from pymongo import MongoClient

    from services.staff_auth import hash_pin

    db = MongoClient(os.environ["MONGO_URL"], maxPoolSize=4)[a.db]
    B = a.base

    def call(m, path, tok=None, body=None, hdr=None):
        h = {**(hdr or {}), **({"Authorization": "Bearer " + tok} if tok else {})}
        r = requests.request(m, B + path, json=body, headers=h, timeout=60)
        return r.status_code, (r.json() if "json" in r.headers.get("content-type", "") else {}), r

    owner_email = os.environ["OWNER_BOOTSTRAP_EMAIL"].lower()
    owner = db.users.find_one({"email": owner_email})
    home = owner["company_id"]
    kkt = db.companies.find_one({"id": home})
    code = kkt["company_code"]
    people = {"owner": owner, "admin": db.users.find_one({"email": "admin@kkt.in"}),
              "accounts": db.users.find_one({"email": "accounts@kkt.in"}),
              "partner": db.users.find_one({"email": "projectadmin@kkt.in"})}  # fmt: skip
    phones = {}
    for i, (k, u) in enumerate(people.items()):  # lab DB only: give each a B3 staff PIN login
        phones[k] = f"90000000{i + 1:02d}"
        db.users.update_one({"id": u["id"]}, {"$set": {"pin_phone": phones[k], "pin_hash": hash_pin(PIN), "pin_temp": False,
                                                      "pin_failed": 0, "pin_locked_until": None, "is_active": True}})  # fmt: skip
    SECRETS.append(PIN)
    mint = subprocess.run([sys.executable, "tools/mint_test_session.py", "--email", owner_email, "--minutes", "120", "--reason", "oa1 lab"],
                          capture_output=True, text=True, env={**os.environ, "DB_NAME": a.db})  # fmt: skip
    rt = json.loads(mint.stdout[mint.stdout.index("{") :])["kkt_rt"]
    otok = requests.post(B + "/api/auth/refresh", json={"refresh_token": rt}, headers=BY, timeout=60).json()[
        "access_token"
    ]
    atok = requests.post(B + "/api/auth/login", json={"email": "admin@kkt.in", "password": os.environ["TEST_PASSWORD"]},
                         headers=BY, timeout=60).json()["access_token"]  # fmt: skip
    ttok = requests.post(B + "/api/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"}, headers=BY,
                         timeout=60).json()["access_token"]  # fmt: skip

    def ask(who, dev, name, pin=PIN, hdr=None):
        st, js, r = call("POST", V1 + "/link", body={"company_code": code, "phone": phones[who], "pin": pin, "device_id": dev,
                                                     "device_name": name}, hdr=hdr or ip())  # fmt: skip
        if js.get("poll_secret"):
            SECRETS.append(js["poll_secret"])
        return st, js, r

    def lid_of(dev):
        return db.owner_app_links.find_one({"device_id": dev}, sort=[("asked_at", -1)])["id"]

    def link_ok(who, dev, name):
        st, js, _ = ask(who, dev, name)
        assert st == 200, (st, js)
        st2, _, _ = call("POST", f"{ADM}/links/{lid_of(dev)}/approve", otok)
        st3, k, _ = call("GET", V1 + "/link", js["poll_secret"])
        SECRETS.append(k.get("token", ""))
        return js["poll_secret"], k.get("token"), (st, st2, st3)

    # JRN-632 / 633
    st, js, _ = ask("owner", "dev-owner-pixel-0001", "Owner Pixel")
    check(
        "JRN-632 link asked → pending + poll secret",
        st == 200 and js.get("state") == "pending" and js.get("poll_secret"),
        (st, js),
    )
    s1, j1, _ = call("GET", V1 + "/link", js["poll_secret"])
    check("JRN-632 poll while pending → 401 LINK_PENDING", s1 == 401 and j1.get("code") == "LINK_PENDING", (s1, j1))
    s, lst, _ = call("GET", ADM + "/links", otok)
    check(
        "JRN-632 Settings list shows the pending request",
        s == 200 and any(p["device_name"] == "Owner Pixel" for p in lst["pending"]),
        lst,
    )
    check("JRN-632 history 'link asked'", db.audit_logs.count_documents({"action": "ownerapp.link_asked"}) >= 1)
    s, _, _ = call("POST", f"{ADM}/links/{lid_of('dev-owner-pixel-0001')}/approve", otok)
    p1, k1, _ = call("GET", V1 + "/link", js["poll_secret"])
    p2, k2, _ = call("GET", V1 + "/link", js["poll_secret"])
    okey = k1.get("token")
    SECRETS.append(okey or "")
    check(
        "JRN-633 first poll gets the key, second does not",
        s == 200 and p1 == 200 and okey and len(okey) >= 43 and p2 == 200 and "token" not in k2,
        (s, p1, p2, k2),
    )
    sm, me, _ = call("GET", V1 + "/me", okey)
    sl, lk, _ = call("GET", V1 + "/lock-state", okey)
    check(
        "JRN-633 /me = Owner, KKT; lock-state {locked:false}",
        sm == 200 and me["role"] == "Owner" and me["company"]["code"] == code and sl == 200 and lk == {"locked": False},
        (me, lk),
    )
    s, lst, _ = call("GET", ADM + "/links", otok)
    check(
        "JRN-633 phone under Linked phones; history approved",
        any(x["device_name"] == "Owner Pixel" for x in lst["linked"])
        and db.audit_logs.count_documents({"action": "ownerapp.approved"}) >= 1,
    )
    # JRN-634 / Q-236 lockout: 50 wrong tries on one phone (spread over IPs so only the PIN lock counts)
    answers = [ask("admin", f"dev-admin-brute-{i:04d}", "Brute", pin="111111")[0] for i in range(50)]
    sr, jr, _ = ask("admin", "dev-admin-brute-right", "Brute right")
    db_after = db.users.find_one({"id": people["admin"]["id"]})
    accepted = sum(1 for s_ in answers[5:] if s_ == 200) + (1 if sr == 200 else 0)
    check("JRN-634 wrong PINs get one refusal; locked after 5; right PIN refused while locked (Q-236 accepted after lock = 0)",
          answers[:4] == [401] * 4 and set(answers[4:]) <= {423} and sr == 423 and accepted == 0
          and db_after.get("pin_locked_until"), (answers[:8], sr))  # fmt: skip
    R["q236_pin_accepted_after_lock"] = accepted
    check("JRN-634 history shows the tries", db.audit_logs.count_documents({"action": "ownerapp.link_refused"}) >= 50)
    db.users.update_one(
        {"id": people["admin"]["id"]}, {"$set": {"pin_locked_until": None, "pin_failed": 0}}
    )  # lab: lift the lock
    # JRN-635: no permission
    n_before = db.owner_app_links.count_documents({})
    s, j, _ = ask("accounts", "dev-accounts-0001", "Accounts phone")
    check("JRN-635 role without ownerapp.link → same refusal, nothing created, history row",
          s == 401 and j.get("code") == "INVALID_CREDENTIALS" and db.owner_app_links.count_documents({}) == n_before
          and db.audit_logs.find_one({"action": "ownerapp.link_refused", "after.reason": "no Owner app access"}), (s, j))  # fmt: skip
    # JRN-636: the Owner ticks the permission for the partner role
    prole = db.roles.find_one({"id": people["partner"].get("role_id")}) or db.roles.find_one(
        {"id": {"$in": people["partner"].get("role_ids") or []}}
    )
    s, j, _ = call("PATCH", f"/api/roles/{prole['id']}", otok, {"permissions": sorted(set(prole["permissions"]) | {"ownerapp.phone.link"}),
                                                              "version": prole.get("version")})  # fmt: skip
    _, ptok, codes = link_ok("partner", "dev-partner-0001", "Partner phone")
    sm, me, _ = call("GET", V1 + "/me", ptok)
    check(
        "JRN-636 partner role ticked → partner links, own key, /me = partner",
        s == 200 and ptok and sm == 200 and me["name"] == people["partner"]["name"],
        (s, j, codes, me),
    )

    # JRN-637 revoke + Q-237 timing
    def timed(fn, tok):
        t = time.perf_counter()
        fn()
        s_, j_, _ = call("GET", V1 + "/me", tok)
        R["revoke_ms"].append(round((time.perf_counter() - t) * 1000))
        return s_ == 401 and j_.get("code") == "LINK_REVOKED"

    ok = timed(lambda: call("POST", f"{ADM}/links/{lid_of('dev-partner-0001')}/revoke", otok), ptok)
    check(
        "JRN-637 revoke → next call 401 LINK_REVOKED; history revoked",
        ok and db.audit_logs.count_documents({"action": "ownerapp.revoked"}) >= 1,
    )
    # JRN-638 unlink
    _, k, _ = link_ok("partner", "dev-partner-0002", "Partner phone 2")
    su, ju, _ = call("POST", V1 + "/unlink", k)
    sm, jm, _ = call("GET", V1 + "/me", k)
    s, lst, _ = call("GET", ADM + "/links", otok)
    check("JRN-638 unlink → ok, /me 401 LINK_REVOKED, gone from the list, history unlinked",
          su == 200 and ju == {"ok": True} and sm == 401 and jm.get("code") == "LINK_REVOKED"
          and not any(x["device_name"] == "Partner phone 2" for x in lst["linked"])
          and db.audit_logs.count_documents({"action": "ownerapp.unlinked"}) >= 1)  # fmt: skip
    # JRN-639 deactivate / permission loss (+ suspension, Q-237)
    _, k, _ = link_ok("partner", "dev-partner-0003", "Partner phone 3")
    ok1 = timed(lambda: db.users.update_one({"id": people["partner"]["id"]}, {"$set": {"is_active": False}}), k)
    db.users.update_one({"id": people["partner"]["id"]}, {"$set": {"is_active": True}})
    _, k, _ = link_ok("partner", "dev-partner-0004", "Partner phone 4")
    prole = db.roles.find_one({"id": prole["id"]})
    ok2 = timed(lambda: call("PATCH", f"/api/roles/{prole['id']}", otok, {"permissions": [p for p in prole["permissions"] if p != "ownerapp.phone.link"],
                                                                        "version": prole.get("version")}), k)  # fmt: skip
    check("JRN-639 deactivated → 401 LINK_REVOKED; permission removed → 401 LINK_REVOKED", ok1 and ok2, (ok1, ok2))
    _, k, _ = link_ok("admin", "dev-admin-0005", "Admin phone")
    ok3 = timed(lambda: db.companies.update_one({"id": home}, {"$set": {"status": "Suspended"}}), k)
    db.companies.update_one({"id": home}, {"$set": {"status": kkt.get("status") or "Active"}})
    check("Q-237 company suspended → 401 LINK_REVOKED", ok3)
    for i in range(16):  # Q-237: 20 cases in all (revoke / unlink / deactivate / suspend rotate)
        _, k, _ = link_ok("admin", f"dev-admin-q237-{i:03d}", f"Q237 {i}")
        kind = i % 4
        lid = lid_of(f"dev-admin-q237-{i:03d}")
        fn = [lambda lid=lid: call("POST", f"{ADM}/links/{lid}/revoke", otok), lambda k=k: call("POST", V1 + "/unlink", k),
              lambda: db.users.update_one({"id": people["admin"]["id"]}, {"$set": {"is_active": False}}),
              lambda: db.companies.update_one({"id": home}, {"$set": {"status": "Suspended"}})][kind]  # fmt: skip
        ok = timed(fn, k)
        db.users.update_one({"id": people["admin"]["id"]}, {"$set": {"is_active": True}})
        db.companies.update_one({"id": home}, {"$set": {"status": kkt.get("status") or "Active"}})
        check(f"Q-237 case {i + 5} refused on the next call", ok)
    R["q237_max_ms"] = max(R["revoke_ms"])
    check(
        "Q-237 every key refused within 1 s (next call)",
        len(R["revoke_ms"]) == 20 and R["q237_max_ms"] <= 1000,
        R["revoke_ms"],
    )
    # JRN-640 reject + expire
    _, j1, _ = ask("admin", "dev-admin-rej-1", "Reject me")
    _, j2, _ = ask("admin", "dev-admin-exp-1", "Expire me")
    call("POST", f"{ADM}/links/{lid_of('dev-admin-rej-1')}/reject", otok)
    old = (datetime.now(UTC) - timedelta(hours=25)).isoformat()
    db.owner_app_links.update_one(
        {"id": lid_of("dev-admin-exp-1")}, {"$set": {"asked_at": old}}
    )  # lab: the clock moved 25 h
    a1, b1, _ = call("GET", V1 + "/link", j1["poll_secret"])
    a2, b2, _ = call("GET", V1 + "/link", j2["poll_secret"])
    check("JRN-640 rejected and expired polls → 401 LINK_REVOKED; history rejected + expired",
          (a1, b1.get("code"), a2, b2.get("code")) == (401, "LINK_REVOKED", 401, "LINK_REVOKED")
          and db.audit_logs.count_documents({"action": "ownerapp.rejected"})
          and db.audit_logs.count_documents({"action": "ownerapp.expired"}), (a1, b1, a2, b2))  # fmt: skip
    # JRN-641 caps
    pend = [ask("admin", f"dev-admin-cap-{i}", f"Cap {i}")[0] for i in range(4)]
    n0 = db.owner_app_links.count_documents({})
    check(
        "JRN-641 a 4th pending request → 409, nothing created",
        pend[:3] == [200] * 3 and pend[3] == 409 and db.owner_app_links.count_documents({}) == n0,
        pend,
    )
    for i in range(3):
        call("POST", f"{ADM}/links/{lid_of(f'dev-admin-cap-{i}')}/reject", otok)
    for i in range(3):
        link_ok("admin", f"dev-admin-four-{i}", f"Four {i}")
    s4, j4, _ = ask("admin", "dev-admin-four-3", "Four 3")
    check(
        "JRN-641 a 4th linked phone → 409 with a plain reason",
        s4 == 409 and "3 linked phones" in j4.get("detail", ""),
        (s4, j4),
    )
    # JRN-642 one phone, one person
    _, kold, _ = link_ok("owner", "dev-shared-0001", "Shared phone")
    call("POST", f"{ADM}/links/{lid_of('dev-admin-four-0')}/revoke", otok)  # free one of admin's 3 linked slots
    _, knew, _ = link_ok("admin", "dev-shared-0001", "Shared phone")
    so, jo, _ = call("GET", V1 + "/me", kold)
    sn, jn, _ = call("GET", V1 + "/me", knew)
    check("JRN-642 second person on the same device → the old key ends, the new one works",
          so == 401 and jo.get("code") == "LINK_REVOKED" and sn == 200 and jn["name"] == people["admin"]["name"], (so, jo, sn, jn))  # fmt: skip
    # JRN-643 Super Admin read-only
    s, lst, _ = call("GET", ADM + "/links", atok)
    any_id = (lst.get("linked") or lst.get("pending") or [{"id": "x"}])[0]["id"]
    acts = [call("POST", f"{ADM}/links/{any_id}/{w}", atok)[0] for w in ("approve", "reject", "revoke")] + [
        call("PATCH", f"{ADM}/links/{any_id}", atok, {"device_name": "x"})[0]
    ]
    check(
        "JRN-643 Super Admin sees both lists, can_act false; acting → 403",
        s == 200 and lst["can_act"] is False and "pending" in lst and acts == [403] * 4,
        (s, acts),
    )
    # JRN-644 other company → 404 everywhere
    tsc = []
    for m, p in (("GET", ADM + "/links"), ("POST", ADM + "/links/x/approve"), ("POST", ADM + "/links/x/reject"), ("POST", ADM + "/links/x/revoke"),
                 ("PATCH", ADM + "/links/x"), ("GET", V1 + "/me"), ("GET", V1 + "/lock-state"), ("POST", V1 + "/unlink"), ("GET", V1 + "/link")):  # fmt: skip
        tsc.append(call(m, p, ttok, {"device_name": "x"} if m == "PATCH" else None)[0])
    st_, _, _ = call("POST", V1 + "/link", body={"company_code": "TS7101", "phone": "9876571001", "pin": "582913", "device_id": "dev-ts7101-0001",
                                                  "device_name": "TS phone"}, hdr=ip())  # fmt: skip
    tsc.append(st_)
    check("JRN-644 TS7101 → 404 on every owner-app route", tsc == [404] * len(tsc), tsc)
    # JRN-647 OA2 routes
    oa2 = [call("GET", V1 + p, okey)[0] for p in ("/catalog", "/reports/x", "/health")]
    check("JRN-647 catalog / reports / health → 404", oa2 == [404] * 3, oa2)
    # JRN-645 / Q-236 IP limit: 100 link requests in a minute from one IP
    one = {"X-Forwarded-For": "10.99.0.1, 10.0.0.1, 10.0.0.2"}
    res = [ask("admin", f"dev-ip-{i:03d}", "IP test", pin="000000", hdr=one) for i in range(100)]
    over = [r for r in res[10:]]
    served_over = sum(1 for s_, _, _ in over if s_ != 429)
    ra = [r.headers.get("Retry-After") for _, _, r in over]
    check("JRN-645 over 10 a minute → 429 SLOW_DOWN with Retry-After (Q-236 served over the limit = 0)",
          served_over == 0 and all(j.get("code") == "SLOW_DOWN" for _, j, _ in over) and all(ra), (served_over, ra[:3]))  # fmt: skip
    R["q236_served_over_ip_limit"] = served_over
    db.users.update_one({"id": people["admin"]["id"]}, {"$set": {"pin_locked_until": None, "pin_failed": 0}})
    # Q-235: 20 links counted, then a full grep (DB as written, logs, history, ops/metrics, responses)
    R["links_made"] = db.owner_app_links.count_documents(
        {"status": {"$ne": "pending"}, "key_hash": {"$type": "string"}}
    )
    R["secrets"] = len([s for s in SECRETS if s])
    Path(a.out).write_text(json.dumps(R, indent=1))
    Path(a.out + ".secrets").write_text("\n".join(s for s in SECRETS if s))  # lab only, removed after the grep
    print(json.dumps({k: v for k, v in R.items() if k != "checks"}))
    bad = [c["name"] for c in R["checks"] if not c["ok"]]
    print("FAILED:", bad if bad else "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
