"""Phase BKA3d: the owner app's answer cache (services/answer_cache). The write version moves on every write through
the database layer (scoped and unscoped collections, a transaction's at its commit), never on per-call noise; an
answer is served only while the version is unchanged; answers that read noise / TTL collections are never kept."""

import asyncio

import pytest

from services import answer_cache as AC


@pytest.fixture
def loop():
    import db as dbm

    dbm.client._io_loop = None  # 3S: the shared client may be bound to an earlier module's loop
    lp = asyncio.new_event_loop()
    yield lp
    lp.close()


def test_every_write_through_the_layer_moves_the_version_and_noise_does_not(loop):
    from db import db

    async def go():
        c, seen = db.bka3d_probe, []
        v = AC.STATS["bumps"]  # this process's bumps (other shards may write the shared version too)
        for f in (lambda: c.insert_one({"id": "p1", "n": 1}), lambda: c.update_one({"id": "p1"}, {"$set": {"n": 2}}),
                  lambda: c.find_one_and_update({"id": "p1"}, {"$set": {"n": 3}}),
                  lambda: c.replace_one({"id": "p1"}, {"id": "p1", "n": 4}), lambda: c.delete_many({"id": "p1"})):  # fmt: skip
            await f()
            seen.append(AC.STATS["bumps"] - v)
        await db.rate_limits.update_one({"_id": "bka3d-probe"}, {"$inc": {"n": 1}}, upsert=True)
        return seen, AC.STATS["bumps"] - v

    seen, after_noise = loop.run_until_complete(go())
    assert seen == [1, 2, 3, 4, 5] and after_noise == 5


def test_a_transactions_writes_move_the_version_at_commit_only(loop, monkeypatch):
    from services import txn_ctx

    class S:
        in_transaction = True

    s = S()
    monkeypatch.setattr(txn_ctx, "active", lambda: s if s.in_transaction else None)

    async def go():
        v = AC.STATS["bumps"]
        assert AC.wrote("bookings", "not awaited") == "not awaited"  # pending, no bump yet
        mid = AC.STATS["bumps"] - v
        s.in_transaction = False  # committed (uow: _commit, then answer_cache.committed)
        await AC.committed(s)
        return mid, AC.STATS["bumps"] - v

    assert loop.run_until_complete(go()) == (0, 1)


def test_an_answer_is_kept_until_any_write_and_never_when_it_read_noise(loop):
    from db import db

    calls = []

    async def compute():
        calls.append(1)
        await db.bka3d_probe.find_one({})
        return {"n": len(calls)}

    async def noisy():
        await db.rate_limits.find_one({})
        return {"noise": True}

    async def go():
        AC.clear()
        k = ("t", ("b1",), "link", (), "d")
        a = await AC.answer(k, "co", compute, len)
        b = await AC.answer(k, "co", compute, len)
        await db.bka3d_probe.insert_one({"id": "p2"})  # any write anywhere
        c = await AC.answer(k, "co", compute, len)
        await AC.answer(("noise",), "co", noisy, len)
        kept_noise = ("noise",) in AC._C
        AC.clear("co")
        return a, b, c, kept_noise, len(AC._C)

    a, b, c, kept_noise, left = loop.run_until_complete(go())
    assert a == b == {"n": 1} and c == {"n": 2} and len(calls) == 2
    assert not kept_noise and left == 0


def test_a_write_during_the_compute_is_served_not_kept(loop):
    from db import db

    async def compute():
        await db.bka3d_probe.insert_one({"id": "p3"})  # the version moves while the answer is made
        return {"x": 1}

    async def go():
        AC.clear()
        await AC.answer(("w",), "co", compute, len)
        return ("w",) in AC._C

    assert loop.run_until_complete(go()) is False


def test_entries_are_bounded_per_company(loop, monkeypatch):
    from db import db

    monkeypatch.setattr(AC, "MAX_ENTRIES_CO", 3)

    async def compute():
        await db.bka3d_probe.find_one({})
        return {"x": 1}

    async def go():
        AC.clear()
        for i in range(5):
            await AC.answer(("b", i), "co", compute, len)
        await AC.answer(("b", 0), "other", compute, len)
        return sorted(k for k, e in AC._C.items() if e[2] == "co"), len(AC._C)

    kept, n = loop.run_until_complete(go())
    assert kept == [("b", 2), ("b", 3), ("b", 4)] and n == 4
