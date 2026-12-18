# ruff: noqa: F403, F405 — shared helpers come from _b3 by design
from _b3 import *

def test_email_logins_unchanged():
    for em in ("admin@kkt.in", "accounts.ao@kkt.in", "accounts@kkt.in", "tscheck.b2owner@kkt.in"):
        c = email_client(em); me = c.get("/auth/me"); assert me.status_code == 200 and me.json()["email"] == em
    ao = email_client("accounts.ao@kkt.in")
    assert "reports.cash_vs_account.view" not in ao.get("/auth/me").json().get("permissions", [])
    r = httpx.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": "wrong-Pass1"}, headers=H()); assert r.status_code == 401
