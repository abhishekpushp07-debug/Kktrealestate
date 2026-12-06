"""MC3 isolation proof — pytest wrapper. Fast checks always; the full one-command proof (two companies seeded through
the API, every GET + id route across A↔B↔KKT) runs when KKT_ISOLATION_PROOF=1 (the release-gate script sets it)."""

import json
import os
import subprocess
import sys
import tempfile
import uuid

import pytest
import requests

from tests.conftest import BASE, BYPASS_TOKEN, TEST_DB, TEST_PASSWORD, session_token

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "tools"))
import isolation_proof as ip  # noqa: E402

API = f"{BASE}/api"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _h():
    return {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}


def test_leak_detector_finds_ids_and_words_but_not_the_callers_own():
    other = str(uuid.uuid4())
    ids, words = {other}, {"tscheck Zeta Buyer", "BK-2627-0042"}
    assert ip.leak(json.dumps({"x": other}), "/api/x", ids, words)[0] == [other]
    assert ip.leak('{"n": "BK-2627-0042"}', "/api/x", ids, words)[1] == ["BK-2627-0042"]
    assert ip.leak(json.dumps({"x": other}), f"/api/x/{other}", ids, words) == ([], [])  # echo of our own question
    assert ip.leak('{"next": "BK-2627-0042"}', "/api/settings/numbering/preview", ids, words) == ([], [])


def test_same_answer_ignores_clock_and_tied_row_order():
    a = {"computed_at": "t1", "age_s": 3, "rows": [{"a": 1, "n": 2}, {"a": 2, "n": 2}]}
    b = {"computed_at": "t2", "age_s": 9, "rows": [{"a": 2, "n": 2}, {"a": 1, "n": 2}]}
    assert ip._norm(json.dumps(a)) == ip._norm(json.dumps(b))
    assert ip._norm(json.dumps(a)) != ip._norm(json.dumps({**a, "rows": [{"a": 1, "n": 3}]}))


def test_another_companys_notification_cannot_be_marked_read():
    r = requests.post(f"{API}/notifications/{uuid.uuid4()}/read", headers=_h(), timeout=30)
    assert r.status_code == 404


def test_apply_plans_to_another_companys_project_is_404():
    r = requests.post(f"{API}/projects/{uuid.uuid4()}/apply-plans-to-all", json={}, headers=_h(), timeout=30)
    assert r.status_code == 404


@pytest.mark.skipif(os.environ.get("KKT_ISOLATION_PROOF") != "1", reason="full proof: release gate only")
def test_full_isolation_proof_two_companies():
    env = {**os.environ, "DB_NAME": TEST_DB, "LOGIN_RATE_LIMIT_BYPASS_TOKEN": BYPASS_TOKEN}
    specs = []
    for name, digits, phone in (("tscheck Proof A", "7311", "9876573111"), ("tscheck Proof B", "7422", "9876574222")):
        p = subprocess.run([sys.executable, "tools/lab/mc3_seed.py", "--base", BASE, "--db", TEST_DB, "--name", name,
                            "--digits", digits, "--phone", phone], cwd=HERE, env=env, capture_output=True, text=True,
                           timeout=900)  # fmt: skip
        assert p.returncode == 0, p.stderr[-3000:]
        s = json.loads(p.stdout)
        specs.append((s, f"{s['code']}:{phone}:{s['owner']['pin']}"))
    staff = specs[0][0]["staff"][0]
    out = os.path.join(tempfile.mkdtemp(), "proof")
    p = subprocess.run([sys.executable, "tools/isolation_proof.py", "--base", BASE, "--db", TEST_DB, "--a", specs[0][1],
                        "--b", specs[1][1], "--staff", f"{specs[0][0]['code']}:{staff['phone']}:{staff['pin']}",
                        "--out", out], cwd=HERE, env=env, capture_output=True, text=True, timeout=3000)  # fmt: skip
    rep = json.load(open(out + ".json"))
    why = {k: rep.get(k) for k in ("leaks", "write_2xx", "digests_changed", "cache_a_b_a", "suspend", "platform_only")}
    why |= {"errors": rep.get("errors", [])[:5], "ownership_bad": rep.get("ownership", {}).get("cross_company", [])[:5]}
    assert rep["PASS"], (json.dumps(why, default=str)[:3000], p.stderr[-1500:])


