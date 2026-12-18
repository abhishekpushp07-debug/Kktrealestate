# BKALIFE (release 12.1.0) — owner-app lifecycle routes, preview checks that write nothing in KKT except
# phone links (link -> approve -> revoke inside this module) and their History rows.
# Never sends a fresh PIN stamp: every write here is refused before the handler (no key / no stamp / no Idem key / no right).
import time
import uuid

import httpx
import pytest

from ap1_helpers import B, OA, OWNER, c, owner_token

S = OA + "/sales"
NOP5 = {"code": "KK0001", "phone": "9876500915", "pin": "731864"}
P5_KEYS = ("cash_agreed", "cash_paid", "cash_due", "p5", "cash_percent", "cash_share", "cash_balance")


def _link(h, person, ah):
    dev = "tscheck-bkalife-" + uuid.uuid4().hex[:10]
    r = h.post(OA + "/link", json={"company_code": "KK0001", "phone": person["phone"], "pin": person["pin"],
                                    "device_id": dev, "device_name": "tscheck-bkalife"})
    assert r.status_code in (200, 201, 202), r.text[:300]
    poll = r.json()["poll_secret"]
    links = h.get(B + "/owner-app/admin/links", headers=ah).json()
    mine = [x for x in links["pending"] if x.get("device_id_last4") == dev[-4:]]
    assert mine, links
    lid = mine[-1].get("id") or mine[-1].get("lid") or mine[-1].get("link_id")
    r = h.post(B + f"/owner-app/admin/links/{lid}/approve", headers=ah, json={})
    assert r.status_code == 200, r.text[:300]
    for _ in range(10):
        body = h.get(OA + "/link", headers={"Authorization": "Bearer " + poll}).json()
        key = body.get("token") or body.get("device_key")
        if key:
            return lid, key
        time.sleep(1)
    raise AssertionError(body)


@pytest.fixture(scope="module")
def ctx():
    h = c()
    ah = {"Authorization": "Bearer " + owner_token(h)}
    r = h.post(B + "/auth/staff/login", json=NOP5)
    assert r.status_code == 200, r.text[:300]
    nh = {"Authorization": "Bearer " + r.json()["access_token"]}
    lid_o, key_o = _link(h, OWNER, ah)
    lid_n, key_n = _link(h, NOP5, ah)
    try:
        yield {"h": h, "web_owner": ah, "web_nop5": nh,
               "app_owner": {"Authorization": "Bearer " + key_o}, "app_nop5": {"Authorization": "Bearer " + key_n}}
    finally:
        for lid in (lid_o, lid_n):
            assert h.post(B + f"/owner-app/admin/links/{lid}/revoke", headers=ah, json={}).status_code == 200


def _strip(x):
    if isinstance(x, dict):
        return {k: _strip(v) for k, v in x.items() if k not in ("request_id", "server_time", "generated_at", "as_of_time")}
    if isinstance(x, list):
        return [_strip(v) for v in x]
    return x


def _keys(x, out=None):
    out = set() if out is None else out
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(k); _keys(v, out)
    elif isinstance(x, list):
        for v in x:
            _keys(v, out)
    return out


def _real(ctx):
    h, ah = ctx["h"], ctx["web_owner"]
    act = h.get(B + "/bookings", headers=ah, params={"status": "Active", "page_size": 3}).json()["items"]
    assert len(act) == 3
    return [b["id"] for b in act]


def _state(ctx, bids):
    h, ah = ctx["h"], ctx["web_owner"]
    out = {}
    for bid in bids:
        b = h.get(B + f"/bookings/{bid}", headers=ah).json()
        bb = b.get("booking", b)
        out[bid] = (bb.get("status"), bb.get("version"), bb.get("agreement_signed_at") or bb.get("agreement_signed"),
                    len(h.get(B + "/waivers", headers=ah, params={"booking_id": bid}).json().get("items", []) if isinstance(
                        h.get(B + "/waivers", headers=ah, params={"booking_id": bid}).json(), dict) else []))
    out["refunds"] = _strip(h.get(B + "/refunds", headers=ah, params={"page_size": 50}).json())
    out["waivers"] = _strip(h.get(B + "/waivers", headers=ah).json())
    return out


