"""CM (REQ-1257…1266, Q-283): a read-model flush never consumes another company's marks. Each case runs in a real
process against the session's test DB copy: a write marks its scopes exactly as read_models._on_change does, then
flushes run in the contexts the server uses (a sweep turn = each_company's use_company, the debounced task). Home,
the tower summary and the marks are then checked against the source. Every case restores what it changed."""

import json
import os
import subprocess
import sys

import pytest

from tests.conftest import TEST_DB

HERE = os.path.join(os.path.dirname(__file__), "..")

SCRIPT = r"""
import asyncio, json, sys, time
sys.path.insert(0, ".")
from core import company_scope as cs
from db import db
from services import read_models as rm, read_model_state as st

CASE = sys.argv[1]
OUT = {"case": CASE}


async def companies():
    with cs.platform("test: pick two companies with an Available flat"):
        rows = await db.flats.aggregate([
            {"$match": {"status": "Available", "is_active": True}},
            {"$group": {"_id": "$company_id", "n": {"$sum": 1}, "flat": {"$first": "$id"}}},
            {"$sort": {"n": -1}}]).to_list(None)
    return rows[0]["_id"], rows[1]["_id"]


async def pick(co, skip=()):
    with cs.use_company(co, "test"):
        f = await db.flats.find_one({"status": "Available", "is_active": True, "id": {"$nin": list(skip)}}, {"_id": 0})
    return f


async def write(co, f, status="Blocked"):
    # the business write + exactly the marks read_models._on_change makes for a flat event
    with cs.use_company(co, "test"):
        await db.flats.update_one({"id": f["id"]}, {"$set": {"status": status}})
        await st.persist(project_id=f["project_id"], block_id=f["block_id"])
        rm.mark_dirty(project_id=f["project_id"], block_id=f["block_id"])


async def sync(co, f):
    # bring the read models of this flat's tower / project / company in line with the source (setup + cleanup)
    with cs.use_company(co, "test"):
        await rm.refresh_block(f["block_id"])
        await rm.refresh_project(f["project_id"])
        await rm.compute_dashboard(co, None)


async def truth(co, f):
    with cs.use_company(co, "test"):
        return (await rm._units({"company_id": co}))["available"], (await rm._units({"block_id": f["block_id"]}))["available"]


async def shown(co, f):
    with cs.use_company(co, "test"):
        home = (await rm.get_dashboard(co, None))["payload"]["totals"]["available"]
        blk = (await db.block_summaries.find_one({"block_id": f["block_id"]}, {"_id": 0, "units": 1}))["units"]["available"]
    return home, blk


async def fresh_within(co, f, limit_s=5.0):
    t0 = time.time()
    want = await truth(co, f)
    got = None
    while time.time() - t0 < limit_s:
        got = await shown(co, f)
        if got[1] == want[1] and await _home_ok(co):
            return True, round((time.time() - t0) * 1000), want, got
        await asyncio.sleep(0.2)
    return False, None, want, got


async def _home_ok(co):
    # Home counts only non-load-test projects; compare with the same exclusion
    with cs.use_company(co, "test"):
        lt = [p["id"] async for p in db.projects.find({"company_id": co, "load_test": True}, {"_id": 0, "id": 1})]
        want = (await rm._units({"company_id": co, "project_id": {"$nin": lt}}))["available"]
        home = (await rm.get_dashboard(co, None))["payload"]["totals"]["available"]
    return home == want


async def marks_of(f):
    return await db.read_model_marks.count_documents({"_id": {"$in": [f"p:{f['project_id']}", f"b:{f['block_id']}"]}})


async def idle():
    # wait until this process has no pending flush (debounced task finished), max 10 s
    t0 = time.time()
    while st.pending() and time.time() - t0 < 10:
        await asyncio.sleep(0.05)
    return not st.pending()


async def main():
    A, B = await companies()  # A = the company with the most Available flats (KKT on the lab copy), B = another
    OUT.update(a=A[:8], b=B[:8])
    fa, fb = await pick(A), await pick(B)
    changed = [(A, fa), (B, fb)]
    for co, f in changed:
        await sync(co, f)
    await idle()
    try:
        if CASE == "foreign_sweep":
            await write(A, fa)
            with cs.use_company(B, "job:read_model_sweep"):
                await rm.flush()  # B's sweep turn runs while A's write waits in its debounce
            OUT["a_marks_after_b_turn"] = await marks_of(fa)
            ok, ms, want, got = await fresh_within(A, fa)
            OUT.update(fresh=ok, ms=ms, want=want, got=got, idle=await idle(), marks_left=await marks_of(fa))
        elif CASE == "same_window":
            await write(A, fa)
            await write(B, fb)  # both inside one debounce window; the task was created by A's write (A's context)
            OUT["task_done"] = await idle()  # read only after the debounced flush (readers during it serve from source)
            okA, msA, wantA, gotA = await fresh_within(A, fa, limit_s=0.5)
            okB, msB, wantB, gotB = await fresh_within(B, fb, limit_s=0.5)
            OUT.update(fresh=okA and okB, a=[okA, msA, wantA, gotA], b=[okB, msB, wantB, gotB], idle=await idle(),
                       marks_left=await marks_of(fa) + await marks_of(fb))
        elif CASE == "legacy_shared":
            # a mark left by another replica / a crashed process / the OLD code (no owner field), nothing in memory
            with cs.use_company(A, "test"):
                await db.flats.update_one({"id": fa["id"]}, {"$set": {"status": "Blocked"}})
            old = __import__("datetime").datetime.now(__import__("datetime").UTC) - __import__("datetime").timedelta(seconds=30)
            for k in (f"p:{fa['project_id']}", f"b:{fa['block_id']}"):
                await db.read_model_marks.update_one({"_id": k}, {"$set": {"at": old}}, upsert=True)
            await st.load_shared(older_than_s=rm.DEBOUNCE_S + 3)  # what sweep_loop does first
            for co in (B, A):  # B's turn first: the turn that used to swallow A's marks
                with cs.use_company(co, "job:read_model_sweep"):
                    await rm.flush()
            ok, ms, want, got = await fresh_within(A, fa)
            OUT.update(fresh=ok, ms=ms, want=want, got=got, idle=await idle(), marks_left=await marks_of(fa))
        elif CASE == "deleted_scope":
            gone = "cm-gone-" + __import__("uuid").uuid4().hex[:8]
            await st.persist(block_id=gone)
            rm.mark_dirty(block_id=gone)
            t0 = time.time()
            OUT["idle"] = await idle()
            OUT["ms"] = round((time.time() - t0) * 1000)
            OUT["marks_left"] = await db.read_model_marks.count_documents({"_id": f"b:{gone}"})
            OUT["summary_left"] = await db.block_summaries.count_documents({"block_id": gone})
            OUT["fresh"] = OUT["marks_left"] == 0 and OUT["summary_left"] == 0 and OUT["idle"]
        elif CASE == "all_mark":
            # B's figures moved with no scope mark; an "all" mark is pending (a busy copy left it); A's turn runs first
            with cs.use_company(B, "test"):
                await db.flats.update_one({"id": fb["id"]}, {"$set": {"status": "Blocked"}})
            await st.persist(all_=True)
            st.dirty["all"] = True
            for co in (A, B):
                with cs.use_company(co, "job:read_model_sweep"):
                    await rm.flush()
            ok, ms, want, got = await fresh_within(B, fb, limit_s=0.5)
            OUT.update(fresh=ok, want=want, got=got, idle=await idle(),
                       all_left=await db.read_model_marks.count_documents({"_id": "all"}))
        elif CASE == "spin_guard":
            # only another company's marks are pending while the debounced task runs: it must finish, not spin
            calls = {"n": 0}
            real = rm._flush

            async def counted(*a, **k):
                calls["n"] += 1
                return await real(*a, **k)

            rm._flush = counted
            rm.DEBOUNCE_S = 0.05
            await write(B, fb)
            with cs.use_company(A, "job:read_model_sweep"):
                await rm.flush()
            OUT["idle"] = await idle()
            OUT["flush_calls"] = calls["n"]
            ok, ms, want, got = await fresh_within(B, fb)
            OUT.update(fresh=ok and calls["n"] <= 6, marks_left=await marks_of(fb))
            rm._flush = real
        elif CASE == "single_company":
            # one company: the same leases, one clear (= one __v bump) and one cache drop per flush as before the fix
            seen = {"lease": [], "clear": 0, "inval": 0}
            rl, rc, ri = st.lease, st.clear, rm._invalidate_read_caches

            async def lease(keys):
                seen["lease"].append(sorted(keys))
                return await rl(keys)

            async def clear(*a, **k):
                seen["clear"] += 1
                return await rc(*a, **k)

            async def inval():
                seen["inval"] += 1
                return await ri()

            st.lease, st.clear, rm._invalidate_read_caches = lease, clear, inval
            v0 = await st.version()
            await write(A, fa)
            OUT["idle"] = await idle()
            v1 = await st.version()
            ok, ms, want, got = await fresh_within(A, fa)
            pid, bid = fa["project_id"], fa["block_id"]
            OUT.update(seen=seen, bumps=v1 - v0, marks_left=await marks_of(fa),
                       fresh=ok and seen["lease"] == [sorted([f"b:{bid}", f"p:{pid}", f"co:{A}"])]
                       and seen["clear"] == 1 and seen["inval"] == 1 and v1 - v0 == 2)
            st.lease, st.clear, rm._invalidate_read_caches = rl, rc, ri
    finally:
        for co, f in changed:
            with cs.use_company(co, "test"):
                await db.flats.update_one({"id": f["id"]}, {"$set": {"status": "Available"}})
        await idle()
        for co, f in changed:
            await sync(co, f)
        await db.read_model_marks.delete_many({"_id": "all"})
    print("CMRESULT " + json.dumps(OUT, default=str))


asyncio.run(main())
"""

CASES = ["foreign_sweep", "same_window", "legacy_shared", "deleted_scope", "all_mark", "spin_guard", "single_company"]


def _run(case: str) -> dict:
    env = {**os.environ, "DB_NAME": TEST_DB}
    p = subprocess.run(
        [sys.executable, "-c", SCRIPT, case],
        check=False,
        cwd=HERE,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    line = next((x for x in p.stdout.splitlines() if x.startswith("CMRESULT ")), None)
    assert p.returncode == 0 and line, p.stdout[-2000:] + p.stderr[-4000:]
    return json.loads(line[len("CMRESULT ") :])


@pytest.mark.load_sensitive
@pytest.mark.parametrize("case", CASES)
def test_cm_read_model_owner(case):
    r = _run(case)
    print(json.dumps(r))
    assert r["fresh"], r
    assert r.get("idle", True), r
    assert r.get("marks_left", 0) == 0, r
    if case == "foreign_sweep":
        assert r["a_marks_after_b_turn"] == 2, r  # REQ-1257: B's turn left A's marks pending in read_model_marks
    if case == "all_mark":
        assert r["all_left"] == 0, r  # cleared only after every company's recompute
