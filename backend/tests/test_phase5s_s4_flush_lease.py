"""5S S4: two copies never flush the same read-model scope at once. Two real processes mark the same project dirty and
flush together; refresh_project is slowed and logs its start/end. The intervals must not overlap, and the copy that
found the scope busy must leave it marked (so the sweep redoes it and readers serve it from source meanwhile)."""

import os
import subprocess
import sys
import uuid

from pymongo import MongoClient

from tests.conftest import TEST_DB

HERE = os.path.join(os.path.dirname(__file__), "..")

SCRIPT = r"""
import asyncio, os, sys, time
sys.path.insert(0, ".")
from db import db
from services import read_models as rm, read_model_state as st, duty
PID, GO = sys.argv[1], float(sys.argv[2])
async def slow(pid):
    t0 = time.time()
    await asyncio.sleep(1.5)
    await db.lease_probe.insert_one({"pid": pid, "owner": os.getpid(), "t0": t0, "t1": time.time()})
async def noop(*a, **k):
    return None
rm.refresh_project, rm.refresh_dashboards, rm._invalidate_read_caches, duty.idle = slow, noop, noop, noop
async def main():
    st.dirty["projects"].add(PID)
    while time.time() < GO:
        await asyncio.sleep(0.005)
    await rm.flush()
asyncio.run(main())
"""


def test_two_copies_never_flush_one_scope_at_once():
    pid = f"lease-{uuid.uuid4().hex[:8]}"
    env = {**os.environ, "DB_NAME": TEST_DB}
    import time

    go = str(time.time() + 6)  # both start their flush at the same instant
    procs = [subprocess.Popen([sys.executable, "-c", SCRIPT, pid, go], cwd=HERE, env=env) for _ in range(2)]
    assert all(p.wait(timeout=90) == 0 for p in procs)
    db = MongoClient(os.environ["MONGO_URL"])[TEST_DB]
    runs = sorted(db.lease_probe.find({"pid": pid}, {"_id": 0}), key=lambda r: r["t0"])
    marked = db.read_model_marks.find_one({"_id": f"p:{pid}"})
    db.lease_probe.delete_many({"pid": pid})
    db.read_model_marks.delete_many({"_id": f"p:{pid}"})
    db.read_model_leases.delete_many({"_id": f"p:{pid}"})
    assert len(runs) == 1, runs  # the second copy found the scope leased and did not refresh it too
    assert marked, "the busy copy must leave the scope marked for the sweep"
    assert db.read_model_leases.count_documents({"_id": f"p:{pid}"}) == 0  # released after the flush
