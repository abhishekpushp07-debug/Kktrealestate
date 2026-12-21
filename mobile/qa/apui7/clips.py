"""AP-UI7 clips (read-only, Owner, 390×844): headline silk sweep, skeleton → figures, toast stack (the browser goes
offline for a moment; the app's own offline toasts), the Day primary pill press (pressed, then released OFF the
button so nothing runs). → /tmp/ui7/raw_<scheme>.webm + qa/apui7/clips_<scheme>.json (marks)."""
import asyncio
import json
import os
import shutil
import sys
import time

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

S = sys.argv[1]
BID = "21dca443-0913-4d8f-923f-c23959081b49"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"


async def main():
    marks = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme=S, record_video_dir="/tmp/ui7/v", record_video_size={"width": 390, "height": 844})
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', {json.dumps(json.dumps(S))});")
        pg = await ctx.new_page()
        t0 = time.monotonic()
        mark = lambda k: marks.__setitem__(k, round(time.monotonic() - t0, 2))  # noqa: E731
        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        await pg.wait_for_timeout(2000)
        mark("headline_start")
        await pg.evaluate(GO, "/report/fin-2")
        await pg.wait_for_timeout(4500)
        mark("headline_end")
        mark("skeleton_start")
        await pg.click('[data-testid="report-level-customer"]')
        await pg.wait_for_timeout(3500)
        mark("skeleton_end")
        mark("toast_start")
        await ctx.set_offline(True)
        for lv in ("project", "tower", "flat"):
            await pg.click(f'[data-testid="report-level-{lv}"]')
            await pg.wait_for_timeout(900)
        await pg.wait_for_timeout(2500)
        await ctx.set_offline(False)
        mark("toast_end")
        await pg.evaluate(GO, f"/sales/tower/{BID}")
        await pg.wait_for_selector('[data-testid="sales-grid-flat-C-1102"]', timeout=40000)
        await pg.wait_for_timeout(1500)
        await pg.click('[data-testid="sales-grid-flat-C-1102"]')
        await pg.wait_for_selector('[data-testid="sales-present-button"]', timeout=30000)
        await pg.wait_for_timeout(1200)
        mark("pill_start")
        btn = await pg.query_selector('[data-testid^="sales-book"], [data-testid*="book-this"]')
        bb = await (btn or await pg.query_selector('[data-testid="sales-present-button"]')).bounding_box()
        for _ in range(2):
            await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
            await pg.mouse.down()
            await pg.wait_for_timeout(900)
            await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] - 160, steps=4)  # leave the button: the press is cancelled
            await pg.mouse.up()
            await pg.wait_for_timeout(900)
        mark("pill_end")
        await ctx.close()
        await b.close()
    v = os.listdir("/tmp/ui7/v")
    shutil.move(f"/tmp/ui7/v/{v[0]}", f"/tmp/ui7/raw_{S}.webm")
    os.rmdir("/tmp/ui7/v")
    json.dump(marks, open(f"/app/mobile/qa/apui7/clips_{S}.json", "w"))
    print(marks)


asyncio.run(main())
