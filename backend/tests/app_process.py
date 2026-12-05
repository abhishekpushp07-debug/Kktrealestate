"""MC1d: a test's "second process" runs app code the way a server worker does — the company lock's switches loaded and
the home company as its context (server start-up sets the same) — so its rows carry the company like the server's."""

PRELUDE = """
import asyncio as _aio
_aio_run = _aio.run
def _app_run(coro, **kw):
    async def _w():
        from core import company_scope as _cs
        from services import company_home as _ch
        await _ch.refresh_modes()
        _cs.COMPANY.set(await _ch.load_home(persist=False))
        return await coro
    return _aio_run(_w(), **kw)
_aio.run = _app_run
"""
