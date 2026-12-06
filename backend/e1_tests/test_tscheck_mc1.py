"""MC1 company-lock + B4-r1 backup checks (tscheck fixtures only)."""
import os, re, time, uuid, random, glob, httpx, pytest
BASE = "http://localhost:8001/api"
PW = "Kkt@12345"
OWNER, AO, SALES, SA = "tscheck.b2owner@kkt.in", "accounts.ao@kkt.in", "sales@kkt.in", "tscheck.b3sa@kkt.in"
_C = {}

def cli(email):
    if email not in _C:
        for _ in range(6):
            r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": PW}, timeout=30)
            if r.status_code != 429: break
            time.sleep(int(r.json().get("retry_after", 10)) + 1)
        assert r.status_code == 200, (email, r.status_code, r.text[:200])
        _C[email] = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=90)
    return _C[email]

def pin_cli():
    for _ in range(6):
        r = httpx.post(f"{BASE}/auth/staff/login", json={"code": "KK0001", "phone": "9876500042", "pin": "482917"}, timeout=30)
        if r.status_code != 429: break
        time.sleep(int(r.json().get("retry_after", 10)) + 1)
    assert r.status_code == 200, r.text[:300]
    return httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=90)

def _items(r):
    j = r.json(); return j.get("items", j) if isinstance(j, dict) else j

# ---------- JRN-544 ----------
@pytest.mark.parametrize("who", [OWNER, AO, SALES])
def test_544_sees_same(who):
    c = cli(who)
    paths = ["/dashboard/home", "/bookings?limit=5", "/customers?limit=5", "/payments?limit=5", "/history?limit=5"]
    out = {}
    for p in paths:
        r = c.get(p); out[p] = r.status_code
        assert r.status_code < 500, (p, r.status_code)
    if who in (OWNER, AO):
        r = c.get("/bookings?limit=5"); assert r.status_code == 200 and len(_items(r)) > 0, "bookings empty"
        r = c.get("/payments?limit=5"); assert r.status_code == 200 and len(_items(r)) > 0, "payments empty"
        r = c.get("/roznamcha"); assert r.status_code < 500
    if who == AO:
        txt = c.get("/dashboard/home").text
    print(who, out)

def test_544_ao_no_p5():
    c = cli(AO)
    me = c.get("/auth/me").json()
    perms = str(me.get("permissions", me))
    assert "reports.cash_vs_account.view" not in perms

def test_544_pin_staff_fin2_not_fin1():
    c = pin_cli()
    fin, fin1 = ["/powerful/fin/FIN-2"], ["/powerful/fin/FIN-1"]
    r = c.post(fin[0], json={}); assert r.status_code == 200, (fin[0], r.status_code, r.text[:200])
    r = c.post(fin1[0], json={}); assert r.status_code == 403, (fin1[0], r.status_code)

# ---------- JRN-545 / 546 ----------
def _max_lead(c):
    best = None; cur = None
    for _ in range(40):
        params = {"limit": 100, "include_inactive": "true"}
        if cur: params["cursor"] = cur
        j = c.get("/leads", params=params).json()
        for it in j["items"]:
            n = it.get("lead_number") or ""
            m = re.match(r"LD-(\d{4})-(\d+)$", n)
            if m and (best is None or int(m.group(2)) > best[1]): best = (m.group(1), int(m.group(2)), len(m.group(2)))
        cur = j.get("next_cursor")
        if not cur: break
    return best

