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

from tests.conftest import BASE, TEST_DB, TEST_PASSWORD, session_token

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
    env = {**os.environ, "DB_NAME": TEST_DB}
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
    assert rep["PASS"], (p.stdout[-3000:], p.stderr[-2000:])
