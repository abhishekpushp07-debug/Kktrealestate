"""Receipt numbers are gap-free (REQ-28/38, REQ-483/487): a refused or failed post consumes no number in any series
(internal receipt no, tax invoice, P5 receipt) — validation refusals, cap refusals, a busy booking lock, an exception
mid-write — and 20 concurrent posts over two servers stay unique and contiguous. Runs in standalone and replica set."""

import concurrent.futures as cf
import os
import re
import subprocess
import sys
import time
import uuid
from datetime import date

import pytest
import requests
from pymongo import MongoClient

from tests.conftest import BASE, TEST_DB
from tests.test_phase3j_iter21 import _book_with_bill, _modes, _pay
from tests.test_phaseR0 import _account_pay, _acct, _get

API = f"{BASE}/api"
DB = MongoClient(os.environ["MONGO_URL"])[TEST_DB]


def _fy():
    from services.numbering import financial_year

    return financial_year(date.today(), 4)


def _seqs() -> list[int]:
    fy = _fy()
    out = []
    for d in DB.payments.find({"receipt_number": {"$regex": f"{fy}\\D\\d+$"}}, {"receipt_number": 1}):
        out.append(int(re.search(r"(\d+)$", d["receipt_number"]).group(1)))
    return sorted(out)


def _assert_no_new_gap(since: int):
    s = [x for x in _seqs() if x > since]
    assert s == list(range(since + 1, since + 1 + len(s))), (since, s[:10], len(s))
    audit = _get(_H[0], "/doc-series/audit").json()
    assert audit["broken"] == [], audit


_H: list = []


@pytest.fixture(scope="module")
def h(admin_headers):
    _H.append(admin_headers)
    return admin_headers


@pytest.fixture(scope="module")
def bk(h):
    return _book_with_bill(h)


def _start():
    s = _seqs()
    return s[-1] if s else 0


def test_cap_refusal_consumes_no_number(h, bk):
    s0 = _start()
    mo = _modes(h)
    ref = {"number": f"UPI{uuid.uuid4().hex[:8]}", "date": date.today().isoformat()}
    r = _pay(h, bk, mo["UPI"], 9_99_99_999, allocation="manual", against="FLAT_VALUE", payment_category="Account",
             bank_account_id=_acct(h), instrument=ref)  # fmt: skip
    assert r.status_code == 409 and r.json()["code"] == "BUCKET_EXCEEDS_AGREED", r.text
    ok = _account_pay(h, bk, mo, 1_000)
    assert ok.status_code == 201, ok.text
    _assert_no_new_gap(s0)


def test_validation_refusals_consume_no_number(h, bk):
    s0 = _start()
    mo = _modes(h)
    line = next(l for l in bk["other_charges"] if l.get("line_id"))
    r = _pay(h, bk, mo["CASH"], 500, allocation="manual", against="OTHER_CHARGE", other_charge_line_id=line["line_id"])
    assert r.status_code == 422 and r.json()["code"] == "P5_NOT_FOR_ACCOUNT", r.text
    r = _pay(h, bk, mo["CASH"], 500, allocation="manual", against="FLAT_VALUE", payment_category="Account")
    assert r.status_code == 422 and r.json()["code"] == "SHARE_MISMATCH", r.text
    assert _pay(h, bk, mo["CASH"], 700, allocation="auto").status_code == 201
    _assert_no_new_gap(s0)


def test_busy_lock_consumes_no_number(h, bk):
    from datetime import UTC, datetime, timedelta

    s0 = _start()
    name = f"booking:{bk['id']}"
    DB.locks.update_one(
        {"name": name},
        {"$set": {"owner": "test-holder", "expires_at": datetime.now(UTC) + timedelta(seconds=40)}},
        upsert=True,
    )
    try:
        r = _pay(h, bk, _modes(h)["CASH"], 800, allocation="auto")
        assert r.status_code == 409 and r.json()["code"] == "BOOKING_BUSY", r.text
    finally:
        DB.locks.delete_one({"name": name, "owner": "test-holder"})
    assert _pay(h, bk, _modes(h)["CASH"], 800, allocation="auto").status_code == 201
    _assert_no_new_gap(s0)


def test_exception_mid_write_consumes_no_number_and_releases_the_cap(h, bk):
    s0 = _start()
    before = DB.bookings.find_one({"id": bk["id"]}, {"summary": 1})["summary"]
    DB.command("collMod", "payments", validator={"amount_paise": {"$ne": 1234_57}}, validationAction="error")
    try:
        r = _pay(h, bk, _modes(h)["CASH"], 1234.57, allocation="auto")
        assert r.status_code >= 500, r.text
    finally:
        DB.command("collMod", "payments", validator={}, validationAction="error")
    after = DB.bookings.find_one({"id": bk["id"]}, {"summary": 1})["summary"]
    assert after.get("paid_paise") == before.get("paid_paise")  # compensation ran
    assert _pay(h, bk, _modes(h)["CASH"], 900, allocation="auto").status_code == 201
    _assert_no_new_gap(s0)


def _second_server(port: int):
    env = {**os.environ, "DB_NAME": TEST_DB, "KKT_ROLE": "test", "BACKUP_ENABLED": "0", "DEMO_AUTO_REFRESH": "false",
           "KKT_STORAGE_GUARD": "1", "KKT_SELF_BASE": f"http://127.0.0.1:{port}"}  # fmt: skip
    log = open(f"/tmp/kkt_test_backend_{port}.log", "w")
    p = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        cwd=os.path.join(os.path.dirname(__file__), ".."), env=env, stdout=log, stderr=subprocess.STDOUT,
    )  # fmt: skip
    for _ in range(90):
        try:
            if requests.get(f"http://127.0.0.1:{port}/api/health", timeout=2).status_code == 200:
                return p
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    p.kill()
    raise RuntimeError("second backend did not start")


@pytest.mark.load_sensitive
def test_twenty_concurrent_over_two_servers_unique_and_contiguous(h):
    port = 8000 + 40 + (os.getpid() % 9)
    srv = _second_server(port)
    try:
        bks = [_book_with_bill(h) for _ in range(3)]
        mo = _modes(h)
        s0 = _start()
        bases = [API, f"http://127.0.0.1:{port}/api"]

        def one(i):
            b = bks[i % 3]
            body = {
                "booking_id": b["id"],
                "amount": 1000 + i,
                "payment_date": date.today().isoformat(),
                "remarks": "gapfree",
            }
            if i % 2:
                body |= {"payment_mode_id": mo["UPI"], "allocation": "auto", "bank_account_id": _acct(h),
                         "instrument": {"number": f"UPI{uuid.uuid4().hex[:8]}", "date": date.today().isoformat()}}  # fmt: skip
            else:
                body |= {"payment_mode_id": mo["CASH"], "allocation": "auto"}
            if i % 5 == 0:
                body["amount"] = 9_99_99_999  # some refused in the middle of the burst
            return requests.post(
                f"{bases[i % 2]}/payments", json=body, headers={**h, "Idempotency-Key": str(uuid.uuid4())}, timeout=90
            )

        with cf.ThreadPoolExecutor(20) as ex:
            rs = list(ex.map(one, range(20)))
        good = [r for r in rs if r.status_code == 201]
        assert len(good) >= 12 and all(r.status_code in (201, 409) for r in rs), [
            r.text for r in rs if r.status_code not in (201, 409)
        ][:2]
        nums = [r.json()["receipt_number"] for r in good]
        assert len(set(nums)) == len(nums)
        _assert_no_new_gap(s0)
    finally:
        srv.kill()
