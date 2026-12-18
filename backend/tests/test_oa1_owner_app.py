"""phase-oa1 (REQ-1133…1153): the owner-app link routes on the private test server (the full journeys: tools/lab/oa1_lab.py)."""

import requests

import permissions as P
from services import owner_app as O
from tests.test_a3_status import API


def _link(body, ip="10.66.0.9"):
    h = {"X-Forwarded-For": f"{ip}, 10.0.0.1, 10.0.0.2"}
    return requests.post(f"{API}/owner-app/v1/link", json=body, headers=h, timeout=30)


def test_permission_is_registered_home_only_and_on_for_super_admin_only():
    assert O.PERM in P.PERMISSION_SET and P.canonical("ownerapp.link") == O.PERM
    on = [n for n, r in P.SYSTEM_ROLES.items() if O.PERM in r["permissions"]]
    assert on == ["Super Admin"], on  # REQ-1148: the Owner is a Super Admin; partners get it by a tick
    assert O.PERM in O.HOME_ONLY


def test_wrong_parts_get_one_refusal_and_oa2_routes_need_a_key():
    a = _link(
        {
            "company_code": "NOPE99",
            "phone": "9000000000",
            "pin": "123456",
            "device_id": "dev-test-0001",
            "device_name": "T",
        }
    )
    b = _link(
        {
            "company_code": "NOPE98",
            "phone": "9000000001",
            "pin": "654321",
            "device_id": "dev-test-0002",
            "device_name": "T",
        }
    )
    assert a.status_code == b.status_code == 401 and a.json()["code"] == b.json()["code"] == "INVALID_CREDENTIALS"
    assert a.json()["detail"] == b.json()["detail"]
    for p in ("/catalog", "/reports/x", "/unlock"):  # OA2: live now, so no key → 401 LINK_REVOKED (health is public)
        r = requests.request(
            "POST" if p == "/unlock" else "GET", f"{API}/owner-app/v1{p}", json={"pin": "1"}, timeout=30
        )
        assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED", (p, r.text)


def test_no_valid_key_is_link_revoked_and_poll_secret_unknown_too():
    for m, p in (("GET", "/me"), ("GET", "/lock-state"), ("POST", "/unlink"), ("GET", "/link")):
        r = requests.request(m, f"{API}/owner-app/v1{p}", headers={"Authorization": "Bearer not-a-key"}, timeout=30)
        assert r.status_code == 401 and r.json()["code"] == "LINK_REVOKED", (p, r.text)


def test_super_admin_reads_the_list_but_cannot_act(admin_headers):
    r = requests.get(f"{API}/owner-app/admin/links", headers=admin_headers, timeout=30)
    assert r.status_code == 200 and r.json()["can_act"] is False and {"pending", "linked"} <= set(r.json())
    for w in ("approve", "reject", "revoke"):
        assert requests.post(f"{API}/owner-app/admin/links/x/{w}", headers=admin_headers, timeout=30).status_code == 403


def test_ip_limit_answers_slow_down_with_retry_after():
    body = {
        "company_code": "NOPE97",
        "phone": "9000000002",
        "pin": "111111",
        "device_id": "dev-test-ip-01",
        "device_name": "T",
    }
    codes = [_link(body, "10.66.1.1") for _ in range(25)]  # the limit counts per minute window: ≤ 10 + 10 get through
    slow = [r for r in codes if r.status_code == 429]
    assert sum(1 for r in codes if r.status_code == 401) <= 20 and slow
    assert all(r.json()["code"] == "SLOW_DOWN" and int(r.headers["Retry-After"]) > 0 for r in slow)


def test_only_hashes_are_stored():
    k = O.new_secret()
    assert len(k) >= 43 and O.sha(k) != k and len(O.sha(k)) == 64
    link = O.new_link({"id": "c"}, {"id": "u", "name": "N"}, "Owner", "dev-1234", "Phone", k, "1.2.3.4")
    assert k not in str(link) and link["poll_hash"] == O.sha(k) and link["key_hash"] is None
