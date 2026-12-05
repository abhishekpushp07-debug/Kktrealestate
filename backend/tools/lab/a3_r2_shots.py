"""A3-r2 proof (lab; no writes): the desktop flat card stays inside the viewport for edge tiles at 1280 and 1440, its
Close and action buttons are reachable, Escape closes it, and browser Back from the booking never reopens it.
Usage: a3_r2_shots.py BASE OUTDIR PROJECT BLOCK"""

import asyncio
import os
import sys

from playwright.async_api import async_playwright

BASE, OUT, PID, BID = sys.argv[1].rstrip("/"), *sys.argv[2:5]
EDGES = ("B-801", "B-804", "B-101", "B-104", "B-202")
OK = []


def check(name, cond, extra=""):
    OK.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name, extra)


async def inside(pg, sel, vw, vh):
    b = await pg.locator(sel).bounding_box()
    return b is not None and b["x"] >= 0 and b["y"] >= 0 and b["x"] + b["width"] <= vw and b["y"] + b["height"] <= vh, b


async def run(br, vw, vh):
    ctx = await br.new_context(viewport={"width": vw, "height": vh})
    pg = await ctx.new_page()
    await pg.goto(BASE + "/login")
    await pg.fill("input[type=email]", "admin@kkt.in")
    await pg.fill("input[type=password]", os.environ["DEMO_PASSWORD"])
    await pg.keyboard.press("Enter")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    await pg.goto(f"{BASE}/inventory/building?project={PID}")
    await pg.wait_for_selector(f"[data-testid=bv-skyline-{BID}]", timeout=30000)
    await pg.click(f"[data-testid=bv-skyline-{BID}]")
    for num in EDGES:
        tile = pg.locator(f"[data-testid=bv-tile-{num}]")
        await tile.scroll_into_view_if_needed()
        b = await tile.bounding_box()
        # click the tile's far edge, the worst case for a popover to the right
        await pg.mouse.click(b["x"] + b["width"] - 2, b["y"] + b["height"] - 2)
        await pg.wait_for_selector("[data-testid=flat-card-number]", timeout=15000)
        await pg.wait_for_timeout(300)
        ok, box = await inside(pg, "[data-testid=flat-card]", vw, vh)
        btn = "[data-testid=flat-card-change-status]"
        if not await pg.locator(btn).count():
            btn = "[data-testid=flat-card-booking-link]"
        ok_c, _ = await inside(pg, "[data-testid=flat-card-close]", vw, vh)
        ok_b, _ = await inside(pg, btn, vw, vh)
        check(f"{vw} {num} card inside viewport, Close + action reachable", ok and ok_c and ok_b, str(box))
        await pg.screenshot(path=os.path.join(OUT, f"edge-{num}-{vw}.png"))
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(300)
        check(f"{vw} {num} Escape closes", await pg.locator("[data-testid=flat-card]").count() == 0)
    await pg.click("[data-testid=bv-tile-B-801]")
    await pg.click("[data-testid=flat-card-booking-link]")
    await pg.wait_for_url(lambda u: "/bookings/" in u, timeout=30000)
    await pg.wait_for_timeout(1500)
    await pg.go_back()
    await pg.wait_for_selector("[data-testid=bv-elevation]", timeout=30000)
    await pg.wait_for_timeout(1500)
    check(
        f"{vw} Back from the booking does not reopen the card", await pg.locator("[data-testid=flat-card]").count() == 0
    )
    await pg.screenshot(path=os.path.join(OUT, f"back-{vw}.png"))
    await ctx.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for vw, vh in ((1280, 800), (1440, 900)):
            await run(br, vw, vh)
        await br.close()
    print(f"{sum(OK)}/{len(OK)} checks passed")
    sys.exit(0 if all(OK) else 1)


asyncio.run(main())
