"""SPD1 speed fix (BCR1): bcrypt never runs on the event loop. A sign-in, PIN check or password change hashes in a worker thread,
so every other request in flight keeps being served (the 10-user tail of booking detail / inventory grid)."""

import ast
import asyncio
import time
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
SLOW = {"verify_password", "hash_password", "verify_pin", "hash_pin", "verify", "hash"}  # verify/hash: pwd_ctx.<name>


def _blocking_calls(tree):
    out = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.AsyncFunctionDef):
            continue
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ""
            if name in {"verify_password", "hash_password", "verify_pin", "hash_pin"} or (
                owner == "pwd_ctx" and name in SLOW
            ):
                out.append((fn.name, node.lineno, name))
    return out


def test_no_bcrypt_call_inside_an_async_function():
    bad = []
    for sub in ("routers", "services", "core"):
        for p in sorted((BACKEND / sub).rglob("*.py")):
            for fn, line, name in _blocking_calls(ast.parse(p.read_text())):
                bad.append(f"{p.relative_to(BACKEND)}:{line} {fn}() calls {name}() on the event loop")
    for p in ("deps.py", "server.py", "utils.py"):
        for fn, line, name in _blocking_calls(ast.parse((BACKEND / p).read_text())):
            bad.append(f"{p}:{line} {fn}() calls {name}() on the event loop")
    assert not bad, "\n".join(bad)


def test_async_helpers_keep_the_loop_free_and_the_answer_the_same(monkeypatch):
    from core import passwords as P

    h = P.hash_password("Spd1-check-9")
    assert asyncio.run(P.averify_password("Spd1-check-9", h)) is True
    assert asyncio.run(P.averify_password("wrong-9", h)) is False
    assert P.verify_password("Spd1-check-9", asyncio.run(P.ahash_password("Spd1-check-9")))

    def slow_verify(*a, **k):
        time.sleep(0.4)  # a blocking call, like bcrypt
        return True

    monkeypatch.setattr(P.pwd_ctx, "verify", slow_verify)

    async def run():
        ticks = 0

        async def ticker():
            nonlocal ticks
            for _ in range(30):
                await asyncio.sleep(0.01)
                ticks += 1

        await asyncio.gather(P.averify_password("x", h), ticker())
        return ticks

    assert asyncio.run(run()) >= 25  # the loop ticked all the while the 0.4 s "bcrypt" ran


def test_a_burst_of_sign_ins_uses_at_most_the_bcrypt_pool(monkeypatch):
    from core import passwords as P

    live, peak = 0, 0

    def slow_verify(*a, **k):
        nonlocal live, peak
        live += 1
        peak = max(peak, live)
        time.sleep(0.2)
        live -= 1
        return True

    monkeypatch.setattr(P.pwd_ctx, "verify", slow_verify)

    async def burst():
        await asyncio.gather(*(P.averify_password("x", "h") for _ in range(8)))

    asyncio.run(burst())
    assert peak == P.BCRYPT_POOL._max_workers == 2  # 10 staff signing in at once leave the other cores to the pages