def _writes(bid, wid, rid):
    return [
        (f"/bookings/{bid}/cancel", {"reason": "tscheck refusal probe", "refund": 0}),
        (f"/bookings/{bid}/agreement-signed", {"mode": "In person"}),
        (f"/bookings/{bid}/agreement-signed/correct", {}),
        (f"/bookings/{bid}/other-charges/demand", {"line_id": "tscheck-none"}),
        (f"/bookings/{bid}/transfer", {"new_flat_id": "tscheck-none", "reason": "tscheck refusal probe"}),
        (f"/bookings/{bid}/swap", {}),
        (f"/bookings/{bid}/complete", {}),
        (f"/refunds/{rid}/pay", {"paid_date": "2026-12-16", "mode": "NEFT"}),
        ("/waivers", {}),
        (f"/waivers/{wid}/approve", {}),
        (f"/waivers/{wid}/reject", {"reason": "tscheck refusal probe"}),
        (f"/waivers/{wid}/cancel", {"reason": "tscheck refusal probe"}),
    ]


def _ids(ctx):
    h, ah = ctx["h"], ctx["web_owner"]
    w = h.get(B + "/waivers", headers=ah, params={"status": "Pending"}).json()
    wl = w.get("items", w) if isinstance(w, dict) else w
    rf = h.get(B + "/refunds", headers=ah, params={"page_size": 5}).json()
    rl = rf.get("items", rf) if isinstance(rf, dict) else rf
    return (wl[0]["id"] if wl else "tscheck-none"), (rl[0]["id"] if rl else "tscheck-none")


def test_release_and_routes():
    h = httpx.get(B + "/health", timeout=30).json()
    assert h["version"] == "12.1.0", h
    paths = httpx.get(B + "/openapi.json", timeout=60).json()["paths"]
    need = ["/bookings/{booking_id}/cancel", "/bookings/{booking_id}/agreement-signed",
            "/bookings/{booking_id}/agreement-signed/correct", "/bookings/{booking_id}/other-charges/demand",
            "/bookings/{booking_id}/transfer", "/bookings/{booking_id}/swap", "/bookings/{booking_id}/complete",
            "/waivers", "/waivers/{waiver_id}/approve", "/waivers/{waiver_id}/reject", "/waivers/{waiver_id}/cancel",
            "/waiver-register", "/refunds", "/refunds/{refund_id}/pay"]
    missing = [p for p in need if "/api/owner-app/v1/sales" + p not in paths]
    assert not missing, missing


def test_no_device_key_401(ctx):
    bids = _real(ctx)
    wid, rid = _ids(ctx)
    before = _state(ctx, bids)
    for p, body in _writes(bids[0], wid, rid):
        r = httpx.post(S + p, json=body, headers={"Idempotency-Key": "tscheck-" + uuid.uuid4().hex}, timeout=30)
        assert r.status_code == 401, (p, r.status_code, r.text[:200])
    assert _state(ctx, bids) == before


