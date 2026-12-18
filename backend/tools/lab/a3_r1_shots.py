"""A3-r1 proof (lab; no writes): flat card for Available / Held / Booked (desktop + 390 px, day + night), skyline counts,
touch swipe between towers (touch emulation), and the wizard's Hold-for-this-customer for a customer outside the first
page (the POST is intercepted and aborted; its body is checked). Usage: a3_r1_shots.py BASE OUTDIR PROJECT BLOCK CUSTOMER"""

import asyncio
import json
import os
import sys

from playwright.async_api import async_playwright

BASE, OUT, PID, BID, CID = sys.argv[1].rstrip("/"), *sys.argv[2:6]
CARDS = (("available", "B-802"), ("held", "B-101"), ("booked", "B-801"))
OK = []


def check(name, cond, extra=""):
    OK.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name, extra)


async def login(br, w, h, touch=False):
    ctx = await br.new_context(viewport={"width": w, "height": h}, has_touch=touch, is_mobile=touch)
    pg = await ctx.new_page()
    await pg.goto(BASE + "/login")
    await pg.fill("input[type=email]", "admin@kkt.in")
    await pg.fill("input[type=password]", os.environ["DEMO_PASSWORD"])
    await pg.keyboard.press("Enter")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
    return ctx, pg


async def theme(pg, t):
    await pg.evaluate(f"() => document.documentElement.setAttribute('data-theme', '{t}')")


async def cards(br, w, h):
    ctx, pg = await login(br, w, h)
    for t in ("day", "night"):
        await pg.goto(f"{BASE}/inventory/building?project={PID}")
        await pg.wait_for_selector(f"[data-testid=bv-skyline-counts-{BID}]", timeout=30000)
        await pg.click(f"[data-testid=bv-skyline-{BID}]")
        await theme(pg, t)
        for kind, num in CARDS:
            await pg.click(f"[data-testid=bv-tile-{num}]")
            await pg.wait_for_selector("[data-testid=flat-card-number]", timeout=15000)
            body = await pg.inner_text("[data-testid=flat-card]")
            check(f"card {kind} {w} {t}", num in body and ("Booked under BK-" in body if kind == "booked" else True)
                  and ("Held by" in body and "Expires" in body if kind == "held" else True))  # fmt: skip
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=os.path.join(OUT, f"card-{kind}-{t}-{w}.png"))
            await pg.keyboard.press("Escape")
            if await pg.locator("[data-testid=flat-card-close]").count():
                await pg.click("[data-testid=flat-card-close]")
            await pg.wait_for_selector("[data-testid=flat-card]", state="detached", timeout=5000)
        await pg.click("[data-testid=bv-tile-B-802]")
        await pg.click("[data-testid=flat-card-select]")
        check(f"card Select adds to selection {w} {t}",
              "1 selected" in await pg.inner_text("[data-testid=bv-selection-count]"))  # fmt: skip
        await pg.click("[data-testid=bv-clear-selection]")
    await pg.screenshot(path=os.path.join(OUT, f"skyline-counts-{w}.png"))
    await ctx.close()


async def swipe(br):
    ctx, pg = await login(br, 390, 844, touch=True)
    await pg.goto(f"{BASE}/inventory/building?project={PID}")
    await pg.wait_for_selector("[data-testid=bv-elevation]", timeout=30000)
    cdp = await ctx.new_cdp_session(pg)
    before = await pg.inner_text("[data-testid=bv-active-tower]")
    box = await pg.locator("[data-testid=bv-elevation]").bounding_box()
    y = box["y"] + min(120, box["height"] / 2)
    sl = await pg.evaluate("() => { const e = document.querySelector('[data-testid=bv-elevation]'); "
                           "e.scrollLeft = e.scrollWidth; return e.scrollLeft; }")  # fmt: skip
    pts = [(340 - i * 30, y) for i in range(10)]
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": pts[0][0], "y": y}]})
    for x, _ in pts[1:]:
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y}]})
        await pg.wait_for_timeout(16)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await pg.wait_for_timeout(800)
    after = await pg.inner_text("[data-testid=bv-active-tower]")
    check(
        "touch swipe left → next tower",
        before != after and "2 of" in after,
        f"{before!r} → {after!r} (scrollLeft {sl})",
    )
    await pg.screenshot(path=os.path.join(OUT, "swipe-390.png"))
    await ctx.close()


async def wizard(br):
    ctx, pg = await login(br, 1440, 900)
    seen = {}

    async def grab(route):
        if route.request.method == "POST":
            seen["body"] = json.loads(route.request.post_data or "{}")
            await route.abort()
        else:
            await route.continue_()

    await pg.route("**/api/inventory/status", grab)
    await pg.goto(f"{BASE}/bookings/new?project={PID}&block={BID}&customer_id={CID}")
    await pg.wait_for_selector("[data-testid=wiz-hold-B-802]", timeout=40000)
    await pg.click("[data-testid=wiz-hold-B-802]")
    await pg.wait_for_timeout(1500)
    await pg.screenshot(path=os.path.join(OUT, "wizard-hold-click.png"))
    await pg.wait_for_selector("[data-testid=hold-customer]", timeout=10000)
    await pg.wait_for_timeout(800)
    val = (await pg.inner_text("[data-testid=hold-customer]")).strip()
    check("wizard hold prefills the far customer", val and val not in ("—", "Select…"), repr(val))
    await pg.screenshot(path=os.path.join(OUT, "wizard-hold-far-customer.png"))
    await pg.fill("[data-testid=hold-note]", "A3-r1 intercepted")
    await pg.click("[data-testid=hold-reason-trigger]")
    await pg.locator("[data-testid^=hold-reason-opt-]").first.click()
    await pg.click("[data-testid=status-panel-apply]")
    await pg.wait_for_timeout(1500)
    b = seen.get("body") or {}
    check("wizard hold sends the far customer id", b.get("for_customer_id") == CID, json.dumps(b)[:200])
    await ctx.close()


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        if not os.environ.get("ONLY_WIZ"):
            for w, h in ((1440, 900), (390, 844)):
                await cards(br, w, h)
            await swipe(br)
        await wizard(br)
        await br.close()
    print(f"{sum(OK)}/{len(OK)} checks passed")
    sys.exit(0 if all(OK) else 1)


asyncio.run(main())
