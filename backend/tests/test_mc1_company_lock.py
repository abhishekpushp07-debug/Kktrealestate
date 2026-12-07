"""MC1 company lock: the guard (observe / enforce / platform), new-row stamping and the stamping run on a scratch DB."""

import asyncio
import os

import pytest
from motor.motor_asyncio import AsyncIOMotorClient

from core import company_scope as cs
from services.immutable import GuardedDatabase

A, B = "co-a", "co-b"


NAME = f"kkt_mc1_unit_{os.getpid()}"


def handles():
    raw = AsyncIOMotorClient(os.environ["MONGO_URL"])[NAME]  # made inside the test's own event loop
    return raw, cs.ScopedDatabase(GuardedDatabase(raw))


@pytest.fixture
def scratch():
    yield None

    async def drop():
        await AsyncIOMotorClient(os.environ["MONGO_URL"]).drop_database(NAME)

    asyncio.run(drop())


def run(coro):
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def _modes():
    saved, stamp, home = dict(cs.MODES), dict(cs.STAMP), dict(cs.HOME)
    boot, default = dict(cs.BOOT), dict(cs.DEFAULT)
    cs.BOOT["done"], cs.DEFAULT["id"] = True, None  # these tests drive the lock by hand (no stand-alone load)
    cs.MODES.clear()  # start from the import-time lock: an earlier in-process test may have loaded the lab DB's (_boot)
    cs.STAMP["on"], cs.HOME["id"] = False, None
    yield
    cs.BOOT.update(boot)
    cs.DEFAULT.update(default)
    cs.MODES.clear()
    cs.MODES.update(saved)
    cs.STAMP.update(stamp)
    cs.HOME.update(home)


def test_observe_changes_nothing_and_records(scratch):
    async def go():
        raw, db = handles()
        await raw.bookings.insert_many([{"id": "1", "company_id": A}, {"id": "2", "company_id": B}])
        cs.OBS.clear()
        with cs.use_company(A, "test"):
            rows = await db.bookings.find({}, {"_id": 0}).to_list(None)
            n = await db.bookings.count_documents({})
        return rows, n

    rows, n = run(go())
    assert len(rows) == 2 and n == 2  # observe: the same answer as without the guard
    assert any(k[0] == "bookings" and k[2] == "unscoped" for k in cs.OBS)


def test_enforce_adds_company_refuses_without_context_and_platform_passes(scratch):
    cs.MODES["bookings"] = "enforce"

    async def go():
        raw, db = handles()
        await raw.bookings.insert_many([{"id": "1", "company_id": A}, {"id": "2", "company_id": B}])
        with cs.use_company(A):
            mine = await db.bookings.find({}, {"_id": 0}).to_list(None)
            other = await db.bookings.find_one({"id": "2"})
            agg = await db.bookings.aggregate([{"$group": {"_id": None, "n": {"$sum": 1}}}]).to_list(None)
            await db.bookings.insert_one({"id": "3"})
            await db.bookings.update_one({"id": "9"}, {"$set": {"x": 1}}, upsert=True)
            cross = await db.bookings.find_one({"id": "1", "company_id": B})
        with cs.use_company(None):
            with pytest.raises(cs.CompanyScopeError):
                await db.bookings.find_one({"id": "1"})
            with cs.platform("test: cross-company"):
                allrows = await db.bookings.count_documents({})
        r3, r9 = await raw.bookings.find_one({"id": "3"}), await raw.bookings.find_one({"id": "9"})
        return mine, other, agg, cross, allrows, r3, r9

    mine, other, agg, cross, allrows, r3, r9 = run(go())
    assert [r["id"] for r in mine] == ["1"] and other is None and agg[0]["n"] == 1 and cross is None
    assert r3["company_id"] == A and r9["company_id"] == A
    assert allrows == 4


def test_stamping_new_rows_settings_keys_and_audit_home(scratch):
    cs.STAMP["on"] = True
    cs.HOME["id"] = A

    async def go():
        raw, db = handles()
        with cs.use_company(A):
            await db.letter_queue.insert_one({"id": "l1"})
            await db.settings.update_one({"key": "backup_status"}, {"$set": {"value": 1}}, upsert=True)
            await db.settings.update_one({"key": "sla_hours"}, {"$set": {"value": 2}}, upsert=True)
        await raw.audit_logs.insert_many([{"id": "old", "company_id": None}, {"id": "new", "company_id": A}])
        cs.MODES["audit_logs"] = "enforce"
        with cs.use_company(A):
            home_rows = await db.audit_logs.count_documents({})
        with cs.use_company(B):
            b_rows = await db.audit_logs.count_documents({})
        got = [await raw.letter_queue.find_one({"id": "l1"}), await raw.settings.find_one({"key": "backup_status"}),
               await raw.settings.find_one({"key": "sla_hours"})]  # fmt: skip
        return home_rows, b_rows, got

    home_rows, b_rows, (lq, bs, sla) = run(go())
    assert lq["company_id"] == A
    assert "company_id" not in bs  # platform key stays platform
    assert sla["company_id"] == A
    assert home_rows == 2 and b_rows == 0  # pre-cutover company-less audit rows read as the home company's


