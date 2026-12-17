"""AP-LC browser driver (local Playwright on the Expo web build, :3001). The device key comes from kit.py's /tmp cache
(never in git). Use:  from drive import inside;  async with inside("owner") as pg: ...
"""
import asyncio
import contextlib
import json
import os
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, os.path.dirname(__file__))
import kit  # noqa: E402

APP = "http://localhost:3001"
OUT = os.path.dirname(__file__)


@contextlib.asynccontextmanager
async def inside(who="owner", width=390, height=844, reduce=False, scheme="light"):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce" if reduce else "no-preference",
                                  color_scheme=scheme)
        key = kit.key(who)
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(key))});")
        pg = await ctx.new_page()
        pg.logs = []
        pg.on("console", lambda m: pg.logs.append(f"{m.type}: {m.text}"))
        await pg.goto(APP + "/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await pg.click('[data-testid="cover-surface"]', force=True)
        await pg.keyboard.type(kit._who(who)["pin"], delay=60)
        await pg.wait_for_timeout(2500)
        try:
            yield pg
        finally:
            await b.close()


async def go(pg, path, testid, timeout=40000):
    # in-app: a reload would bring the cover back, so move the router through the history API
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{testid}"]', timeout=timeout)


async def shot(pg, name):
    await pg.screenshot(path=os.path.join(OUT, f"{name}.jpeg"), quality=60, type="jpeg")


def run(coro):
    return asyncio.run(coro)
