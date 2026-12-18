"""Phase A3-1: the one flat status rule set (REQ-839…843) and the Q-149 race drill."""

import concurrent.futures as cf
import os
import time
import uuid
from datetime import date

import requests

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.flat_claims import own_flats
from tests.test_phase_a1a_powerful import _db

API = f"{BASE}/api"


def _post(h, path, body):
    return requests.post(f"{API}{path}", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4())}, timeout=120)


def _st(ids):
    return {f["id"]: f for f in _db().flats.find({"id": {"$in": ids}}, {"_id": 0})}


def _book(h, f, cust):
    p = f["price"]
    return _post(h, "/bookings", {"flat_id": f["id"], "customer_id": cust, "booking_date": date.today().isoformat(),
                                  "agreement_value": p, "cash_agreed": round(p * 0.6, 2),
                                  "account_agreed": round(p - round(p * 0.6, 2), 2)})  # fmt: skip


def _cust(h):
    return requests.get(f"{API}/customers", headers=h, params={"page_size": 20}, timeout=30).json()["items"]


def test_any_to_any_in_one_step_and_reasons_required(admin_headers):
    f = own_flats(API, admin_headers, 3)
    ids = [x["id"] for x in f]
    r = _post(admin_headers, "/inventory/status", {"flat_ids": ids, "status": "Not for sale"})
    assert r.status_code == 422, r.text  # a reason is required
    for target in ("Not for sale", "Blocked", "Hold", "Not for sale", "Available"):
        body = {"flat_ids": ids, "status": target, "reason": "A3 test", "note": "A3 test"}
        if target == "Hold":
            assert _post(admin_headers, "/inventory/status", {**body, "note": None}).status_code == 422  # no expiry
            body |= {"hold_days": 7}
        r = _post(admin_headers, "/inventory/status", body)
        assert r.status_code == 200, r.text
        out = r.json()
        assert out["summary"] == {"changed": 3, "skipped": 0}, out
        assert {f["status"] for f in _st(ids).values()} == {target}
    audits = _db().audit_logs.count_documents({"entity_id": {"$in": ids}, "after.batch_id": {"$exists": True}})
    assert audits == 15


def test_booked_never_changed_and_version_mismatch_skipped(admin_headers):
    f = own_flats(API, admin_headers, 3)
    cust = _cust(admin_headers)[0]["id"]
    assert _book(admin_headers, f[0], cust).status_code in (200, 201)
    ids = [x["id"] for x in f]
    r = _post(admin_headers, "/inventory/status", {"flat_ids": ids, "status": "Blocked", "reason": "A3 test",
                                                   "versions": {f[1]["id"]: 999}})  # fmt: skip
    out = r.json()
    codes = {s["flat_id"]: s["code"] for s in out["skipped"]}
    assert codes == {f[0]["id"]: "LOCKED", f[1]["id"]: "VERSION"}, out
    assert [c["flat_id"] for c in out["changed"]] == [f[2]["id"]]
    assert _st(ids)[f[0]["id"]]["status"] == "Booked"


def test_undo_restores_only_untouched_flats(admin_headers):
    f = own_flats(API, admin_headers, 2)
    ids = [x["id"] for x in f]
    out = _post(admin_headers, "/inventory/status", {"flat_ids": ids, "status": "Hold", "hold_days": 3,
                                                     "note": "A3 undo"}).json()  # fmt: skip
    assert out["undo_token"]
    _post(admin_headers, "/inventory/status", {"flat_ids": [ids[1]], "status": "Blocked", "reason": "touched"})
    u = _post(admin_headers, "/inventory/status/undo", {"token": out["undo_token"]}).json()
    assert u["restored"] == [ids[0]] and [s["flat_id"] for s in u["skipped"]] == [ids[1]], u
    st = _st(ids)
    assert st[ids[0]]["status"] == "Available" and not st[ids[0]].get("hold")
    assert st[ids[1]]["status"] == "Blocked"
    assert _post(admin_headers, "/inventory/status/undo", {"token": out["undo_token"]}).status_code == 410


def test_others_hold_needs_release_any(admin_headers):
    sales = {"Authorization": f"Bearer {session_token('sales@kkt.in', TEST_PASSWORD)}"}
    f = own_flats(API, admin_headers, 2)
    ids = [x["id"] for x in f]
    _post(admin_headers, "/inventory/status", {"flat_ids": [ids[0]], "status": "Hold", "hold_days": 3, "note": "admin"})
    _post(sales, "/inventory/status", {"flat_ids": [ids[1]], "status": "Hold", "hold_days": 3, "note": "mine"})
    out = _post(sales, "/inventory/status", {"flat_ids": ids, "status": "Available"}).json()
    assert [s["code"] for s in out["skipped"]] == ["NOT_YOUR_HOLD"] and out["changed"][0]["flat_id"] == ids[1], out
    old = _post(sales, "/inventory/bulk", {"flat_ids": [ids[0]], "action": "release"}).json()
    assert old["done"] == 0 and old["skipped"][0]["code"] == "NOT_YOUR_HOLD", old  # the old path keeps the same rule
    assert _post(admin_headers, "/inventory/status", {"flat_ids": [ids[0]], "status": "Available"}).json()["changed"]


