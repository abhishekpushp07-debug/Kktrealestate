"""JRN-557/558 empty company + own numbering; JRN-560 platform-only; cross-company A/B spot checks."""
import random, pytest, httpx
from _mc2 import post, BASE, A, B, company, cli, staff_cli, DB

PW = "Kkt@12345"


def kkt():
    r = post("/auth/login", {"email": "admin@kkt.in", "password": PW})
    assert r.status_code == 200
    return cli(r.json()["access_token"])


@pytest.fixture(scope="module")
def g():
    return cli(company()["token"])


def test_new_company_empty(g):
    for p in ["/projects", "/customers", "/bookings", "/leads", "/payments", "/notifications"]:
        r = g.get(p); assert r.status_code == 200, p
        own = company()["verify"]["user"]["company_id"]
        foreign = [x for x in r.json()["items"] if "tscheck" not in str(x) and x.get("company_id", own) != own]
        assert foreign == [], (p, str(foreign)[:200])
    users = g.get("/users").json()["items"]
    assert all("kkt.in" not in (u.get("email") or "") for u in users)
    h = g.get("/history").json()
    assert "kkt.in" not in str(h) and "KKT" not in str(h)[:20000].replace("kkt-test", "")


def test_kkt_names_and_ids_not_found(g):
    k = kkt()
    b = k.get("/bookings", params={"page_size": 1}).json()["items"][0]
    cust = k.get("/customers", params={"page_size": 1}).json()["items"][0]
    s = g.get("/search", params={"q": cust["full_name"]})
    assert s.status_code in (200, 422) and s.json().get("groups", []) == []
    s2 = g.get("/search", params={"q": b.get("booking_number") or b.get("number")})
    assert s2.json().get("groups", []) == []
    assert g.get(f"/bookings/{b['id']}").status_code == 404
    doc = DB.documents.find_one({"company_id": {"$ne": company()["verify"]["user"]["company_id"]}}, {"id": 1})
    if doc:
        assert g.get(f"/documents/{doc['id']}/download").status_code in (403, 404)


def test_first_numbers_and_kkt_unchanged(g):
    k = kkt()
    kc_before = k.get("/customers", params={"page_size": 1}).json()["items"][0]
    suf = random.randint(100, 999)
    p = g.post("/projects", json={"name": f"tscheck Gamma Proj {suf}", "code": f"TG{suf}"})
    assert p.status_code in (200, 201), p.text[:300]
    c = g.post("/customers", json={"full_name": f"tscheck Gamma Cust {suf}", "phone": "9" + str(random.randint(10**8, 10**9 - 1))})
    assert c.status_code in (200, 201), c.text[:300]
    l = g.post("/leads", json={"name": f"tscheck Gamma Lead {suf}", "phone": "9" + str(random.randint(10**8, 10**9 - 1))})
    assert l.status_code in (200, 201), l.text[:300]
    # first of each series in this company (one per series created by this test file run on a fresh company)
    custs = g.get("/customers").json()["items"]; leads = g.get("/leads").json()["items"]
    cc = sorted(x.get("customer_code") or x.get("code") for x in custs)
    lc = sorted(x.get("lead_number") or x.get("code") or x.get("number") for x in leads)
    assert cc[0].endswith("0001"), cc
    assert lc[0].endswith("0001"), lc
    kc_after = k.get("/customers", params={"page_size": 1}).json()["items"][0]
    assert kc_before["id"] == kc_after["id"]  # KKT untouched by our inserts


@pytest.mark.parametrize("path", ["/admin/ops", "/admin/backups", "/admin/scope", "/admin/reseed/status"])
def test_platform_only_403(g, path):
    r = g.get(path)
    assert r.status_code == 403 and "PLATFORM_ONLY" in r.text, (path, r.status_code)


def test_kkt_platform_controls_still_work():
    k = kkt()
    assert k.get("/admin/ops").status_code == 200
    assert k.get("/admin/backups").status_code == 200


def test_cross_company_a_b():
    a = staff_cli(A["code"], A["phone"], A["pin"])
    b = staff_cli(B["code"], B["phone"], B["pin"])
    ac = a.get("/customers").json()["items"]; bc = b.get("/customers").json()["items"]
    assert ac and bc
    an, bn = ac[0]["full_name"], bc[0]["full_name"]
    for me, other, oname in [(a, b, bn), (b, a, an)]:
        for p in ["/customers", "/projects", "/leads", "/notifications", "/history"]:
            assert oname not in me.get(p).text, p
        assert me.get("/search", params={"q": oname}).json().get("groups") == []
        assert "admin@kkt.in" not in me.get("/history").text
    assert a.get(f"/customers/{bc[0]['id']}").status_code == 404
    assert b.get(f"/customers/{ac[0]['id']}").status_code == 404
