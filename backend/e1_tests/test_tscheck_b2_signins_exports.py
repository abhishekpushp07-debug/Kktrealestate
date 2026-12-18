# ruff: noqa: F403, F405
from _b2 import *


def test_signin_signout_wrong_password_unknown():
    c0 = client(VIEW2)
    me = c0.get("/auth/me").json()
    uid = me.get("id") or me.get("user", {}).get("id")
    c0.post("/auth/logout", json={})
    httpx.post(f"{BASE}/auth/login", json={"email": VIEW2, "password": "wrong-tscheck"}, timeout=30)
    httpx.post(f"{BASE}/auth/login", json={"email": "tscheck-nobody-b2@kkt.in", "password": "x"}, timeout=30)
    c = client(OWNER)
    rows = c.get("/history", params={"people": uid, "kinds": "login", "limit": 30}).json()["items"]
    acts = " | ".join(i["action"].lower() for i in rows)
    assert "signed in" in acts and "signed out" in acts and ("wrong" in acts or "failed" in acts), acts
    allr = c.get("/history", params={"kinds": "login", "limit": 30}).json()["items"]
    unk = [i for i in allr if i["person"]["name"].lower().startswith("unknown")]
    assert unk, [i["person"]["name"] for i in allr[:10]]
    import json
    assert "tscheck-nobody-b2@kkt.in" not in json.dumps(unk)


def test_pdf_pages_and_export_logged():
    c = client(VIEW)
    p = wait_export(c, "pdf", {"kinds": "edited"})
    assert p[:4] == b"%PDF"
    import io
    try:
        from pypdf import PdfReader
    except ImportError:
        from PyPDF2 import PdfReader
    txt = " ".join(pg.extract_text() or "" for pg in PdfReader(io.BytesIO(p)).pages)
    assert re.search(r"Page 1 of \d+", txt), txt[:300]
    assert re.search(r"edit", txt, re.I)
    o = client(OWNER)
    top = o.get("/history", params={"q": "", "limit": 20}).json()["items"]
    assert any("export" in i["action"].lower() and i["person"]["name"].startswith("tscheck") for i in top), [i["action"] for i in top[:8]]


def test_employee_activity_matches_list():
    c = client(OWNER)
    me = c.get("/auth/me").json()
    uid = me.get("id") or me.get("user", {}).get("id")
    a = c.get(f"/history/people/{uid}/activity")
    assert a.status_code == 200, a.text
    j = a.json()
    assert j.get("last_sign_in") or j.get("last_login"), list(j)
    print(str(j)[:600])
