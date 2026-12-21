"""FLK-S1 (lab only, never app code): after test_statement_needs_customer, record what the test saw (FLAKE_DIAG_OUT).
Use: PYTHONPATH=tools/lab pytest -p flake_diag ..."""

import json
import os
import time

import pytest
import requests

OUT = os.environ.get("FLAKE_DIAG_OUT", "/tmp/flake_diag.jsonl")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if call.when != "call" or item.name != "test_statement_needs_customer":
        return
    try:
        _diag(item, rep)
    except Exception as e:  # noqa: BLE001 (a diagnostic never breaks the run)
        with open(OUT, "a") as f:
            f.write(json.dumps({"diag_error": repr(e)}) + "\n")


def _diag(item, rep):
    from pymongo import MongoClient

    g = item.module.__dict__
    H = item.funcargs.get("admin")
    base = g["BASE"] + "/api"
    d = requests.get(f"{base}/reports/v3/customer-statement", headers=H, timeout=30).json()
    opts = d["options"]["customer"][:4]
    cid = opts[0]["value"]
    db = MongoClient(os.environ["MONGO_URL"])[
        os.environ.get("KKT_TEST_DB") or g.get("TEST_DB") or os.environ["DB_NAME"]
    ]
    bks = list(db.bookings.find({"customer_id": cid}, {"_id": 0, "id": 1, "status": 1, "created_at": 1, "booking_date": 1, "customer_name": 1}))  # fmt: skip
    led = list(
        db.ledger_entries.find({"booking_id": {"$in": [b["id"] for b in bks]}}, {"_id": 0, "date": 1, "kind": 1})
    )
    s = requests.get(f"{base}/reports/v3/customer-statement", headers=H, params={"customer": cid}, timeout=30).json()
    rec = {"at": time.strftime("%H:%M:%S", time.gmtime()), "outcome": rep.outcome, "first4": [o.get("label") for o in opts],
           "bookings": bks, "ledger_n": len(led), "ledger_dates": sorted({x["date"] for x in led})[:3],
           "as_of": s.get("as_of") or s.get("meta"), "count_now": s["count"]}  # fmt: skip
    with open(OUT, "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")
