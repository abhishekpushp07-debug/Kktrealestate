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
        await hold_open(pg)
        await pg.keyboard.type(kit._who(who)["pin"], delay=60)
        await pg.wait_for_timeout(2500)
        try:
            yield pg
        finally:
            await b.close()


async def hold_open(pg):
    """AP-UL: hold the cover until the water box is full (3 s + 1.5 s) and the hidden PIN opens, then lift."""
    await pg.mouse.move(195, 420)
    await pg.mouse.down()
    await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=15000)
    await pg.mouse.up()
    await pg.wait_for_timeout(300)


async def go(pg, path, testid, timeout=40000):
    # in-app: a reload would bring the cover back, so move the router through the history API
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{testid}"]', timeout=timeout)


async def shot(pg, name):
    await pg.screenshot(path=os.path.join(OUT, f"{name}.jpeg"), quality=60, type="jpeg")


def run(coro):
    return asyncio.run(coro)


async def pin(pg, who="owner"):
    await pg.wait_for_selector('[data-testid="pin-sheet-input"]', timeout=20000)
    await pg.wait_for_timeout(500)
    await pg.click('[data-testid="pin-sheet-input"]', force=True)
    await pg.keyboard.type(kit._who(who)["pin"], delay=50)


async def text(pg, tid):
    el = await pg.query_selector(f'[data-testid="{tid}"]')
    return (await el.inner_text()).strip() if el else None


async def booking(pg, bid):
    await go(pg, f"/bookings/{bid}", "booking-actions-button")
    await pg.wait_for_timeout(1200)


async def action(pg, bid, k, name):
    """Booking → Actions sheet → the action's row → its form."""
    await booking(pg, bid)
    await pg.click('[data-testid="booking-actions-button"]')
    await pg.wait_for_selector(f'[data-testid="booking-action-{k}"]')
    await pg.wait_for_timeout(700)
    await shot(pg, f"{name}_actions")
    await pg.click(f'[data-testid="booking-action-{k}"]')
    await pg.wait_for_selector('[data-testid="life-review"]', timeout=40000)
    await pg.wait_for_timeout(800)


async def review_confirm(pg, name, who="owner", with_pin=True):
    await shot(pg, f"{name}_form")
    await pg.click('[data-testid="life-review"]')
    await pg.wait_for_selector('[data-testid="life-confirm"]')
    await pg.wait_for_timeout(500)
    await shot(pg, f"{name}_summary")
    await pg.click('[data-testid="life-confirm"]')
    if with_pin:
        await pg.wait_for_selector('[data-testid="pin-sheet-input"]', timeout=20000)
        await pg.wait_for_timeout(600)
        await shot(pg, f"{name}_pin")
        await pin(pg, who)
    await pg.wait_for_selector('[data-testid="life-done"], [data-testid="life-error"]', timeout=60000)
    await pg.wait_for_timeout(1200)
    await shot(pg, f"{name}_done")
    return {"done": await text(pg, "life-done"), "error": await text(pg, "life-error")}
