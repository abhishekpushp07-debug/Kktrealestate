"""3J (root): REQ-111 snapshots — the after-commit lane coalesces queued snapshots of one context, runs a few at a time,
and the booking's money rows come from the commit (so a late aggregate read can never change them)."""

import asyncio

from services import after_commit as AC


def test_queued_snapshots_of_one_context_share_one_read():
    calls = []

    async def write(ids):
        calls.append(list(ids))
        await asyncio.sleep(0)

    async def go():
        AC._WAITING.clear()
        k = ("snapshot", "booking-1")
        AC.flush({k: (write, ["a1"])})
        AC.flush({k: (write, ["a2", "a3"])})  # arrives while the first is still queued
        AC.flush({("snapshot", "booking-2"): (write, ["b1"])})
        await AC.drain(5)

    asyncio.run(go())
    assert sorted(map(sorted, calls)) == [["a1", "a2", "a3"], ["b1"]]
    assert not AC._WAITING


def test_snapshot_lane_runs_several_batches_at_once():
    peak, live = [0], [0]

    async def write(ids):
        live[0] += 1
        peak[0] = max(peak[0], live[0])
        await asyncio.sleep(0.05)
        live[0] -= 1

    async def go():
        AC._LOCK.clear()
        for i in range(8):
            AC.flush({("snapshot", f"bk-{i}"): (write, [str(i)])})
        await AC.drain(5)

    asyncio.run(go())
    assert peak[0] == AC._WIDTH["snapshot"]