def test_catalogue_reorder_refuses_a_non_type_path():
    r = requests.post(f"{API}/catalogues/{uuid.uuid4()}/reorder", json={"ids": []}, headers=_h(), timeout=30)
    assert r.status_code == 422


def test_integrity_report_is_per_company():
    """MC3 proof find: the cached integrity report was one platform-wide row, so a new company's Super Admin read KKT's
    findings (booking numbers). Now one row per company; a new company sees only its own (none)."""
    from tests.test_mc2_company import _create

    kkt = requests.get(f"{API}/admin/integrity-report", params={"fresh": "true"}, headers=_h(), timeout=120).json()
    _, out = _create()
    h = {"Authorization": f"Bearer {out['access_token']}"}
    r = requests.get(f"{API}/admin/integrity-report", headers=h, timeout=120)
    assert r.status_code == 200, r.text[:300]
    mine = r.json()
    assert mine["bookings_checked"] == 0 and not mine.get("findings")
    assert kkt["bookings_checked"] > 0
    again = requests.get(f"{API}/admin/integrity-report", headers=_h(), timeout=120).json()
    assert again.get("cached") and again["bookings_checked"] == kkt["bookings_checked"]


def test_stamping_drops_a_platform_row_superseded_by_the_companys_own():
    """A settings key made per-company after the cutover: the old company-less row would collide with the company's
    newer row on (key, company); stamping drops the old one instead of failing the whole collection."""
    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    home = db.companies.find_one({"company_code": "KK0001"})["id"]
    db.settings.delete_many({"key": "integrity_last_heal", "company_id": None})
    db.settings.update_one(
        {"key": "integrity_last_heal", "company_id": home}, {"$set": {"value": {"new": 1}}}, upsert=True
    )
    db.settings.insert_one({"key": "integrity_last_heal", "company_id": None, "value": {"old": 1}})
    code = (
        "import asyncio,json;from services import company_stamp as s\n"
        f"print('R '+json.dumps(asyncio.run(s.stamp_one('settings', {home!r}))))"
    )
    p = subprocess.run([sys.executable, "-c", code], cwd=HERE, env={**os.environ, "DB_NAME": TEST_DB},
                       capture_output=True, text=True, timeout=120)  # fmt: skip
    res = json.loads(next(x for x in p.stdout.splitlines() if x.startswith("R "))[2:])
    assert res["verified"] and res["superseded"] == 1, res
    assert db.settings.find_one({"key": "integrity_last_heal", "company_id": home})["value"] == {"new": 1}
    assert not db.settings.find_one({"key": "integrity_last_heal", "company_id": None})


def test_process_metrics_are_platform_only():
    """MC3 proof find: /api/metrics (process-wide request timings, paths with ids) answered every company's admin."""
    from tests.test_mc2_company import _create

    _, out = _create()
    r = requests.get(f"{API}/metrics", headers={"Authorization": f"Bearer {out['access_token']}"}, timeout=30)
    assert r.status_code == 403 and "platform" in r.text.lower()
    assert requests.get(f"{API}/metrics", headers=_h(), timeout=30).status_code == 200


def _own_file(h, name):
    from tests.test_phase_j4_files import _upload

    body = b"%PDF-1.4\n" + name.encode() + b"\n%%EOF\n"
    up = _upload(h, f"{name}.pdf", body, kind="document", entity_type="ticket", entity_id=f"t-{name}")
    f = requests.post(f"{API}/uploads/{up['id']}/complete", headers=h, timeout=60).json()
    url = requests.get(f"{API}/files/{f['id']}/url", headers=h, timeout=30).json()["url"]
    return f["id"], url, body