def test_stamping_run_idempotent_and_failed_collection_stays_open(scratch, monkeypatch):
    from services import company_home, company_stamp

    monkeypatch.setattr(company_stamp, "SETTLE_S", 0)

    async def ok_backup():
        return {"verified": True, "kind": "test"}

    async def go():
        raw, db = handles()
        for m in (company_home, company_stamp):
            monkeypatch.setattr(m, "db", db)
        monkeypatch.setattr(company_stamp, "_db_raw", raw)
        await raw.companies.insert_one({"id": A, "created_at": "2020"})
        await raw.ledger_entries.insert_many([{"id": f"e{i}", "amount_paise": 100 * i} for i in range(5)])
        await raw.letter_queue.insert_many([{"id": "q1"}, {"id": "q2", "company_id": A}])
        cs.HOME["id"] = None
        first = await company_stamp.run(backup=ok_backup, fail={"letter_queue"})
        lock = {**await company_stamp.status(), "modes": dict(cs.MODES)}
        await raw.platform_settings.delete_one({"key": "mc1_stamp"})
        again = await company_stamp.run(backup=ok_backup)
        skipped = await company_stamp.run(backup=ok_backup)
        left = await raw.ledger_entries.count_documents({"company_id": None})
        return first, lock, again, skipped, left

    first, lock, again, skipped, left = run(go())
    by = {r["collection"]: r for r in first["results"]}
    assert (
        by["ledger_entries"]["stamped"] == 5
        and by["ledger_entries"]["verified"]
        and by["ledger_entries"]["money_identical"]
    )
    assert first["state"] == "partial" and first["failed"] == ["letter_queue"]
    assert (
        lock["red"]
        and [f["collection"] for f in lock["failed"]] == ["letter_queue"]
        and "letter_queue" not in lock["modes"]
    )
    assert lock["modes"].get("ledger_entries") == "enforce"  # MC1d: a verified collection locks on its own
    assert again["state"] == "done" and again["stamped"] == 0  # second pass over the data changes nothing
    assert cs.MODES.get("letter_queue") == "enforce"  # verified on the re-run → locks too
    assert skipped.get("skipped") == "watermark"
    assert left == 0


def test_backup_not_verified_stamps_nothing(scratch, monkeypatch):
    from services import company_home, company_stamp

    async def bad_backup():
        return {"verified": False}

    async def go():
        raw, db = handles()
        for m in (company_home, company_stamp):
            monkeypatch.setattr(m, "db", db)
        monkeypatch.setattr(company_stamp, "_db_raw", raw)
        await raw.companies.insert_one({"id": A, "created_at": "2020"})
        await raw.ledger_entries.insert_one({"id": "e1"})
        cs.HOME["id"] = None
        return await company_stamp.run(backup=bad_backup), await raw.ledger_entries.find_one({"id": "e1"})

    res, row = run(go())
    assert res["state"] == "backup failed"
    assert row.get("company_id") is None


def test_mc1d_auto_enforce_rollback_and_pinned_observe(scratch, monkeypatch):
    """REQ-1013/1017: only a verified collection with 0 rows it would hide locks; a hand switch back to observe is
    instant, changes no data and is never overridden by the automatic lock."""
    from services import company_home

    async def go():
        raw, db = handles()
        monkeypatch.setattr(company_home, "db", db)
        await raw.bookings.insert_many([{"id": "1", "company_id": A}, {"id": "2", "company_id": B}])
        await raw.leads.insert_many([{"id": "l1", "company_id": A}, {"id": "l2"}])  # one row has no company yet
        await raw.scope_modes.insert_many([{"collection": c, "verified": True} for c in ("bookings", "leads")])
        on = await company_home.auto_enforce()
        with cs.use_company(A):
            locked = await db.bookings.count_documents({})
        before = await raw.bookings.find({}, {"_id": 0}).sort("id").to_list(None)
        await company_home.set_mode("bookings", "observe", "owner")
        with cs.use_company(A):
            rolled = await db.bookings.count_documents({})
        again = await company_home.auto_enforce()
        after = await raw.bookings.find({}, {"_id": 0}).sort("id").to_list(None)
        return on, locked, rolled, again, before, after, dict(cs.MODES)

    on, locked, rolled, again, before, after, modes = run(go())
    assert on == ["bookings"] and locked == 1  # leads still has a company-less row: it stays in observe
    assert rolled == 2 and again == [] and modes.get("bookings") is None  # pinned observe holds
    assert before == after  # the switch changes no data


