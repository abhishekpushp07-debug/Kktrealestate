"""Phase CX lab (scratch copy only): JRN-607/609…620 through the API against the SitePe stand-in, Q-219/220 grep, Q-221 role
matrix, Q-222 call counter, Q-223 BillPe's own server time. Needs: the CX server (KEY set) on --api, a second CX server with
no key on --api-nokey, the stand-in on --standin, the scratch DB name (never the preview).
python tools/lab/cx_lab.py --db kkt_cx_lab --api http://127.0.0.1:8045 --api-nokey http://127.0.0.1:8046 \
    --standin http://127.0.0.1:8097 --key-file /root/cx_lab/key --logs /root/cx_lab/srv.log,/root/cx_lab/srv_nokey.log --out F.json"""

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time

import requests
from pymongo import MongoClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from tools import _env  # noqa: E402

BYPASS = {"X-Rate-Limit-Bypass": os.environ.get("LOGIN_RATE_LIMIT_BYPASS_TOKEN", "kkt-test-bypass-local")}
COPY = {
    "key_refused": "SitePe did not accept BillPe's key. Ask the Owner for a new key.",
    "closed": "SitePe has closed Site Reports for now.",
    "no_site": "SitePe has no site for KKT yet.",
    "no_report": "None of your Site Reports is turned on at SitePe yet. Ask the Owner.",
    "setup": "Site Reports setup needs a fix. Ask the Owner.",
    "busy": "Too many opens this minute. Please try again in a minute.",
    "down": "SitePe is not answering. Please try again later.",
    "no_key": "Site Reports is not connected yet. Ask the Owner to connect SitePe.",
}
ROLE_USERS = {"Project Admin": "projectadmin@kkt.in", "Accounts": "accounts@kkt.in", "Marketing": "marketing@kkt.in",
              "Sales": "sales@kkt.in", "Site Engineer": "siteengineer@kkt.in", "Employee": "employee@kkt.in"}  # fmt: skip


