"""5S S4: a payment leaves Masters, inventory reports and the static Home parts cached; every money stamp moves."""

import json
import os
import subprocess
import sys

from tests.conftest import TEST_DB

MONEY = ["money_report", "shared"]


def test_money_writes_move_money_stamps_only(admin_headers):
    from pymongo import MongoClient

    cid = MongoClient(os.environ["MONGO_URL"])[TEST_DB].companies.find_one({}, {"id": 1})["id"]
    root = os.path.join(os.path.dirname(__file__), "..")
    r = subprocess.run(
        [sys.executable, "-m", "tools.stamp_probe", TEST_DB, cid], cwd=root, capture_output=True, text=True, timeout=120
    )
    assert r.returncode == 0, r.stderr[-2000:]
    moved = json.loads(r.stdout.strip().splitlines()[-1])
    assert moved["payment.create"] == MONEY  # Masters, inventory and static Home stay cached
    assert moved["waiver.approve"] == MONEY and moved["refund.create"] == MONEY and moved["ledger.rebuild"] == MONEY
    assert moved["demand.raise"] == ["home_static", "money_report", "shared"]  # a bill moves Home's next-milestone part
