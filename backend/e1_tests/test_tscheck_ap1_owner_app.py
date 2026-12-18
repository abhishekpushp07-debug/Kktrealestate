"""AP1 owner-app API lane: link/approve/me, lock->unlock, owner panic, revoke."""
import time

from ap1_helpers import B, OA, LOCK, UNLOCK, OWNER, c, link_and_approve, revoke, owner_token


def _k(key):
    return {"Authorization": "Bearer " + key}


def test_link_approve_me_and_reports():
    with c() as h:
        lid, key, ah = link_and_approve(h)
        try:
            r = h.get(OA + "/me", headers=_k(key))
            assert r.status_code == 200, r.text[:300]
            r = h.get(OA + "/catalog", headers=_k(key))
            assert r.status_code == 200, r.text[:300]
        finally:
            assert revoke(h, lid, ah).status_code == 200


def test_bad_link_pin_refused():
    with c() as h:
        r = h.post(OA + "/link", json={"company_code": "KK0001", "phone": OWNER["phone"], "pin": "000000",
                                        "device_id": "tscheck-ap1-badpin", "device_name": "tscheck-ap1"})
        assert r.status_code >= 400, r.text[:300]


def test_lock_then_unlock_via_app():
    with c() as h:
        lid, key, ah = link_and_approve(h)
        try:
            r = h.post(B + "/auth/staff/login", json={"code": "", "phone": "", "pin": LOCK})
            st = h.get(OA + "/lock-state", headers=_k(key))
            assert st.status_code in (200, 423, 409), st.text[:300]
            me = h.get(OA + "/me", headers=_k(key))
            assert me.status_code != 200, "me served business data while locked: " + me.text[:200]
            r = h.post(OA + "/unlock", headers=_k(key), json={"pin": UNLOCK})
            assert r.status_code == 200, r.text[:300]
            assert h.post(B + "/auth/staff/login", json=OWNER).status_code == 200
        finally:
            h.post(B + "/auth/staff/login", json={"code": "", "phone": "", "pin": UNLOCK})
            revoke(h, lid, {"Authorization": "Bearer " + owner_token(h)})


def test_owner_panic_unlink_locks_company():
    with c() as h:
        lid, key, ah = link_and_approve(h)
        try:
            r = h.post(OA + "/panic", headers=_k(key), json={})
            assert r.status_code == 200, r.text[:300]
            r = h.post(B + "/auth/staff/login", json=OWNER)
            assert r.status_code == 409, f"{r.status_code} {r.text[:200]}"
            assert h.get(OA + "/me", headers=_k(key)).status_code in (401, 409)
        finally:
            r = h.post(B + "/auth/staff/login", json={"code": "", "phone": "", "pin": UNLOCK})
            time.sleep(1)
            assert h.post(B + "/auth/login", json={"email": "admin@kkt.in", "password": "Kkt@12345"}).status_code == 200
            revoke(h, lid, {"Authorization": "Bearer " + owner_token(h)})


def test_revoke_ends_link():
    with c() as h:
        lid, key, ah = link_and_approve(h)
        assert revoke(h, lid, ah).status_code == 200
        r = h.get(OA + "/lock-state", headers=_k(key))
        assert r.status_code == 401, r.text[:200]