def main():
    ap = argparse.ArgumentParser()
    for a in ("--db", "--api", "--api-nokey", "--standin", "--key-file", "--logs", "--out"):
        ap.add_argument(a, required=True)
    x = ap.parse_args()
    if x.db == _env.PREVIEW_DB or not x.db.startswith("kkt_cx"):
        raise SystemExit(f"REFUSED: scratch DB only, not {x.db!r}")
    _env.bind_db(x.db)
    env = os.environ
    pw, owner_mail = _env.TEST_PASSWORD, "tscheck.b2owner@kkt.in"
    key = open(x.key_file).read().strip()
    m = MongoClient(env["MONGO_URL"])[x.db]
    home = m.platform_settings.find_one({"key": "home_company_id"})["value"]
    S, A, rep = x.standin, x.api + "/api", {"checks": {}}
    seen_bodies: list[str] = []  # every API answer this lab read, for the key grep

    def ok(name, cond, info=None):
        rep["checks"][name] = {"pass": bool(cond), **({"info": info} if info is not None else {})}
        print(
            ("PASS " if cond else "FAIL ") + name,
            "" if info is None else json.dumps(info, default=str)[:300],
            flush=True,
        )

    def call(method, path, h=None, base=A, **kw):
        r = requests.request(method, base + path, headers={**BYPASS, **(h or {})}, timeout=60, **kw)
        seen_bodies.append(r.text + json.dumps(dict(r.headers)))
        return r

    def login(mail):
        r = call("POST", "/auth/login", json={"email": mail, "password": pw})
        assert r.status_code == 200, (mail, r.text[:200])
        return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["user"]

    def calls():
        return requests.get(S + "/lab/calls", timeout=10).json()["calls"]

    def opens():
        return [c for c in calls() if c["path"] == "open-link"]

    def stand(**kw):
        requests.post(S + "/lab/set", json=kw, timeout=10)

    requests.post(S + "/lab/reset", timeout=10)
    ho, _ = login(owner_mail)
    roles = {r["name"]: r for r in call("GET", "/roles", ho, params={"page_size": 200}).json()["items"]}

    # JRN-618 · REQ-1117: before any check, the built-in 15 (a fresh lab)
    cat = call("GET", "/site-reports/catalog", ho).json()
    ok("JRN-618 built-in 15 before the first check", cat["source"] == "built_in" and len(cat["reports"]) == 15
       and any(r["name"] == "Universal Book (monthly PDF)" for r in cat["reports"]), [r["id"] for r in cat["reports"]])  # fmt: skip

    # JRN-611 · REQ-1101/1102: every existing role starts at No access; Owner / Super Admin always All
    st = {n: call("GET", f"/site-reports/roles/{r['id']}", ho).json() for n, r in roles.items()}
    bad = [n for n, s in st.items() if (s["mode"] != "all") if n == "Super Admin"] + [
        n for n, s in st.items() if n != "Super Admin" and s["mode"] != "none"
    ]
    me_owner = call("GET", "/site-reports/me", ho).json()
    hs, _ = login("admin@kkt.in")
    me_super = call("GET", "/site-reports/me", hs).json()
    hidden = {mail: call("GET", "/site-reports/me", login(mail)[0]).json()["allowed"] for mail in ROLE_USERS.values()}
    ok("JRN-611 every role No access, Owner/Super Admin All", not bad and me_owner["mode"] == "all" and me_super["mode"] == "all"
       and not any(hidden.values()), {"roles": len(st), "bad": bad, "others_allowed": hidden})  # fmt: skip

    # JRN-616 · REQ-1114: Check connection
    out = call("POST", "/site-reports/settings/check", ho).json()
    hist = m.audit_logs.find_one({"company_id": home, "action": "site_reports.check"}, sort=[("created_at", -1)])
    ok("JRN-616 Check connection: Connected, address, N On, history row", out["label"] == "Connected" and out["address"] == S
       and out["reports_on"] == 14 and out["checked_at"] and hist and hist["after"]["title"] == "SitePe connection checked", out)  # fmt: skip

    # JRN-613 / REQ-1100 · JRN-612: no access, and single reports with 0 ticks → 403, SitePe not called
    he, _ = login("employee@kkt.in")
    n0 = len(opens())
    r1 = call("POST", "/site-reports/open", he)
    call("PUT", f"/site-reports/roles/{roles['Employee']['id']}", ho, json={"mode": "some", "reports": []})
    me0 = call("GET", "/site-reports/me", he).json()
    r2 = call("POST", "/site-reports/open", he)
    ok("JRN-612/613 no access & 0 ticks: 403, 0 SitePe calls", r1.status_code == 403 and r2.status_code == 403 and not me0["allowed"]
       and len(opens()) == n0, [r1.status_code, r2.status_code, me0])  # fmt: skip

    # JRN-609: Accountant role, 3 ticks; the request carries exactly that, no phone / e-mail
    acc = roles.get("Accountant") or call("POST", "/roles", ho, json={"name": "Accountant", "description": "CX lab",
                                                                    "permissions": ["masters.project.view"]}).json()  # fmt: skip
    pm = roles.get("Project Manager") or call("POST", "/roles", ho, json={"name": "Project Manager", "description": "CX lab",
                                                                         "permissions": ["masters.project.view"]}).json()  # fmt: skip
    for mail, role in (("support@kkt.in", acc), ("sales2@kkt.in", pm)):
        u = m.users.find_one({"company_id": home, "email": mail}, {"_id": 0, "id": 1, "version": 1})
        r = call("PATCH", f"/users/{u['id']}", ho, json={"role_id": role["id"], "version": u.get("version", 1)})
        assert r.status_code == 200, r.text[:300]
    call(
        "PUT",
        f"/site-reports/roles/{acc['id']}",
        ho,
        json={"mode": "some", "reports": ["current-status", "site-cost", "cash-day-book"]},
    )
    ha, ua = login("support@kkt.in")
    r = call("POST", "/site-reports/open", ha)
    body = opens()[-1]["body"]
    change = m.audit_logs.find_one(
        {"company_id": home, "action": "role.site_reports", "entity_id": acc["id"]}, sort=[("created_at", -1)]
    )
    press = m.audit_logs.find_one(
        {"company_id": home, "action": "site_reports.open", "user_id": ua["id"]}, sort=[("created_at", -1)]
    )
    ok("JRN-609 Accountant: role + 3 ids, nothing else; history before → after and the press", r.status_code == 200
       and body == {"staff_name": ua["name"][:80], "role": "Accountant", "reports": ["cash-day-book", "current-status", "site-cost"]}
       and change and change["before"]["site_reports"]["mode"] == "none" and change["after"]["site_reports"]["mode"] == "some"
       and press and press["after"]["reports_sent"] == 3 and press["after"]["result"] == 200, {"body": body})  # fmt: skip

    # JRN-610: All → no reports field
    call("PUT", f"/site-reports/roles/{pm['id']}", ho, json={"mode": "all"})
    hp, _ = login("sales2@kkt.in")
    r = call("POST", "/site-reports/open", hp)
    ok(
        "JRN-610 Project Manager All: no reports field",
        r.status_code == 200 and "reports" not in opens()[-1]["body"],
        opens()[-1]["body"],
    )

    # Q-221: 6 roles × 3 settings
    stand(per_minute=10000)
    miss = []
    for name, mail in ROLE_USERS.items():
        h, _u = login(mail)
        for mode, ids in (("none", []), ("all", []), ("some", ["work-programme", "real-stock-status"])):
            call("PUT", f"/site-reports/roles/{roles[name]['id']}", ho, json={"mode": mode, "reports": ids})
            n = len(opens())
            r = call("POST", "/site-reports/open", h)
            got = opens()[n:]
            if mode == "none":
                good = r.status_code == 403 and not got
            elif mode == "all":
                good = r.status_code == 200 and len(got) == 1 and "reports" not in got[0]["body"]
            else:
                good = r.status_code == 200 and len(got) == 1 and got[0]["body"].get("reports") == sorted(ids)
            if not good:
                miss.append([name, mode, r.status_code, [g["body"] for g in got]])
        call("PUT", f"/site-reports/roles/{roles[name]['id']}", ho, json={"mode": "none"})
    ok("Q-221 role matrix 6 × 3: 0 requests differ from the role's setting", not miss, {"differ": miss})

    # JRN-617 · REQ-1116: SitePe drops "ledger"
    call("PUT", f"/site-reports/roles/{acc['id']}", ho, json={"mode": "some", "reports": ["ledger", "site-cost"]})
    stand(drop=["ledger"])
    call("POST", "/site-reports/settings/check", ho)
    view = call("GET", f"/site-reports/roles/{acc['id']}", ho).json()
    r = call("POST", "/site-reports/open", ha)
    ok("JRN-617 ledger removed at SitePe: marked, never sent, not refused", view["removed"] == ["ledger"] and r.status_code == 200
       and opens()[-1]["body"].get("reports") == ["site-cost"], {"view": view, "body": opens()[-1]["body"]})  # fmt: skip
    stand(drop=[])
    call("POST", "/site-reports/settings/check", ho)

    # JRN-615 · Q-226 (server copy): each SitePe answer → the exact English
    got = []
    for answer, want, status in (("revoked", "key_refused", 424), ("closed", "closed", 424), ("no_site", "no_site", 424),
                                 ("no_report", "no_report", 424), ("bad_id", "setup", 424), ("busy", "busy", 429),
                                 ("error", "down", 424), ("hang", "down", 424)):  # fmt: skip
        stand(answer=answer)
        t = time.time()
        r = call("POST", "/site-reports/open", ho)
        secs = round(time.time() - t, 1)
        msg = r.json().get("detail") if r.headers.get("content-type", "").startswith("application/json") else ""
        got.append({"answer": answer, "status": r.status_code, "shown": msg, "want": COPY[want], "secs": secs,
                    "retry_after": r.headers.get("retry-after"), "pass": r.status_code == status and msg == COPY[want]})  # fmt: skip
    stand(answer="ok")
    rep["jrn615"] = got
    rows = list(m.audit_logs.find({"company_id": home, "action": "site_reports.refused"}, {"_id": 0, "after": 1}))
    ok("JRN-615 exact copy for 403×3, 400, 429, 5xx, timeout (≈15 s)", all(g["pass"] for g in got)
       and next(g for g in got if g["answer"] == "hang")["secs"] < 17, got)  # fmt: skip
    ok(
        "JRN-615 each refusal wrote 'Site Reports refused (reason)'",
        len(rows) >= len(got) and all(r["after"]["title"].startswith("Site Reports refused (") for r in rows),
    )

    # JRN-614 · REQ-1105: no key → the copy, SitePe not called, Settings "Not connected"
    hn = {
        "Authorization": "Bearer "
        + requests.post(
            x.api_nokey + "/api/auth/login", json={"email": owner_mail, "password": pw}, headers=BYPASS, timeout=30
        ).json()["access_token"]
    }
    n = len(calls())
    r = call("POST", "/site-reports/open", hn, base=x.api_nokey + "/api")
    sts = call("GET", "/site-reports/settings", hn, base=x.api_nokey + "/api").json()
    ok("JRN-614 no key: copy shown, 0 SitePe calls, Settings Not connected", r.status_code == 424 and r.json()["detail"] == COPY["no_key"]
       and len(calls()) == n and sts["label"] == "Not connected", [r.status_code, r.json().get("detail"), sts["label"]])  # fmt: skip

    # JRN-607: every press a fresh, different link
    urls = []
    for _ in range(3):
        urls.append(call("POST", "/site-reports/open", ho).json()["site_reports_url"])
    ok("JRN-607 three presses → three different links", len(set(urls)) == 3)

    # Q-223: BillPe's own server time per press (total − SitePe's answer), 50 presses
    own = []
    for _ in range(50):
        r = call("POST", "/site-reports/open", ho)
        sp = dict(re.findall(r"(\w+);dur=([\d.]+)", r.headers.get("server-timing", "")))
        own.append(float(sp.get("total", 0)) - float(sp.get("sitepe", 0)))
        urls.append(r.json()["site_reports_url"])
    own.sort()
    p95 = own[int(0.95 * (len(own) - 1))]
    rep["q223"] = {
        "n": len(own),
        "p50_ms": round(statistics.median(own), 1),
        "p95_ms": round(p95, 1),
        "max_ms": round(own[-1], 1),
    }
    ok("Q-223 own server time p95 ≤ 150 ms (plan ≤ 50)", p95 <= 150, rep["q223"])

    # Q-222 / JRN-619 (server side): a non-home company gets 404 on every route; SitePe is never called
    r = requests.post(
        f"{A}/auth/staff/login",
        json={"code": "TS7101", "phone": "9876571001", "pin": "582913"},
        headers=BYPASS,
        timeout=30,
    )
    ht = {"Authorization": f"Bearer {r.json()['access_token']}"}
    own_role = m.roles.find_one({"company_id": r.json()["user"]["company_id"]}, {"_id": 0, "id": 1})["id"]
    n = len(calls())
    routes = [("GET", "/site-reports/me"), ("POST", "/site-reports/open"), ("GET", "/site-reports/settings"),
              ("POST", "/site-reports/settings/check"), ("GET", "/site-reports/catalog"), ("GET", f"/site-reports/roles/{own_role}"),
              ("PUT", f"/site-reports/roles/{own_role}"), ("GET", f"/site-reports/roles/{roles['Accounts']['id']}")]  # fmt: skip
    st = {f"{mt} {p}": call(mt, p, ht, json={"mode": "all"} if mt == "PUT" else None).status_code for mt, p in routes}
    ok(
        "JRN-619 / Q-222 non-home company: 404 on every route, 0 SitePe calls",
        set(st.values()) == {404} and len(calls()) == n,
        st,
    )
    ok(
        "Q-222 people without access: 0 SitePe calls",
        rep["checks"]["JRN-612/613 no access & 0 ticks: 403, 0 SitePe calls"]["pass"],
    )

    # JRN-620 · Q-219 / Q-220: the key, "spk_", every url and code — DB dump, logs, ops / metrics rings, history, API answers
    for o in opens():
        if o.get("url"):
            urls.append(o["url"])
    urls = sorted(set(urls))
    codes = [u.split("c=", 1)[1] for u in urls]
    dump = subprocess.run(
        ["mongodump", "--quiet", "--uri", env["MONGO_URL"], "--db", x.db, "--archive"], capture_output=True, check=True
    ).stdout
    logs = b"".join(open(f, "rb").read() for f in x.logs.split(","))
    ops = (call("GET", "/admin/ops", hs).text + call("GET", "/metrics", hs).text).encode()
    hist = call("GET", "/history", ho, params={"page_size": 200}).text.encode()
    answers = "".join(
        b for b in seen_bodies if "site_reports_url" not in b
    ).encode()  # an open answer hands its url to the browser
    places = {"db_dump": dump, "logs": logs, "ops_metrics": ops, "history": hist, "api_answers": answers}
    found = {k: {"key": v.count(key.encode()), "spk_": v.count(b"spk_"),
                 "urls": sum(v.count(u.encode()) for u in urls), "codes": sum(v.count(c.encode()) for c in codes)} for k, v in places.items()}  # fmt: skip
    rep["q219_q220"] = {"urls": len(urls), "bytes": {k: len(v) for k, v in places.items()}, "found": found}
    ok("Q-219 key / spk_ found 0 times", all(f["key"] == 0 and f["spk_"] == 0 for f in found.values()), found)
    ok(
        "Q-220 one-time urls / codes found 0 times",
        all(f["urls"] == 0 and f["codes"] == 0 for f in found.values()),
        found,
    )
    rep["PASS"] = all(c["pass"] for c in rep["checks"].values())
    rep["stand_in_calls"] = len(calls())
    json.dump(rep, open(x.out, "w"), indent=1, default=str)
    print("PASS" if rep["PASS"] else "FAIL", flush=True)
    return 0 if rep["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main())
