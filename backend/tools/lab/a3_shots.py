"""A3-5 screenshot proof (lab only): owner + accounts.ao × day/night × 1440/390 — skyline, elevation, every lens,
Change-status panel, wizard picker, INV-1…5. Usage: python tools/lab/a3_shots.py BASE OUTDIR PROJECT BLOCK CUSTOMER"""

import asyncio
import os
import sys

from playwright.async_api import async_playwright

BASE, OUT, PID, BID, CID = sys.argv[1].rstrip("/"), *sys.argv[2:6]
LENSES = ["status", "type", "price", "days", "facing"]


THEME = {"t": "night"}


async def shoot(pg, name):
    await pg.wait_for_timeout(1200)
    await pg.evaluate(f"() => document.documentElement.setAttribute('data-theme', '{THEME['t']}')")
    await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT, f"{name}.png"), full_page=False)
    print(name)


async def run(br, user, w, h):
    ctx = await br.new_context(viewport={"width": w, "height": h})
    pg = await ctx.new_page()
    await pg.goto(BASE + "/login")
    await pg.fill("input[type=email]", user)
    await pg.fill("input[type=password]", os.environ["DEMO_PASSWORD"])
    await pg.keyboard.press("Enter")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    who = user.split("@")[0]
    for theme in ("day", "night"):
        THEME["t"] = theme
        tag = f"{who}-{theme}-{w}"
        await pg.goto(f"{BASE}/inventory/building?project={PID}")
        try:
            await pg.wait_for_selector("[data-testid=bv-elevation]", timeout=30000)
        except Exception as e:  # noqa: BLE001
            print("MISSING building", tag, str(e)[:80])
            await shoot(pg, f"building-missing-{tag}")
            continue
        await shoot(pg, f"skyline-{tag}")
        await pg.click(f"[data-testid=bv-skyline-{BID}]")
        await shoot(pg, f"elevation-{tag}")
        for lens in LENSES:
            if await pg.locator(f"[data-testid=bv-lens-{lens}]").count():
                await pg.click(f"[data-testid=bv-lens-{lens}]")
                await shoot(pg, f"lens-{lens}-{tag}")
            else:
                print("lens hidden", lens, tag)
        await pg.click("[data-testid=bv-lens-status]")
        tile = pg.locator(f"[data-testid=bv-tower-{BID}] [data-testid^=bv-tile-]").first
        await tile.click()
        await pg.click("[data-testid=flat-card-select]")  # A3-r1: a tap opens the card; Select adds it
        if await pg.locator("[data-testid=bv-change-status]").count():
            await pg.click("[data-testid=bv-change-status]")
            await pg.wait_for_selector("[data-testid=status-panel-apply]", timeout=10000)
            await shoot(pg, f"panel-{tag}")
            await pg.keyboard.press("Escape")
        else:
            print("no change-status for", tag)
        await pg.goto(f"{BASE}/bookings/new?project={PID}&block={BID}&customer_id={CID}")
        await pg.wait_for_timeout(3500)
        await shoot(pg, f"wizard-{tag}")
        for i in range(1, 6):
            await pg.goto(f"{BASE}/reports/powerful/INV-{i}")
            try:
                await pg.wait_for_selector("[data-testid=pw-report-title], [data-testid=pw-error]", timeout=30000)
            except Exception:  # noqa: BLE001
                pass
            await shoot(pg, f"inv{i}-{tag}")
    await ctx.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for user in ("admin@kkt.in", "accounts.ao@kkt.in"):
            for w, h in ((1440, 900), (390, 844)):
                await run(br, user, w, h)
        await br.close()


asyncio.run(main())
