"""AP-UI7b Night clips (read-only, Owner, 390×844): two quick toasts stack (the app's own offline toasts), the dark
glass Actions sheet with the band under a pressed item (pressed, then released OFF the item, so nothing opens),
and Night glass checkboxes. → /tmp/ui7b/raw_night.webm + qa/apui7b/clips_night.json (marks)."""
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

T6 = "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"


async def main():
    marks = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark", record_video_dir="/tmp/ui7b/v", record_video_size={"width": 390, "height": 844})
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', '\"dark\"');")
        pg = await ctx.new_page()
        t0 = time.monotonic()
        mark = lambda k: marks.__setitem__(k, round(time.monotonic() - t0, 2))  # noqa: E731
        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        await pg.evaluate(GO, "/report/fin-2")
        await pg.wait_for_selector('[data-testid="report-header"]', timeout=40000)
        await pg.wait_for_timeout(2500)
        mark("toast_start")
        await ctx.set_offline(True)
        for lv in ("project", "tower"):
            await pg.click(f'[data-testid="report-level-{lv}"]')
            await pg.wait_for_timeout(700)
        await pg.wait_for_timeout(600)
        marks["toasts_seen"] = len(await pg.query_selector_all('[data-testid="toast"]'))
        await pg.wait_for_timeout(2800)
        await ctx.set_offline(False)
        mark("toast_end")
        await pg.click('[data-testid="report-level-customer"]')
        await pg.wait_for_timeout(2500)
        chips = await pg.query_selector_all('[data-testid^="report-filter-"]')
        chip = [c for c in chips if (await c.get_attribute("data-testid")) not in ("report-filter-bar", "report-filter-reset")][0]
        mark("check_start")
        await chip.click()
        await pg.wait_for_selector('[data-testid="filter-sheet"]', timeout=20000)
        await pg.wait_for_timeout(700)
        for i in (0, 2, 1, 2):
            await pg.click(f'[data-testid="filter-option-{i}"]')
            await pg.wait_for_timeout(450)
        await pg.wait_for_timeout(500)
        mark("check_end")
        await pg.click('[data-testid="filter-cancel-button"]')  # Cancel: nothing applied
        await pg.wait_for_timeout(800)
        await pg.evaluate(GO, f"/bookings/{T6}")
        await pg.wait_for_selector('[data-testid="booking-actions-button"]', timeout=40000)
        await pg.wait_for_timeout(2000)
        await pg.click('[data-testid="booking-actions-button"]')
        await pg.wait_for_selector('[data-testid="booking-actions-sheet"]', timeout=20000)
        await pg.wait_for_timeout(1200)
        mark("menu_start")
        rows = await pg.query_selector_all('[data-testid^="booking-action-"]:not([data-testid$="-state"])')
        for r in rows[:3]:
            bb = await r.bounding_box()
            await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
            await pg.mouse.down()
            await pg.wait_for_timeout(700)
            await pg.mouse.move(bb["x"] + bb["width"] / 2, 60, steps=3)  # leave the item: the press is cancelled
            await pg.mouse.up()
            await pg.wait_for_timeout(400)
        mark("menu_end")
        marks["sheet_still_open"] = await pg.query_selector('[data-testid="booking-actions-sheet"]') is not None
        await ctx.close()
        await b.close()
    v = os.listdir("/tmp/ui7b/v")
    shutil.move(f"/tmp/ui7b/v/{v[0]}", "/tmp/ui7b/raw_night.webm")
    os.rmdir("/tmp/ui7b/v")
    json.dump(marks, open("/app/mobile/qa/apui7b/clips_night.json", "w"))
    print(marks)


asyncio.run(main())