def test_no_stamp_401_and_no_idem_428(ctx):
    h, app = ctx["h"], ctx["app_owner"]
    bids = _real(ctx)
    wid, rid = _ids(ctx)
    # first a fake id: would swallow any leftover stamp harmlessly (404) — we expect 401 (no stamp on a fresh link)
    r = h.post(S + "/bookings/tscheck-none/cancel", json={"reason": "tscheck probe"},
               headers={**app, "Idempotency-Key": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 401 and "PIN" in r.text, r.text[:200]
    before = _state(ctx, bids)
    stamped = {"/cancel", "/agreement-signed", "/transfer", "/complete", "/pay", "/approve", "/cancel"}
    got = {}
    for p, body in _writes(bids[0], wid, rid):
        r = h.post(S + p, json=body, headers=app)
        assert r.status_code == 428, (p, r.status_code, r.text[:200])
        if any(p.endswith(s) for s in stamped) and "tscheck-none" not in p:
            r = h.post(S + p, json=body, headers={**app, "Idempotency-Key": "tscheck-" + uuid.uuid4().hex})
            got[p] = r.status_code
            assert r.status_code == 401, (p, r.status_code, r.text[:200])
    assert got, "no stamped route probed"
    assert _state(ctx, bids) == before


def test_nop5_waiver_approve_403_same_as_website(ctx):
    h = ctx["h"]
    bids = _real(ctx)
    wid, _ = _ids(ctx)
    before = _state(ctx, bids)
    r = h.post(S + f"/waivers/{wid}/approve", json={},
               headers={**ctx["app_nop5"], "Idempotency-Key": "tscheck-" + uuid.uuid4().hex})
    assert r.status_code == 403, r.text[:200]
    w = h.post(B + f"/waivers/{wid}/approve", json={}, headers=ctx["web_nop5"])
    assert w.status_code == 403, w.text[:200]
    assert _state(ctx, bids) == before


@pytest.mark.parametrize("who", ["owner", "nop5"])
def test_reads_equal_website(ctx, who):
    h, web, app = ctx["h"], ctx["web_" + who], ctx["app_" + who]
    for bid in _real(ctx):
        a = h.get(S + f"/bookings/{bid}", headers=app)
        w = h.get(B + f"/bookings/{bid}", headers=web)
        assert a.status_code == 200 and w.status_code == 200, (a.text[:200], w.text[:200])
        aj, wj = _strip(a.json()), _strip(w.json())
        assert "agreement_revisions" in str(aj.keys()) or "agreement_revisions" in _keys(aj), list(aj)[:30]
        aj2 = {k: v for k, v in aj.items() if k != "next_part"}
        assert aj2 == wj, sorted(set(_keys(aj2)) ^ set(_keys(wj)))
        aw = h.get(S + "/waivers", headers=app, params={"booking_id": bid})
        ww = h.get(B + "/waivers", headers=web, params={"booking_id": bid})
        assert aw.status_code == ww.status_code
        assert _strip(aw.json()) == _strip(ww.json())
    ar = h.get(S + "/refunds", headers=app, params={"page_size": 50})
    wr = h.get(B + "/refunds", headers=web, params={"page_size": 50})
    assert ar.status_code == wr.status_code, (ar.text[:200], wr.text[:200])
    assert _strip(ar.json()) == _strip(wr.json())


def _p5(keys):
    return {k for k in keys if k in P5_KEYS or k.startswith("cash_") or k.startswith("p5")}


def test_p5_secrecy(ctx):
    # Ruling B (requirement.md) + FORK_GUIDE "P5 visibility": the app shows exactly what the website shows that person.
    # Booking-level split is visible to Sales on the website by product rule, so the app may show it too -- never more.
    h = ctx["h"]
    for bid in _real(ctx):
        a = _p5(_keys(h.get(S + f"/bookings/{bid}", headers=ctx["app_nop5"]).json()))
        w = _p5(_keys(h.get(B + f"/bookings/{bid}", headers=ctx["web_nop5"]).json()))
        assert a <= w, a - w
    for p, q in (("/refunds", {"page_size": 50}), ("/waivers", None)):
        r = h.get(S + p, headers=ctx["app_nop5"], params=q)
        wr = h.get(B + p, headers=ctx["web_nop5"], params=q)
        assert r.status_code == wr.status_code, (p, r.status_code, wr.status_code)
        if r.status_code == 200:
            assert _p5(_keys(r.json())) <= _p5(_keys(wr.json())), p
    bid = _real(ctx)[0]
    o = h.get(S + f"/bookings/{bid}", headers=ctx["app_owner"]).json()
    assert "cash_agreed" in _keys(o), "owner should see P5 field"
