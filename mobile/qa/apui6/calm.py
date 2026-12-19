"""AP-UI6 REQ-1828: with reduce motion, the orbs, aurora and drops hold still (transforms identical 1.5 s apart);
without it they move. Read-only, Owner on the Expo web build, Night, 390 px."""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

SNAP = """() => [...document.querySelectorAll('[data-testid="home-folder-money-orb"] *, [data-testid="home-folder-sales-orb"] *')]
  .map(e => getComputedStyle(e).transform).filter(t => t && t !== 'none').join('|')"""


async def one(p, motion):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark", reduced_motion=motion)
    await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', '\"dark\"');")
    pg = await ctx.new_page()
    await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
    await pg.wait_for_timeout(800)
    await hold_open(pg)
    await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
    await pg.wait_for_selector('[data-testid="home-folder-money-orb"]', timeout=60000)
    await pg.wait_for_timeout(2500)
    a = await pg.evaluate(SNAP)
    await pg.wait_for_timeout(1500)
    c = await pg.evaluate(SNAP)
    if motion == "reduce":
        await pg.screenshot(path="/app/mobile/qa/apui6/calm_home_night.jpg", type="jpeg", quality=60)
    await b.close()
    return {"moving": a != c, "transforms": len(a.split("|"))}


async def main():
    async with async_playwright() as p:
        r = {"normal": await one(p, "no-preference"), "reduce": await one(p, "reduce")}
    json.dump(r, open("/app/mobile/qa/apui6/calm.json", "w"), indent=1)
    print(r)


asyncio.run(main())
