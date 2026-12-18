"""oa2r1f: can the owner-app gate leak when a waiting client goes away? In-process, routers/owner_app.py::_gate as is.
Kills waiting (and running) callers mid-wait at random moments, incl. the exact wake-up moment and the timeout edge, then checks:
semaphore value back to max, running = waiting = 0, and a normal call gets in at once."""

import asyncio
import collections
import os
import random
import sys
import time

sys.path.insert(0, "/root/oa2wt/backend")
os.environ["DB_NAME"] = "kkt_r1f_gate"  # never connects; the module only needs a name
from core.errors import ApiError  # noqa: E402
from routers import owner_app as OA  # noqa: E402

random.seed(20261206)
res = []


def state(cfg, st):
    sem = OA._SEM[(id(cfg), asyncio.get_running_loop())]
    return sem._value, st["running"], st["waiting"], len(sem._waiters or ())


async def caller(cfg, st, out, hold):
    try:
        async with OA._gate(cfg, st):
            await asyncio.sleep(hold)
        out["ok"] += 1
    except ApiError:
        out["429"] += 1
    except asyncio.CancelledError:
        out["cancelled"] += 1
        raise


async def scenario(name, cfg, rounds, n, hold, cancel_after, cancel_share):
    st = {"slow_down": 0, "running": 0, "waiting": 0, "peak": 0}
    out = collections.Counter()
    for _ in range(rounds):
        ts = [asyncio.create_task(caller(cfg, st, out, hold())) for _ in range(n)]
        await asyncio.sleep(0)
        victims = random.sample(ts, int(n * cancel_share))
        d = cancel_after()
        if d:
            await asyncio.sleep(d)
        for t in victims:
            t.cancel()
        await asyncio.gather(*ts, return_exceptions=True)
    v, run, wait, waiters = state(cfg, st)
    t0 = time.perf_counter()
    async with OA._gate(cfg, st):  # a normal call afterwards
        got_in_ms = (time.perf_counter() - t0) * 1000
    ok = v == cfg["max"] and run == 0 and wait == 0 and waiters == 0 and got_in_ms < 5 and st["peak"] <= cfg["max"]
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + f"{name}: {dict(out)} → sem value {v}/{cfg['max']}, running {run}, waiting {wait}, "
          f"queued waiters {waiters}, peak {st['peak']}, next normal call got in after {got_in_ms:.2f} ms", flush=True)


async def wakeup_edge(cfg, reps=2000):
    """The holder leaves and, in the same loop step, the woken waiter is killed (the classic lost-permit race)."""
    st = {"slow_down": 0, "running": 0, "waiting": 0, "peak": 0}
    out = collections.Counter()
    for i in range(reps):
        go = asyncio.Event()

        async def holder():
            async with OA._gate(cfg, st):
                await go.wait()

        hs = [asyncio.create_task(holder()) for _ in range(cfg["max"])]
        await asyncio.sleep(0)
        ws = [asyncio.create_task(caller(cfg, st, out, 0)) for _ in range(3)]
        await asyncio.sleep(0)
        go.set()
        for _ in range(i % 4):  # kill at 0…3 loop steps after the release
            await asyncio.sleep(0)
        for w in ws[: 1 + i % 3]:
            w.cancel()
        await asyncio.gather(*hs, *ws, return_exceptions=True)
    v, run, wait, waiters = state(cfg, st)
    ok = v == cfg["max"] and run == wait == waiters == 0
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + f"wake-up edge max={cfg['max']} × {reps}: {dict(out)} → sem value {v}/{cfg['max']}, "
          f"running {run}, waiting {wait}, queued waiters {waiters}", flush=True)


async def main():
    for label, mx in (("TURN-like", 1), ("COLD-like", 2)):
        base = {"max": mx, "line": 200, "wait_s": 0.05, "retry_s": 5}
        await scenario(f"{label} random kills while waiting", base, 300, 30, lambda: random.uniform(0, 0.004),
                       lambda: random.uniform(0, 0.01), 0.5)  # fmt: skip
        await scenario(f"{label} kills at the timeout edge", base, 200, 30, lambda: 0.01,
                       lambda: random.uniform(0.045, 0.055), 0.6)  # fmt: skip
        await scenario(f"{label} kills with no delay", base, 300, 30, lambda: 0.001, lambda: 0, 0.7)
        await scenario(f"{label} full line + kills", {**base, "line": 5}, 200, 40, lambda: 0.003,
                       lambda: random.uniform(0, 0.02), 0.5)  # fmt: skip
        await wakeup_edge(base)
    print("GATE_RACE", "PASS" if all(res) else "FAIL", f"{sum(res)}/{len(res)}")


asyncio.run(main())
