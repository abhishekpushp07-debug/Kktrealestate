"""JRN-562..564: Platform Owner console (list/mask/filter), suspend/reactivate, reset Owner PIN. Acts on TS9153 (tscheck Gamma)."""
import os, re, json, subprocess, httpx
from _mc2 import BASE, DB, CACHE, cli, post, staff_login, company

BACKEND = os.path.dirname(os.path.dirname(__file__))


def platform_token():
    env = open("/proc/%s/environ" % subprocess.check_output(["pgrep", "-f", "uvicorn.*8001"]).split()[0].decode()).read().split("\0")
    email = [e.split("=", 1)[1] for e in env if e.startswith("OWNER_BOOTSTRAP_EMAIL=")][0]
    out = subprocess.check_output(["python", "tools/mint_test_session.py", "--email", email, "--minutes", "30",
                                   "--reason", "tscheck mc2 platform pytest"], cwd=BACKEND).decode()
    rt = re.search(r'"kkt_rt":\s*"([^"]+)"', out).group(1)
    r = httpx.post(BASE + "/auth/refresh", json={"refresh_token": rt}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()["access_token"]


def _gamma(items):
    return [c for c in items if c["code"] == company()["code"]][0]


def test_platform_list_masked_filters_no_business():
    p = cli(platform_token())
    r = p.get("/platform/companies")
    assert r.status_code == 200
    items = r.json()["items"]
    g = _gamma(items)
    assert "•" in g["owner_phone"] and "•" in g["owner_email"]
    txt = r.text.lower()
    for bad in ("booking", "amount", "customer_name", "ledger"):
        assert bad not in txt, bad
    s = p.get("/platform/companies", params={"q": "Gamma"})
    assert s.status_code == 200 and all("gamma" in (c["name"] + c["code"]).lower() for c in s.json()["items"])
    st = p.get("/platform/companies", params={"state": "Jharkhand"})
    assert st.status_code == 200 and all(c["state"] == "Jharkhand" for c in st.json()["items"])


def test_suspend_reactivate_and_kkt_refused():
    c = company()
    p = cli(platform_token())
    items = p.get("/platform/companies").json()["items"]
    home = [x for x in items if x["is_home"]][0]
    assert p.post(f"/platform/companies/{home['id']}/suspend", json={"reason": "tscheck"}).status_code in (400, 403, 409, 422)
    g = _gamma(items)
    owner = staff_login(c["code"], c["phone"], c["pin"])
    assert owner.status_code == 200, owner.text[:200]
    otok = owner.json()["access_token"]
    try:
        r = p.post(f"/platform/companies/{g['id']}/suspend", json={"reason": "tscheck iteration test"})
        assert r.status_code == 200, r.text[:300]
        assert cli(otok).get("/auth/me").status_code in (401, 403)
        r2 = staff_login(c["code"], c["phone"], c["pin"])
        assert r2.status_code in (401, 403) and "suspended" in r2.text.lower(), r2.text[:200]
    finally:
        rr = p.post(f"/platform/companies/{g['id']}/reactivate", json={})
        assert rr.status_code == 200, rr.text[:300]
    assert staff_login(c["code"], c["phone"], c["pin"]).status_code == 200
    acts = {x["action"] for x in p.get("/platform/log").json()["items"] if x["company_id"] == g["id"]}
    assert {"company.suspend", "company.reactivate"} <= acts, acts
    h = cli(staff_login(c["code"], c["phone"], c["pin"]).json()["access_token"]).get("/history", params={"limit": 100}).text
    assert "Company suspended" in h and "Company reactivated" in h


def test_reset_owner_pin_temp_then_first_pin():
    c = company()
    p = cli(platform_token())
    g = _gamma(p.get("/platform/companies").json()["items"])
    r = p.post(f"/platform/companies/{g['id']}/reset-owner-pin", json={})
    assert r.status_code == 200, r.text[:300]
    temp = re.search(r'"(?:temp_pin|pin|temporary_pin)":\s*"(\d{4,8})"', r.text).group(1)
    lg = staff_login(c["code"], c["phone"], temp)
    assert lg.status_code == 200, lg.text[:300]
    body = lg.json()
    assert body.get("pin_change_required") and body.get("pin_token"), str(body)[:200]
    new = "730518" if temp != "730518" else "841627"
    ok = post("/auth/staff/first-pin", {"pin_token": body["pin_token"], "new_pin": new, "confirm_pin": new})
    assert ok.status_code == 200, ok.text[:300]
    c["pin"] = new
    json.dump(c, open(CACHE, "w"))
    w = staff_login(c["code"], c["phone"], new)
    assert w.status_code == 200
    assert cli(w.json()["access_token"]).get("/history", params={"limit": 50}).text.count("PIN reset by BillPe platform") >= 1
    assert DB.test_email_sink.find_one({"to": c["email"], "kind": "owner_pin_notice"})
