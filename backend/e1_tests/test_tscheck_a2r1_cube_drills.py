import json, os, uuid, httpx
from conftest import BASE, _pw
from _a2 import login, cus, cdrill, walk, P5_RE, PAN_RE, AADHAAR_RE
MARK = "/app/backend/e1_tests/tscheck_a2r1_nowaiver_user.json"
def dr(c, code, i): return cdrill(c, code, "score" if len(i) == 1 else "cube", i)
def test_cus2_score_and_cubes_drill():
    for who in ("admin@kkt.in", "accounts.ao@kkt.in"):
        c = login(who); d = cus(c, "CUS-2"); t = d["totals"]
        for s in "ABCDE":
            x = dr(c, "CUS-2", s); assert x["count"] == t[f"score_{s}"] == len(x["rows"]), (who, s, x["count"], t)
            assert all(r["score"] == s and r["_d"]["link"].startswith("/customers/") for r in x["rows"])
        o = dr(c, "CUS-2", "ontime")["rows"]
        assert sum(r["bills_due"] for r in o) == t["bills_due"] and sum(r["on_time"] for r in o) == t["on_time"], who
        l = dr(c, "CUS-2", "late")["rows"]
        assert round(sum(r["late_days"] for r in l) / max(1, sum(r["late"] for r in l))) == t["avg_days_late"], who
        b = dr(c, "CUS-2", "bounced")["rows"]; assert sum(r["bounces"] for r in b) == t["bounced"], who
def test_cus3_cus4_cubes():
    for who in ("admin@kkt.in", "accounts.ao@kkt.in"):
        c = login(who); t = cus(c, "CUS-3")["totals"]
        n = dr(c, "CUS-3", "now"); assert n["count"] == t["call_now"] and sum(r["overdue"] for r in n["rows"]) == t["call_now_amount"], who
        w = dr(c, "CUS-3", "week"); assert w["count"] == t["this_week"] and sum(r["due_soon"] for r in w["rows"]) == t["this_week_amount"], who
        assert dr(c, "CUS-3", "watch")["count"] == t["watch"] and dr(c, "CUS-3", "promises")["count"] == t["promises"]
        t4 = cus(c, "CUS-4")["totals"]; p = dr(c, "CUS-4", "pct")["rows"]
        assert len(p) == t4["bookings"] and round(100 * sum(r["present"] for r in p) / sum(r["required"] for r in p)) == t4["complete_pct"]
        assert dr(c, "CUS-4", "kyc")["count"] == t4["missing_kyc"] and dr(c, "CUS-4", "docs")["count"] == t4["missing_docs"]
        dd = dr(c, "CUS-4", "days")["rows"]; assert round(sum(r["days_pending"] for r in dd) / len(dd)) == t4["avg_days_pending"]
def test_cus5_cubes_admin_and_account_only():
    a = login("admin@kkt.in"); t = cus(a, "CUS-5")["totals"]
    assert dr(a, "CUS-5", "cancel")["count"] == t["cancellations"] and dr(a, "CUS-5", "transfers")["count"] == t["transfers"]
    assert sum(r["refund_owed"] for r in dr(a, "CUS-5", "owed")["rows"]) == t["refunds_owed"]
    assert sum(r["refund_paid"] for r in dr(a, "CUS-5", "paid")["rows"]) == t["refunds_paid"]
    assert sum(r["forfeited"] for r in dr(a, "CUS-5", "forfeit")["rows"]) == t["forfeited"]
    wv = dr(a, "CUS-5", "waivers"); assert wv["count"] == t["waivers_n"] and sum(r["amount"] for r in wv["rows"]) == t["waivers"]
    o = login("accounts.ao@kkt.in"); to = cus(o, "CUS-5")["totals"]
    assert o.post("/powerful/cus/CUS-5/drill", json={"by": "cube", "id": "forfeit", "filters": {}}).status_code == 403
    for k, tk in (("owed", "refunds_owed"), ("paid", "refunds_paid")):
        x = dr(o, "CUS-5", k); assert sum((r.get("amount") or r.get("refund_owed") or r.get("refund_paid") or 0) for r in x["rows"]) == to[tk], (k, x["rows"])
    for k in ("cancel", "owed", "paid", "transfers", "waivers"):
        for p, s in walk(dr(o, "CUS-5", k)):
            assert not P5_RE.search(s) and not PAN_RE.search(s) and not AADHAAR_RE.search(s), (k, p, s)
        for r in dr(o, "CUS-5", k)["rows"]:
            assert not ({"deal", "received", "forfeited"} & set(r)), (k, r)
def test_waivers_drill_403_without_waiver_register():
    a = login("admin@kkt.in")
    if os.path.exists(MARK): m = json.load(open(MARK))
    else:
        rs = a.get("/roles").json(); rs = rs["items"] if isinstance(rs, dict) else rs
        base = [r for r in rs if r["name"] == "Accounts (Account only)"][0]
        perms = [p for p in base["permissions"] if p != "reports.waiver_register.view"]
        sfx = uuid.uuid4().hex[:6]
        r = a.post("/roles", json={"name": f"tscheck-a2r1-nowaiver-{sfx}", "permissions": perms}); assert r.status_code < 300, r.text[:300]
        email = f"tscheck-a2r1-{sfx}@kkt.in"
        u = a.post("/users", json={"name": f"tscheck a2r1 {sfx}", "email": email, "password": _pw(), "role_id": r.json()["id"]}); assert u.status_code < 300, u.text[:300]
        m = {"role_id": r.json()["id"], "user_id": u.json().get("id"), "email": email}; json.dump(m, open(MARK, "w"))
    tok = httpx.post(f"{BASE}/auth/login", json={"email": m["email"], "password": _pw()}, timeout=30).json()["access_token"]
    c = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + tok}, timeout=120)
    d = c.post("/powerful/cus/CUS-5", json={"filters": {}}); assert d.status_code == 200, d.text[:200]
    assert not d.json().get("waivers"), d.json().get("waivers")
    assert c.post("/powerful/cus/CUS-5/drill", json={"by": "cube", "id": "waivers", "filters": {}}).status_code == 403
    assert c.post("/powerful/cus/CUS-5/drill", json={"by": "cube", "id": "cancel", "filters": {}}).status_code == 200