def test_signed_file_link_opens_for_its_own_company_only():
    """MC3-r1: a non-home company's own signed link answered 404 (the no-user request ran as the home company). Now it
    runs as the company the signature binds: own link opens (no session, as a browser), moved or tampered fails."""
    from tests.test_mc2_company import _create

    hk = _h()
    _, a = _create()
    _, b = _create()
    ha, hb = ({"Authorization": f"Bearer {x['access_token']}"} for x in (a, b))
    cid_a, cid_k = a["user"]["company_id"], requests.get(f"{API}/auth/me", headers=hk, timeout=30).json()["company_id"]
    fa, ua, body_a = _own_file(ha, "mc3r1-a")
    fb, _, _ = _own_file(hb, "mc3r1-b")
    _, uk, body_k = _own_file(hk, "mc3r1-kkt")
    r = requests.get(BASE + ua, timeout=60)
    assert r.status_code == 200 and r.content == body_a  # A's own link opens
    r = requests.get(BASE + uk, timeout=60)
    assert r.status_code == 200 and r.content == body_k  # KKT unchanged
    assert requests.get(BASE + ua.replace(fa, fb), timeout=30).status_code == 403  # A's link pointed at B's file
    assert requests.get(BASE + ua.replace(f"c={cid_a}", f"c={cid_k}"), timeout=30).status_code == 403  # tampered c
    assert requests.get(BASE + ua.replace("c=", "c=x"), timeout=30).status_code == 403


def test_signed_export_link_opens_for_a_non_home_company():
    """MC3-r1: the export download link (no session) runs as the company its signature binds."""
    import time

    from tests.test_mc2_company import _create

    _, a = _create()
    h = {"Authorization": f"Bearer {a['access_token']}"}
    uid, cid = a["user"]["id"], a["user"]["company_id"]
    code = (
        "import asyncio,json,sys\nsys.path.insert(0,'.')\nfrom core import company_scope as cs\n"
        "from routers import exports as ex\n"
        "async def go():\n"
        "    async def produce():\n        return [['row', 1]]\n"
        f"    with cs.use_company({cid!r}):\n"
        f"        job = await ex.start_export({{'id': {uid!r}, 'company_id': {cid!r}}}, 'collections', 'Collections',"
        " 'as of today', ['Name', 'Amount'], produce, ['TOTAL', 1])\n"
        "        await asyncio.sleep(2)\n    print(json.dumps(job, default=str))\nasyncio.run(go())\n"
    )
    p = subprocess.run([sys.executable, "-c", code], cwd=HERE, env={**os.environ, "DB_NAME": TEST_DB},
                       capture_output=True, text=True, timeout=120)  # fmt: skip
    assert p.returncode == 0, p.stderr[-1500:]
    job = json.loads(p.stdout.strip().splitlines()[-1])
    for _ in range(20):
        e = requests.get(f"{API}/exports/{job['id']}", headers=h, timeout=30).json()
        if e.get("status") in ("DONE", "FAILED"):
            break
        time.sleep(0.5)
    assert e["status"] == "DONE" and e["download_url"], e
    assert requests.get(BASE + e["download_url"], timeout=30).status_code == 200
    tampered = e["download_url"].replace(f"c={cid}", "c=x" + cid[1:])
    assert requests.get(BASE + tampered, timeout=30).status_code == 403


def _ts7101():
    r = requests.post(f"{API}/auth/staff/login", json={"code": "TS7101", "phone": "9876571001", "pin": "582913"},
                      headers={"X-Rate-Limit-Bypass": BYPASS_TOKEN}, timeout=30)  # fmt: skip
    assert r.status_code == 200, r.text[:300]
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["user"]["company_id"]


