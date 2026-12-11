"""EL1-r2: a LOCKED-set read that began before a lock/unlock never writes the old state back."""

import asyncio

import pytest

from core import company_scope as cs
from services import company_home as ch

CID = "el1r2-race-company"


class _Slow:
    """companies.distinct / find that answer the state as it was when the read BEGAN, after `go` is set."""

    def __init__(self, state: list):
        self.state, self.started, self.go = state, asyncio.Event(), asyncio.Event()

    async def _snap(self):
        snap = list(self.state)
        self.started.set()
        await self.go.wait()
        return snap

    async def distinct(self, field, q):
        return await self._snap()

    def find(self, q, proj=None):
        outer = self

        class _C:
            async def to_list(self, n):
                if q.get("status") == "Locked":
                    return [{"id": i} for i in await outer._snap()]
                return []

        return _C()


class _Db:
    def __init__(self, companies):
        self.companies = companies

        class _Empty:
            def find(self, *a, **k):
                class _C:
                    async def to_list(self, n):
                        return []

                return _C()

            async def find_one(self, *a, **k):
                return None

        self.scope_modes = _Empty()
        self.platform_settings = _Empty()


@pytest.fixture
def fake_db(monkeypatch):
    saved = set(cs.LOCKED)
    db_state: list = []
    slow = _Slow(db_state)
    monkeypatch.setattr(ch, "db", _Db(slow))
    cs.LOCKED.discard(CID)
    yield slow, db_state
    cs.LOCKED.clear()
    cs.LOCKED.update(saved)


async def _interleave(slow, db_state, reader, change_to_locked: bool):
    task = asyncio.create_task(reader())
    await slow.started.wait()  # the read has begun and holds the OLD state
    (db_state.append(CID) if change_to_locked else db_state.remove(CID))  # the DB write of lock/unlock
    cs.set_locked(CID, change_to_locked)  # what EL.lock / EL.unlock do in this worker
    assert (CID in cs.LOCKED) is change_to_locked  # at once
    slow.go.set()
    await task
    return CID in cs.LOCKED


@pytest.mark.parametrize("reader", ["refresh_locked", "refresh_modes"])
def test_stale_read_cannot_undo_a_lock(fake_db, reader):
    slow, db_state = fake_db
    assert asyncio.run(_interleave(slow, db_state, getattr(ch, reader), True)) is True


@pytest.mark.parametrize("reader", ["refresh_locked", "refresh_modes"])
def test_stale_read_cannot_undo_an_unlock(fake_db, reader):
    slow, db_state = fake_db
    db_state.append(CID)
    cs.LOCKED.add(CID)
    assert asyncio.run(_interleave(slow, db_state, getattr(ch, reader), False)) is False


def test_other_process_takes_the_new_state_on_its_next_read(fake_db):
    """Another worker made no change itself: its next read (started after the DB write) is applied as-is."""
    slow, db_state = fake_db
    db_state.append(CID)
    slow.go.set()
    asyncio.run(ch.refresh_locked())
    assert CID in cs.LOCKED
    db_state.remove(CID)
    asyncio.run(ch.refresh_locked())
    assert CID not in cs.LOCKED


def test_el_lock_and_unlock_use_the_counter():
    src = open(__import__("services.emergency_lock", fromlist=["x"]).__file__).read()
    assert "cs.set_locked(cid, True)" in src and "cs.set_locked(cid, False)" in src
    assert "cs.LOCKED.add" not in src and "cs.LOCKED.discard" not in src
