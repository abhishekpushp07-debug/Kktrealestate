"""MC2-r3 Company created row (Owner) + MC3 isolation fixes (API) + KKT unchanged. Uses the public preview URL."""
import os, json, re, time, uuid
import httpx
import pytest

BASE = os.environ.get("REACT_APP_BACKEND_URL") or open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
API = BASE.rstrip("/") + "/api"
CACHE = os.path.join(os.path.dirname(__file__), "tscheck_mc2r3_company.json")
A = ("TS7101", "9876571001", "582913")
B = ("TS7202", "9876572002", "582913")


def _post(path, body, token=None):
    h = {"Authorization": "Bearer " + token} if token else {}
    for _ in range(6):
        r = httpx.post(API + path, json=body, headers=h, timeout=60)
        if r.status_code != 429:
            return r
        time.sleep(int((r.json() or {}).get("retry_after", 10)) + 1)
    return r


_tok = {}


def staff(code, phone, pin):
    k = (code, phone)
    if k not in _tok:
        r = _post("/auth/staff/login", {"code": code, "phone": phone, "pin": pin})
        assert r.status_code == 200, r.text[:300]
        _tok[k] = r.json()["access_token"]
    return httpx.Client(base_url=API, headers={"Authorization": "Bearer " + _tok[k]}, timeout=90)


def kkt():
    if "kkt" not in _tok:
        r = _post("/auth/login", {"email": "admin@kkt.in", "password": "Kkt@12345"})
        assert r.status_code == 200, r.text[:300]
        _tok["kkt"] = r.json()["access_token"]
    return httpx.Client(base_url=API, headers={"Authorization": "Bearer " + _tok["kkt"]}, timeout=90)


def items(r):
    d = r.json()
    return d if isinstance(d, list) else (d.get("items") or d.get("rows") or d.get("results") or [])


# --- MC2-r3: Company created row has Owner (company created through the /signup UI this iteration) ---
def test_mc2r3_company_created_row_has_owner():
    c = json.load(open(CACHE))
    g = staff(c["code"], c["phone"], c["pin"])
    row = [i for i in items(g.get("/history", params={"limit": 100})) if i.get("action") == "Company created"][0]
    ch = {x["label"]: x["new"] for x in row["changes"]}
    assert ch.get("Company code") == c["code"], ch
    assert ch.get("Owner") == c["full"], ch
    assert ch.get("State") == "Bihar", ch
    assert row["record"]["label"] == c["name"]
    d = g.get(f"/history/{row['id']}")
    assert d.status_code == 200
    t = d.text
    assert c["code"] in t and c["full"] in t and "masked" not in t
    assert c["pin"] not in t and "pin_hash" not in t.lower() and "token" not in t.lower()


# --- MC3: tenant Super Admin cannot reach platform metrics ---
@pytest.mark.parametrize("who", [A, B])
def test_mc3_metrics_403_for_tenant(who):
    r = staff(*who).get("/metrics")
    assert r.status_code == 403, r.text[:200]


# --- MC3: integrity report is company-scoped ---
@pytest.mark.parametrize("fresh", [False, True])
def test_mc3_integrity_report_own_data(fresh):
    g = staff(*A)
    r = g.get("/admin/integrity-report", params={"fresh": "true"} if fresh else {})
    assert r.status_code == 200, r.text[:200]
    t = r.text
    d = r.json()
    print("INTEGRITY", fresh, json.dumps(d)[:600])
    own = [b for b in items(g.get("/bookings", params={"limit": 100})) if b.get("status") == "Active"]  # report checks Active bookings only
    assert d.get("bookings_checked") is not None
    assert d["bookings_checked"] <= 5 and d["bookings_checked"] == len(own), (d.get("bookings_checked"), len(own))
    assert not re.search(r"BK-2526-3\d{3}|BK-2627-3\d{3}", t), "KKT booking number leaked"


# --- MC3: cross-company ids / random ids give 404/422, not 500 ---
def test_mc3_random_id_errors():
    g = staff(*A)
    r1 = g.post(f"/notifications/{uuid.uuid4()}/read", json={})
    r2 = g.post(f"/projects/{uuid.uuid4()}/apply-plans-to-all", json={})
    r3 = g.post(f"/catalogues/{uuid.uuid4()}/reorder", json={"ids": []})
    assert (r1.status_code, r2.status_code, r3.status_code) == (404, 404, 422), (r1.text[:150], r2.text[:150], r3.text[:150])


# --- MC3 isolation (API side of the UI smoke): A cannot see B or KKT customers/bookings, and vice versa ---
@pytest.mark.parametrize("me,other", [(A, B), (B, A)])
def test_mc3_lists_and_search_isolated(me, other):
    g, o, k = staff(*me), staff(*other), kkt()
    mine_c = items(g.get("/customers", params={"limit": 100}))
    mine_b = items(g.get("/bookings", params={"limit": 100}))
    oth_c = items(o.get("/customers", params={"limit": 100}))
    oth_b = items(o.get("/bookings", params={"limit": 100}))
    kkt_b = items(k.get("/bookings", params={"limit": 20}))
    assert mine_c and oth_c and kkt_b
    my_ids = {x["id"] for x in mine_c} | {x["id"] for x in mine_b}
    assert not (my_ids & ({x["id"] for x in oth_c} | {x["id"] for x in oth_b} | {x["id"] for x in kkt_b}))
    leaks = []
    for x in oth_c[:5] + [kb.get("customer_name") and {"name": kb["customer_name"]} for kb in kkt_b[:3]]:
        if not x:
            continue
        q = (x.get("name") or x.get("full_name") or "").split()[0:2]
        if not q:
            continue
        s = g.get("/search", params={"q": " ".join(q)})
        if s.status_code == 200 and json.dumps(s.json().get("groups")).find(" ".join(q)) >= 0:
            leaks.append((" ".join(q), s.text[:200]))
    for bk in oth_b[:3] + kkt_b[:3]:
        num = bk.get("booking_number") or bk.get("number")
        if num:
            s = g.get("/search", params={"q": num})
            got = {i.get("id") for grp in (s.json().get("groups") or []) for i in grp.get("items", [])}
            if bk["id"] in got:  # numbers repeat per company; compare ids
                leaks.append((num, s.text[:200]))
            r = g.get(f"/bookings/{bk['id']}")
            if r.status_code == 200:
                leaks.append(("direct " + num, r.status_code))
    assert not leaks, leaks


# --- KKT unchanged ---
def test_kkt_metrics_200_and_bookings_load():
    k = kkt()
    assert k.get("/metrics").status_code == 200
    b = items(k.get("/bookings", params={"limit": 5}))
    assert b
    assert k.get(f"/bookings/{b[0]['id']}").status_code == 200
