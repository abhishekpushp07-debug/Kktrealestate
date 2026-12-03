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