def test_rows_an_older_build_wrote_after_the_run_are_caught(scratch, monkeypatch):
    """MC1d: an older build (e.g. Release 4 republished before MC1 shipped) served the database after the run and wrote
    company-less rows: on the next run those collections go back to observe at once, the step stamps them (backup
    first), audit rows since the cutover too — pre-cutover audit rows stay as they are — and the lock comes back."""
    from services import company_home, company_stamp

    monkeypatch.setattr(company_stamp, "SETTLE_S", 0)
    backups = []

    async def ok_backup():
        backups.append(1)
        return {"verified": True, "kind": "test"}

    async def go():
        raw, db = handles()
        for m in (company_home, company_stamp):
            monkeypatch.setattr(m, "db", db)
        monkeypatch.setattr(company_stamp, "_db_raw", raw)
        await raw.companies.insert_one({"id": A, "created_at": "2020"})
        await raw.ledger_entries.insert_many([{"id": f"e{i}", "amount_paise": 100} for i in range(3)])
        await raw.audit_logs.insert_one({"id": "old", "created_at": "2000-01-01"})
        cs.HOME["id"] = None
        await company_stamp.run(backup=ok_backup)
        locked = cs.MODES.get("ledger_entries")
        cut = (await raw.platform_settings.find_one({"key": "mc1_stamping"}))["cutover"]
        await raw.ledger_entries.insert_many([{"id": f"r4-{i}", "amount_paise": 50} for i in range(4)])  # old build
        await raw.audit_logs.insert_one({"id": "r4", "created_at": "2999-01-01"})
        found = await company_stamp.gaps()
        again = await company_stamp.run(backup=ok_backup)
        rows = {d["id"]: d.get("company_id") async for d in raw.audit_logs.find({})}
        left = await raw.ledger_entries.count_documents({"company_id": None})
        return locked, cut, found, again, rows, left, dict(cs.MODES)

    locked, cut, found, again, rows, left, modes = run(go())
    assert locked == "enforce" and found == {"ledger_entries": 4, "audit_logs": 1}
    assert again["state"] == "done" and again["gaps_found"] == found and len(backups) == 2
    assert left == 0 and rows == {"old": None, "r4": A}  # the pre-cutover row is not rewritten
    assert modes.get("ledger_entries") == "enforce" and modes.get("audit_logs") == "enforce"


def test_runtime_sweep_unlocks_restamps_and_relocks(scratch, monkeypatch):
    """MC1d: a company-less row written behind the guard's back while its collection is locked → the sweep flips the
    collection to observe (visible again), records a history row, re-stamps (backup first) and locks again at 0."""
    import utils
    from services import company_home, company_stamp

    monkeypatch.setattr(company_stamp, "SETTLE_S", 0)
    calls, audits = [], []

    async def fake_audit(actor, action, *a, **kw):
        audits.append((action, kw.get("company_id"), kw.get("after")))

    monkeypatch.setattr(utils, "write_audit", fake_audit)

    async def ok_backup():
        calls.append(1)
        return {"verified": True, "kind": "test"}

    async def go():
        raw, db = handles()
        for m in (company_home, company_stamp):
            monkeypatch.setattr(m, "db", db)
        monkeypatch.setattr(company_stamp, "_db_raw", raw)
        real_run = company_stamp.run
        monkeypatch.setattr(company_stamp, "run", lambda **kw: real_run(backup=ok_backup, **kw))
        await raw.companies.insert_one({"id": A, "created_at": "2020"})
        await raw.ledger_entries.insert_many([{"id": "e1", "amount_paise": 100}])
        await company_stamp.run()
        quiet = await company_stamp.sweep_once()
        await raw.ledger_entries.insert_one({"id": "behind", "amount_paise": 7})
        with cs.use_company(A):
            hidden = await db.ledger_entries.count_documents({})
        hit = await company_stamp.sweep_once()
        hist = (await raw.platform_settings.find_one({"key": "mc1_sweep_history"}))["value"]
        audit = audits == [("mc1.lock.reopened", A, {"ledger_entries": 1})]
        with cs.use_company(A):
            seen = await db.ledger_entries.count_documents({})
        return quiet, hidden, hit, hist, audit, seen, dict(cs.MODES), await company_stamp.status()

    quiet, hidden, hit, hist, audit, seen, modes, st = run(go())
    assert quiet["found"] == {} and quiet["queries"] == quiet["checked"] + 2
    assert hidden == 1 and hit["found"] == {"ledger_entries": 1} and hit["restamp"]["state"] == "done"
    assert hist[-1]["found"] == {"ledger_entries": 1} and audit and len(calls) == 2
    assert seen == 2 and modes.get("ledger_entries") == "enforce" and not st["red"] and st["sweep"]["state"] == "ok"
