"""SEC1 (JRN-1092 / JRN-1093): one-project person in TS7202.

Fixture (idempotent, TS7202 only, via website APIs):
  role  "tscheck-sec1-scope role" (all non-admin permissions)
  user  tscheck-sec1-scope@tscheck.in scoped to Q02H2 ONLY.
"Other project" = Q02H1 (holds waiver WV-2627-0001, demands)."""
import time, uuid, datetime
import httpx, pytest

B = "http://localhost:8001/api"
Q1 = "9b4fcdbc-2ffd-4a2e-bba0-603fb961c2d5"  # other project
Q2 = "865079ee-7a88-456e-b725-bf5c2e1b14bd"  # own project
WAIVER_Q1 = "b271fbe9-dc69-42d5-8445-dff6f84a278a"
EMAIL = "tscheck-sec1-scope@tscheck.in"
PW = "Tscheck@Sec1x"
ROLE = "tscheck-sec1-scope role"
TODAY = datetime.date.today()
MONTH = TODAY.strftime("%Y-%m")


def _owner():
    r = httpx.post(f"{B}/auth/staff/login", json={"code": "TS7202", "phone": "9876572002", "pin": "582913"})
    assert r.status_code == 200, r.text[:300]
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture(scope="module")
def ctx():
    oh = _owner()
    c = httpx.Client(base_url=B, timeout=60)
    perms = [p["code"] for g in c.get("/permissions", headers=oh).json()["groups"] for p in g["permissions"]
             if not p["code"].startswith(("admin.", "settings.", "ownerapp."))]
    roles = c.get("/roles", headers=oh).json()
    roles = roles.get("items", roles) if isinstance(roles, dict) else roles
    role = next((r for r in roles if r.get("name") == ROLE), None)
    if not role:
        r = c.post("/roles", headers=oh, json={"name": ROLE, "permissions": perms})
        assert r.status_code in (200, 201), r.text[:300]
        role = r.json()
    lr = c.post("/auth/login", json={"email": EMAIL, "password": PW})
    if lr.status_code != 200:
        r = c.post("/users", headers=oh, json={"name": "tscheck sec1 scope", "email": EMAIL, "password": PW,
                                              "role_id": role["id"], "project_scope": [Q2]})
        assert r.status_code in (200, 201), r.text[:300]
        lr = c.post("/auth/login", json={"email": EMAIL, "password": PW})
    assert lr.status_code == 200, lr.text[:300]
    uh = {"Authorization": "Bearer " + lr.json()["access_token"]}
    return c, oh, uh


def _rows(j):
    if isinstance(j, list):
        return j
    for k in ("items", "rows", "data"):
        if isinstance(j.get(k), list):
            return j[k]
    return []


def test_credit_note_pdf_other_project_404(ctx):
    c, oh, uh = ctx
    assert c.get(f"/waivers/{WAIVER_Q1}/credit-note.pdf", headers=oh).status_code == 200
    r = c.get(f"/waivers/{WAIVER_Q1}/credit-note.pdf", headers=uh)
    assert r.status_code == 404, (r.status_code, r.text[:200])


@pytest.mark.parametrize("path", [
    f"/reports/upcoming-dues?project_id={Q1}&days=365",
    f"/files?project_id={Q1}",
    f"/reports/waiver-register?project_id={Q1}&from_date=2025-01-01&to_date={TODAY}",
    f"/messaging/reminder-log?project_id={Q1}&date_from=2025-01-01&date_to={TODAY}",
    f"/demands/calendar?project_id={Q1}&month={MONTH}",
    f"/site-visits/availability?project_id={Q1}&date_from={TODAY}&date_to={TODAY + datetime.timedelta(days=7)}",
])
def test_reads_other_project_404_or_empty(ctx, path):
    c, oh, uh = ctx
    r = c.get(path, headers=uh)
    if r.status_code == 404:
        return
    assert r.status_code == 200, (r.status_code, r.text[:200])
    j = r.json()
    rows = _rows(j) + j.get("days", []) if isinstance(j, dict) else _rows(j)
    s = r.text
    assert Q1 not in s and "WV-2627-0001" not in s, s[:300]
    if "calendar" in path:
        assert not any(d.get("count") for d in j.get("days", [])), s[:300]
    if "availability" in path:
        pytest.fail(f"availability for other project returned 200: {s[:200]}")


def test_reads_own_project_200(ctx):
    c, oh, uh = ctx
    for p in [f"/reports/upcoming-dues?project_id={Q2}&days=365", f"/files?project_id={Q2}",
              f"/reports/waiver-register?project_id={Q2}", f"/messaging/reminder-log?project_id={Q2}",
              f"/demands/calendar?project_id={Q2}&month={MONTH}",
              f"/site-visits/availability?project_id={Q2}&date_from={TODAY}&date_to={TODAY + datetime.timedelta(days=7)}"]:
        r = c.get(p, headers=uh)
        assert r.status_code == 200, (p, r.status_code, r.text[:200])
    # own data equals owner's view
    a = c.get(f"/demands/calendar?project_id={Q2}&month={MONTH}", headers=uh).json()
    b = c.get(f"/demands/calendar?project_id={Q2}&month={MONTH}", headers=oh).json()
    assert a == b
    av = c.get(f"/site-visits/availability?project_id={Q2}&date_from={TODAY}&date_to={TODAY}", headers=uh).json()
    assert av.get("days"), av


def test_writes_other_project_404_nothing_written(ctx):
    c, oh, uh = ctx
    tag = "tscheck-sec1-" + uuid.uuid4().hex[:6]
    plans = _rows(c.get("/master/payment-plans", headers=oh).json())
    assert plans, "no payment plan in TS7202"
    before = c.get(f"/payment-plan-assignments?project_id={Q1}", headers=oh).text
    r = c.post("/payment-plan-assignments", headers=uh, json={"payment_plan_id": plans[0]["id"], "project_id": Q1})
    assert r.status_code == 404, ("plan-assign", r.status_code, r.text[:200])
    assert c.get(f"/payment-plan-assignments?project_id={Q1}", headers=oh).text == before
    d = (TODAY + datetime.timedelta(days=3)).isoformat()
    r = c.post("/site-visits", headers=uh, json={"project_id": Q1, "date": d, "slot_start": "11:00",
                                                 "name": tag, "phone": "9000000001"})
    assert r.status_code == 404, ("visit", r.status_code, r.text[:200])
    assert tag not in c.get("/site-visits?limit=100", headers=oh).text
    r = c.post("/notices", headers=uh, json={"title": tag, "body": tag, "project_ids": [Q1]})
    assert r.status_code == 404, ("notice", r.status_code, r.text[:200])
    assert tag not in c.get("/notices", headers=oh).text
