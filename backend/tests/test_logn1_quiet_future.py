"""LOGN1 (REQ-1862): a refused cached build leaves no "Future exception was never retrieved" behind."""

import asyncio
import gc

import pytest

from services import ttlcache


def test_refused_cached_build_logs_no_unretrieved_future():
    seen = []

    async def main():
        asyncio.get_running_loop().set_exception_handler(lambda _l, ctx: seen.append(ctx.get("message")))

        async def boom():
            raise ValueError("refused")

        with pytest.raises(ValueError):
            await ttlcache.cached("logn1:test", 5, boom, stamped=True, stamp="s", local=True)
        gc.collect()
        await asyncio.sleep(0)

    asyncio.run(main())
    gc.collect()
    assert not [m for m in seen if m and "never retrieved" in m]