def test_no_user_links_of_a_non_home_company_open():
    """MC3-r1: share links, printed verification codes and visitor links of a non-home company (TS7101, the proof's
    company A in the preview snapshot) open; before, each looked only in the home company."""
    import base64
    import hashlib
    import hmac

    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    h, cid = _ts7101()
    bk = requests.get(f"{API}/bookings", params={"page_size": 1}, headers=h, timeout=30).json()["items"][0]
    g = requests.post(f"{API}/docgen/generate", json={"type": "statement", "booking_id": bk["id"]}, headers=h,
                      timeout=120)  # fmt: skip
    assert g.status_code in (200, 201), g.text[:300]
    doc = g.json()
    share = requests.post(f"{API}/docgen/{doc['id']}/share", headers=h, timeout=30).json()
    assert requests.get(BASE + share["url"], timeout=60).status_code == 200  # share link (no session)
    v = db.doc_verifications.find_one({"company_id": cid})  # a code printed on one of A's demand / receipt letters
    assert v, "TS7101 has a printed verification code"
    r = requests.get(f"{API}/public/verify/{v['code']}", timeout=30).json()
    assert r["valid"] and r["number"] == v["number"]  # printed code verifies
    visit = db.site_visits.find_one({"company_id": cid, "status": {"$nin": ["Completed", "No-show"]}})
    assert visit, "TS7101 has a site visit"
    raw = base64.urlsafe_b64encode(json.dumps({"t": "visit", "v": visit["id"]}, separators=(",", ":")).encode())
    raw = raw.decode().rstrip("=")
    tok = f"{raw}.{hmac.new(os.environ['JWT_SECRET'].encode(), raw.encode(), hashlib.sha256).hexdigest()[:24]}"
    assert requests.get(f"{API}/public/site-visits/{tok}", timeout=30).status_code == 200  # the visitor's link


def test_missing_storage_object_is_404_file_not_available():
    """A file whose stored object is gone answers 404 "File not available" (was a 500 mid-stream), on both stores."""
    from pymongo import MongoClient

    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    hk = _h()
    for key in (f"docs/mc3r1-gone-{uuid.uuid4().hex}.pdf", f"sb:documents/mc3r1-gone-{uuid.uuid4().hex}.pdf"):
        fid, url, _ = _own_file(hk, "mc3r1-gone")
        db.files.update_one({"id": fid}, {"$set": {"storage_key": key}, "$unset": {"legacy_storage_key": 1}})
        r = requests.get(BASE + url, timeout=30, allow_redirects=False)
        if r.status_code == 307:  # Supabase signs a view URL without checking the object: the store answers there
            continue
        assert r.status_code == 404, (key, r.status_code, r.text[:200])
        assert r.json()["detail"] == "File not available" and r.json()["code"] == "FILE_SOURCE_MISSING"
    r = requests.get(f"{API}/files/variants/{'e' * 64}.webp", timeout=30)  # a public variant whose object is gone
    assert r.status_code == 404 and r.json()["detail"] == "File not available"


def test_ops_ring_holds_route_templates_not_record_ids():
    """MC3-r2 (iteration_70): /api/admin/ops showed raw paths with another company's record ids to KKT admins."""
    from starlette.requests import Request

    import infra

    def req(path, route=None):
        scope = {"type": "http", "method": "GET", "path": path, "query_string": b"t=secret", "headers": []}
        if route:
            scope["route"] = type("R", (), {"path": route})()
        return Request(scope)

    fid = "6b0f2c1e-9d7a-4c35-8e21-0f4d2b9a7c11"
    assert infra.route_template(req(f"/api/files/{fid}/download", "/api/files/{file_id}/download")) == (
        "/api/files/{file_id}/download"
    )
    assert infra.route_template(req(f"/api/nope/{fid}/x/12345/BK-2627-0042")) == "/api/nope/{id}/x/{id}/{id}"
    assert infra.route_template(req("/api/bookings")) == "/api/bookings"
    h = {"Authorization": f"Bearer {session_token('admin@kkt.in', TEST_PASSWORD)}"}
    requests.get(f"{BASE}/api/files/{fid}/download?sig=abc", headers=h, timeout=30)
    ops = requests.get(f"{BASE}/api/admin/ops", headers=h, timeout=60).json()
    assert fid not in json.dumps(ops) and "sig=abc" not in json.dumps(ops)