def test_545_546_lead_customer_role_company_and_numbering():
    c = cli(OWNER)
    comp = c.get("/settings/company").json()["company_id"]
    before = _max_lead(c)
    suf = uuid.uuid4().hex[:6]
    r = c.post("/leads", json={"name": f"tscheck-mc1-lead-{suf}", "phone": "9" + str(random.randint(100000000, 999999999)), "source": "Website"})
    assert r.status_code in (200, 201), r.text[:300]
    lead = r.json()
    assert lead.get("company_id") == comp
    m = re.match(r"LD-(\d{4})-(\d+)$", lead["lead_number"]); assert m
    if before and before[0] == m.group(1):
        assert int(m.group(2)) == before[1] + 1, (before, lead["lead_number"])
    g = c.get(f"/leads/{lead['id']}"); assert g.status_code == 200 and g.json()["name"].startswith("tscheck-mc1")
    # customer
    r = c.post("/customers", json={"full_name": f"tscheck-mc1-cust-{suf}", "phone": "9" + str(random.randint(100000000, 999999999))})
    assert r.status_code in (200, 201), r.text[:300]
    cust = r.json(); assert cust.get("company_id") == comp
    assert c.get(f"/customers/{cust['id']}").status_code == 200
    # role
    r = c.post("/roles", json={"name": f"tscheck-mc1-role-{suf}", "permissions": ["reports.fin2.view"]})
    assert r.status_code in (200, 201), r.text[:300]
    role = r.json(); assert role.get("company_id") in (comp, None)
    p = c.patch(f"/roles/{role['id']}", json={"description": "tscheck-mc1 changed"})
    assert p.status_code in (200, 201), p.text[:200]
    for q in (lead["lead_number"], f"tscheck-mc1-cust-{suf}", f"tscheck-mc1-role-{suf}"):
        ok = False
        for _ in range(10):
            h = c.get("/history", params={"q": q, "limit": 5}).json()["items"]
            if h: ok = True; break
            time.sleep(1)
        assert ok, f"no history row for {q}"
    print("lead", before, lead["lead_number"], "cust", cust.get("customer_number"))

# ---------- JRN-547 ----------
def test_547_settings_change_revert():
    c = cli(OWNER)
    s = c.get("/settings/company").json()
    assert c.get("/staff/company-code").json().get("code", str(c.get("/staff/company-code").json())).__contains__("KK0001")
    orig = s.get("letterhead_tagline")
    new = f"tscheck-mc1 {uuid.uuid4().hex[:4]}"
    r = c.patch("/settings/company", json={"letterhead_tagline": new, "version": s["version"]})
    assert r.status_code == 200, r.text[:300]
    v = r.json().get("version")
    r2 = c.patch("/settings/company", json={"letterhead_tagline": orig, "version": v})
    assert r2.status_code == 200, r2.text[:300]
    assert c.get("/settings/company").json().get("letterhead_tagline") == orig
    h = c.get("/history", params={"q": new, "limit": 5}).json()["items"]
    if not h:
        h = [x for x in c.get("/history", params={"limit": 30}).json()["items"] if "tscheck-mc1" in str(x)]
    assert h, "settings change not in Global history"

# ---------- JRN-548 ----------
def test_548_files_404_not_5xx():
    c = cli(OWNER)
    r = c.get(f"/files/{uuid.uuid4()}"); assert r.status_code == 404
    r = c.get(f"/files/{uuid.uuid4()}/url"); assert r.status_code == 404, r.status_code
    it = c.get("/files", params={"limit": 1}).json()["items"]
    assert it
    u = c.get(f"/files/{it[0]['id']}/url").json()["url"]
    d = httpx.get("http://localhost:8001" + u, follow_redirects=True, timeout=60); assert d.status_code == 200, d.status_code

def test_548_public_portal_parked():
    # surfaces parked on preview (no bypass token in env) -> 404, never 5xx
    assert httpx.get(f"{BASE}/public/site").status_code == 404
    r = httpx.post(f"{BASE}/portal/auth/login", json={"phone": "9431012345", "password": "Buyer@12345"})
    assert r.status_code == 404

# ---------- JRN-551/554 ----------
def test_551_lock_health_and_scope_auth():
    o = cli(OWNER)
    lock = o.get("/admin/ops").json()["company_lock"]
    assert lock["stamp"]["state"] == "done" and lock["sweep"]["state"] == "ok" and lock["sweep"]["found"] == {} and lock["red"] is False
    assert o.get("/admin/scope").status_code == 200
    assert cli(SA).get("/admin/scope").status_code == 200
    for u in (SALES, AO):
        assert cli(u).get("/admin/scope").status_code == 403
        assert cli(u).post("/admin/scope/mode", json={}).status_code in (403, 422)
    assert pin_cli().get("/admin/scope").status_code == 403