def test_race_status_changes_and_bookings_on_the_same_flats(admin_headers):
    """Q-149: 20 parallel status changes + 10 parallel bookings on the same 30 flats."""
    flats = own_flats(API, admin_headers, 30)
    ids = [f["id"] for f in flats]
    cust = _cust(admin_headers)
    targets = ["Hold", "Blocked", "Not for sale", "Available"]

    def status(i):
        t = targets[i % 4]
        body = {"flat_ids": ids, "status": t, "reason": "race", "note": "race", "hold_days": 2 if t == "Hold" else None}
        r = _post(admin_headers, "/inventory/status", body)
        return ("s", r.status_code, r.json() if r.status_code == 200 else r.text[:200])

    def book(i):
        r = _book(admin_headers, flats[i * 3], cust[i % len(cust)]["id"])
        return ("b", r.status_code, flats[i * 3]["id"] if r.status_code in (200, 201) else r.text[:120])

    with cf.ThreadPoolExecutor(30) as ex:
        res = list(ex.map(lambda k: status(k) if k < 20 else book(k - 20), range(30)))
    assert all(c == 200 for t, c, _ in res if t == "s"), [x for x in res if x[0] == "s" and x[1] != 200]
    booked = {x for t, c, x in res if t == "b" and c in (200, 201)}
    final = _st(ids)
    assert {i for i, f in final.items() if f["status"] == "Booked"} == booked  # 0 booked flats changed
    changed = [c for t, _, o in res if t == "s" for c in o["changed"]]
    assert not [c for c in changed if c["flat_id"] in booked and c["to"] != "Booked" and c["from"] == "Booked"]
    db = _db()
    rows = db.audit_logs.count_documents({"entity_id": {"$in": ids}, "after.batch_id": {"$in": [
        o["batch_id"] for t, _, o in res if t == "s"]}})  # fmt: skip
    assert rows == len(changed)  # 0 missing audit rows
    # 0 lost updates: each flat's last applied change (by version) is its final status
    for i, f in final.items():
        if i in booked:
            continue
        last = db.audit_logs.find_one({"entity_id": i, "after.batch_id": {"$exists": True}}, sort=[("after.version", -1),
                                      ("created_at", -1)])  # fmt: skip
        if last:
            assert last["after"]["status"] == f["status"], (i, last["after"]["status"], f["status"])
    # FLK1: the block's counts follow each status change after it commits; read them once they have settled (the
    # flats of the whole block, other tests' too), up to 20 s. A count that never matches still fails below.
    for _ in range(40):
        blk = db.blocks.find_one({"id": flats[0]["block_id"]}, {"_id": 0, "unit_counts": 1})["unit_counts"]
        sts = [f["status"] for f in db.flats.find({"block_id": flats[0]["block_id"]}, {"_id": 0, "status": 1})]
        if blk.get("booked", 0) == sts.count("Booked") and blk.get("available", 0) == sts.count("Available"):
            break
        time.sleep(0.5)
    assert blk.get("booked", 0) == sts.count("Booked") and blk.get("available", 0) == sts.count("Available"), blk


def test_wizard_picker_shows_unavailable_with_holder_and_release_makes_pickable(admin_headers):
    sales = {"Authorization": f"Bearer {session_token('sales@kkt.in', TEST_PASSWORD)}"}
    f = own_flats(API, admin_headers, 2)
    ids = [x["id"] for x in f]
    _post(admin_headers, "/inventory/status", {"flat_ids": [ids[0]], "status": "Hold", "hold_days": 3, "note": "other"})
    _post(admin_headers, "/inventory/status", {"flat_ids": [ids[1]], "status": "Blocked", "reason": "A3 picker"})
    block = _st(ids)[ids[0]]["block_id"]

    def grid(h, extra=True):
        q = {"bookable_for": "", **({"with_unavailable": "true"} if extra else {})}
        g = requests.get(f"{API}/blocks/{block}/grid", headers=h, params=q, timeout=30).json()
        return {x["id"]: x for fl in g["floors"] for x in fl["flats"]}

    old = grid(sales, extra=False)
    assert ids[0] not in old and ids[1] not in old  # the old picker contract is unchanged
    new = grid(sales)
    assert new[ids[0]]["pickable"] is False and new[ids[0]]["holder"], new[ids[0]]
    assert new[ids[1]]["pickable"] is False  # display masking unchanged: sales may see it as "Sold"
    real = _st(list(new))
    assert all(real[i]["status"] not in ("Booked", "Sold") for i in new)
    assert grid(admin_headers)[ids[1]]["status"] == "Blocked"
    assert _post(admin_headers, "/inventory/status", {"flat_ids": ids, "status": "Available"}).json()["changed"]
    after = grid(sales)
    assert after[ids[0]]["pickable"] and after[ids[1]]["pickable"]


def test_harness_probes_refuse_the_preview_api_and_db():
    import subprocess

    for args in (["golden.py", "dump", "--base", "http://localhost:8001", "--db", "kkt_x", "--out", "/tmp/g.gz"],
                 ["golden.py", "dump", "--base", "http://127.0.0.1:8061", "--db", os.environ["DB_NAME"], "--out", "/tmp/g.gz"],
                 ["fin_golden.py", "--base", f"{BASE}", "--out", "/tmp/f.gz"],
                 ["fin_golden.py", "--base", "http://127.0.0.1:8062", "--db", os.environ["DB_NAME"], "--out", "/tmp/f.gz"]):  # fmt: skip
        r = subprocess.run(["python", *args], cwd=os.path.join(os.path.dirname(__file__), "..", "tools"),
                           capture_output=True, text=True, timeout=60)  # fmt: skip
        assert r.returncode != 0 and "REFUSED" in r.stderr, (args, r.stderr[-300:])
