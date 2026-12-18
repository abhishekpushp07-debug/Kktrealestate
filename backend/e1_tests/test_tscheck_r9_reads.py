"""R9 read-only: FIN-2 definition, UB5 gate, access note, non-home owner-app/site-reports 404."""
import httpx
from conftest import login, BASE


_S = {}
def staff(code, phone, pin="582913"):
    if code in _S: return _S[code]
    r = httpx.post(f"{BASE}/auth/staff/login", json={"code": code, "phone": phone, "pin": pin}, timeout=30)
    assert r.status_code == 200, r.text
    _S[code] = httpx.Client(base_url=BASE, headers={"Authorization": "Bearer " + r.json()["access_token"]}, timeout=60)
    return _S[code]


def test_fin2_in_hand_definition():
    c = login("admin@kkt.in")
    r = c.post("/powerful/fin/FIN-2", json={"from_date": "2026-12-01"})
    assert r.status_code == 200, r.text
    j = r.json()
    txt = " ".join(d["text"] for d in j["definitions"])
    print(j["from_date"], j["to_date"], txt)
    assert "not cleared or bounced by the period's last day" in txt
    assert "dated in the period" not in txt


def test_ub5_non_p5_blocked():
    c = login("accounts.ao@kkt.in")
    for m, p in [("get", "/universal/meta"), ("get", "/universal/hub-figures"), ("get", "/universal/views"),
                 ("post", "/universal/run"), ("post", "/universal/books"), ("post", "/universal/drill")]:
        r = getattr(c, m)(p, **({"json": {}} if m == "post" else {}))
        print(m, p, r.status_code, r.text[:90])
        assert r.status_code == 403, (p, r.status_code)
    r = c.get("/reports/v3/customer-status")
    assert r.status_code == 200, r.text[:200]


def test_ub5_admin_keeps_book():
    c = login("admin@kkt.in")
    for p in ["/universal/meta", "/universal/hub-figures"]:
        r = c.get(p)
        print(p, r.status_code)
        assert r.status_code == 200, r.text[:200]


def _note(c):
    r = c.get("/access/sections")
    assert r.status_code == 200, r.text[:200]
    found = []
    def w(ns):
        for n in ns:
            if n.get("id") == "reports.universal":
                found.append(n.get("also_needs"))
            w(n.get("children", []))
    w(r.json()["tree"])
    return found, r.text


def test_access_note_home_and_non_home():
    f, _ = _note(login("admin@kkt.in"))
    assert f == ["Needs P5 report right — P5 report ka right bhi chahiye"], f
    f2, txt = _note(staff("TS7202", "9876572002"))
    print("TS7202", f2)
    assert f2 == ["Needs the Cash report right too"], f2
    assert "P5 report right" not in txt


def test_non_home_owner_app_site_reports_404():
    for code, phone in [("TS7101", "9876571001"), ("TS7202", "9876572002")]:
        c = staff(code, phone)
        for m, p in [("get", "/site-reports/me"), ("get", "/site-reports/settings"), ("get", "/site-reports/catalog"), ("post", "/site-reports/open")]:
            r = getattr(c, m)(p, **({"json": {}} if m == "post" else {}))
            print(code, p, r.status_code)
            assert r.status_code == 404, (code, p, r.status_code)
        r = httpx.post(f"{BASE}/owner-app/v1/link", json={"company_code": code, "phone": phone, "pin": "582913",
                                                          "device_id": "tscheck-r9-dev01", "device_name": "tscheck"}, timeout=30)
        print(code, "owner-app link", r.status_code)
        assert r.status_code == 404
        perms = c.get("/permissions").text
        assert "ownerapp" not in perms.lower() or "Owner app" not in perms
