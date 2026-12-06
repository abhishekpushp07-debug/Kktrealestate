"""5S S0 Speed monitor: beacons strip ids/queries (no PII), the summary is Super Admin only, the switch stops collection."""

import requests

from tests.conftest import BASE, session_token


def _h(token):
    return {"Authorization": f"Bearer {token}"}


def test_beacon_strips_ids_and_summary_reports_it(admin_headers):
    s = [
        {"k": "call", "p": "/api/bookings/0004436c-3813-4155-b9ab-60665db3e033/ledger?x=secret", "m": "GET", "st": 200,
         "ms": 321, "sv": 22, "db": 4, "q": 3, "kb": 12.5, "s": "/bookings/0004436c-3813-4155-b9ab-60665db3e033",
         "dev": "phone", "net": "4g"},
        {"k": "screen", "s": "/customers/123", "ms": 900, "n": 2, "kb": 30, "dev": "phone", "net": "4g"},
    ]  # fmt: skip
    r = requests.post(f"{BASE}/api/speed/beacon", json={"samples": s}, headers=admin_headers)
    assert r.status_code == 200 and r.json()["n"] == 2
    j = requests.get(f"{BASE}/api/speed/summary", headers=admin_headers).json()
    paths = [c["path"] for c in j["h1"]["calls"]]
    assert "/api/bookings/:id/ledger" in paths
    assert not any("0004436c" in p or "secret" in p for p in paths)
    assert any(x["screen"] == "/customers/:id" for x in j["h1"]["screens"])
    rt = j["runtime"]
    assert rt["workers"] >= 1 and rt["pid"] and "uptime_s" in rt and "boots_24h" in rt
    assert j["budget"]["screen_ms"] == 1500 and j["budget"]["server_ms"] == 150


def test_beacon_rejects_bad_input_and_anonymous(admin_headers):
    assert requests.post(f"{BASE}/api/speed/beacon", json={"samples": []}).status_code == 401
    bad = {"samples": [{"k": "evil", "ms": 1}]}
    assert requests.post(f"{BASE}/api/speed/beacon", json=bad, headers=admin_headers).status_code == 422
    many = {"samples": [{"k": "call", "ms": 1}] * 201}
    assert requests.post(f"{BASE}/api/speed/beacon", json=many, headers=admin_headers).status_code == 422


def test_summary_is_super_admin_only():
    import os

    tok = session_token("accounts@kkt.in", os.environ["TEST_PASSWORD"])
    assert requests.get(f"{BASE}/api/speed/summary", headers=_h(tok)).status_code == 403
