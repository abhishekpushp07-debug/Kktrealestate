"""A6 screenshot proof: Sales & Bookings hub + SAL-1…5 (every tab), day + night, 1440 and 390 px. Usage: a5_shots.py BASE OUTDIR"""

import asyncio
import os
import sys

from playwright.async_api import async_playwright

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
TABS = {"SAL-1": ["overview", "monthly", "register", "agreements", "insights"],
        "SAL-2": ["overview", "monthly", "by_project_type", "velocity", "table"],
        "SAL-3": ["overview", "discounts", "by_reason_person", "price_changes", "table"],
        "SAL-4": ["overview", "people", "conversion", "collections", "table"],
        "SAL-5": ["overview", "at_risk", "watch", "healthy", "table"]}  # fmt: skip
N = [0]


async def run(br, user, w, h):
    ctx = await br.new_context(viewport={"width": w, "height": h})
    pg = await ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(BASE + "/login")
    await pg.fill("input[type=email]", user)
    await pg.fill("input[type=password]", os.environ["DEMO_PASSWORD"])
    await pg.keyboard.press("Enter")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    who = user.split("@")[0]
    for theme in ("day", "night"):
        await pg.goto(f"{BASE}/reports/powerful?s=sal")
        await pg.evaluate(f"() => document.documentElement.setAttribute('data-theme', '{theme}')")
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=os.path.join(OUT, f"{who}-{theme}-{w}-hub.png"))
        N[0] += 1
        for code, tabs in TABS.items():
            await pg.goto(f"{BASE}/reports/powerful/{code}")
            await pg.evaluate(f"() => document.documentElement.setAttribute('data-theme', '{theme}')")
            try:
                await pg.wait_for_selector("[data-testid=pw-tabs]", timeout=30000)
            except Exception:  # noqa: BLE001  (not this viewer's report)
                await pg.screenshot(path=os.path.join(OUT, f"{who}-{theme}-{w}-{code}-denied.png"))
                N[0] += 1
                continue
            for t in tabs if w == 1440 or theme == "day" else tabs[:1]:
                if not await pg.locator(f"[data-testid=pw-tab-{t}]").count():  # e.g. SAL-3 for a no-P5 viewer
                    continue
                await pg.click(f"[data-testid=pw-tab-{t}]")
                await pg.wait_for_timeout(900)
                await pg.screenshot(path=os.path.join(OUT, f"{who}-{theme}-{w}-{code}-{t}.png"))
                N[0] += 1
    sw = await pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    print(user, w, "page errors:", errs[:3] or 0, "sideways px:", sw)
    await ctx.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for user in os.environ.get("SHOT_USERS", "admin@kkt.in,accounts.ao@kkt.in").split(","):
            for w, h in ((1440, 900), (390, 844)):
                if str(w) in os.environ.get("SHOT_W", "1440,390"):
                    await run(br, user, w, h)
        await br.close()
    print(N[0], "screenshots")


asyncio.run(main())
