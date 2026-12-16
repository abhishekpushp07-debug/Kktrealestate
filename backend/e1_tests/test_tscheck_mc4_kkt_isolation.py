"""JRN-581 KKT unchanged (no band, no settings, Account-only sees no P5) + JRN-588 isolation of the new company."""
import sys, json, httpx
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _mc4 import company, items, DB  # noqa: E402
from _mc3 import cli  # noqa: E402


def test_kkt_no_band_no_popup_setting():
    k = cli("kkt")
    bk = k.get("/bookings", params={"limit": 1}).json()["items"][0]["id"]
    r = k.get(f"/bookings/{bk}/cash-band")
    assert r.status_code == 200 and r.json() == {"enabled": False}, r.text
    s = k.get("/settings/bookings")
    assert s.status_code in (200, 404) and (s.status_code == 404 or not s.json().get("applies")), s.text
    me = k.get("/auth/me").json()
    assert "wording" not in json.dumps(me) or "standard_english" not in json.dumps(me)


def test_kkt_account_only_no_p5():
    ao = cli("kkt:accounts.ao@kkt.in")
    bk = ao.get("/bookings", params={"limit": 1}).json()["items"][0]["id"]
    assert ao.get(f"/bookings/{bk}/cash-band").json() == {"enabled": False}


def test_new_company_sees_no_kkt_or_ts7101():
    c, a = company()
    for q in ("Amit Kumar Sinha", "tscheck QA Builders", "BK-2526"):
        r = a.call("GET", "/search", q=q)
        s = json.dumps(r.get("groups"))
        assert "Amit Kumar Sinha" not in s and "QA Builders A" not in s and "BK-2526" not in s, s[:300]
    custs = items(a.call("GET", "/customers", page_size=100))
    assert custs and all(x["full_name"].startswith("tscheck MC4") for x in custs), [x["full_name"] for x in custs]
    other = {DB.companies.find_one({"company_code": cc})["id"] for cc in ("KK0001", "TS7101")}
    bks = items(a.call("GET", "/bookings", page_size=100))
    assert all(b.get("company_id") in (None, c["cid"]) and b.get("company_id") not in other for b in bks)
