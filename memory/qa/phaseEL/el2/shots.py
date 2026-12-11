"""EL2 lab proof (screenshots + DOM facts): the Owner's Settings card (set the codes through it), Admin's Settings
(no card), the sign-in page lock → the curtain on the sign-in address, a signed-in browser → plain white curtain,
then the unlock box. Usage: python shots.py WEB OUTDIR"""

import asyncio
import json
import os
import sys

from playwright.async_api import async_playwright

WEB, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
LOCK, UNLOCK = "604917", "8273619405"
R: dict = {}


async def ctx_page(br, tag):
    ctx = await br.new_context(viewport={"width": 1440, "height": 900})
    pg = await ctx.new_page()
    R[tag] = {"console_errors": [], "api_4xx_5xx": []}
    pg.on("console", lambda m: R[tag]["console_errors"].append(m.text[:160]) if m.type == "error" else None)
    pg.on(
        "response",
        lambda r: R[tag]["api_4xx_5xx"].append((r.status, r.url.split("/api", 1)[-1][:60]))
        if "/api/" in r.url and r.status >= 400
        else None,
    )
    return ctx, pg


async def login(pg, email, pw):
    await pg.goto(WEB + "/login")
    await pg.fill("[data-testid=login-email-input]", email)
    await pg.fill("[data-testid=login-password-input]", pw)
    await pg.click("[data-testid=login-submit-button]")
    await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)


async def settings(pg, tag):
    await pg.goto(WEB + "/settings")
    await pg.wait_for_selector("[data-testid=settings-platform-console-link], form", timeout=60000)
    await pg.wait_for_load_state("networkidle", timeout=60000)
    R[tag]["card"] = await pg.locator("[data-testid=emergency-lock-card]").count()
    body = (await pg.inner_text("body")).lower()
    i = body.find("emergency")
    R[tag]["emergency_word"] = body[max(0, i - 120) : i + 80] if i >= 0 else False


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        octx, owner = await ctx_page(br, "owner")
        await login(owner, os.environ["OWNER_BOOTSTRAP_EMAIL"].strip().lower(), os.environ["OWNER_BOOTSTRAP_PASSWORD"])
        await settings(owner, "owner")
        card = owner.locator("[data-testid=emergency-lock-card]")
        R["owner"]["status_before"] = await owner.inner_text("[data-testid=emergency-lock-status]")
        await owner.fill("[data-testid=emergency-lock-password]", os.environ["OWNER_BOOTSTRAP_PASSWORD"])
        await owner.fill("[data-testid=emergency-lock-lock-code]", LOCK)
        await owner.fill("[data-testid=emergency-lock-unlock-code]", UNLOCK)
        t0 = asyncio.get_event_loop().time()
        await owner.click("[data-testid=emergency-lock-save]")
        await owner.wait_for_function(
            "document.querySelector('[data-testid=emergency-lock-status]')?.innerText.trim() === 'Set'", timeout=60000
        )
        R["owner"]["status_after"] = await owner.inner_text("[data-testid=emergency-lock-status]")
        R["owner"]["save_s"] = round(asyncio.get_event_loop().time() - t0, 2)
        html = await owner.content()
        R["owner"]["digits_on_page"] = any(c in html for c in (LOCK, UNLOCK))
        await card.scroll_into_view_if_needed()
        await owner.screenshot(path=os.path.join(OUT, "settings-owner.png"))
        await card.screenshot(path=os.path.join(OUT, "settings-owner-card.png"))

        actx, admin = await ctx_page(br, "admin")
        await login(admin, "admin@kkt.in", os.environ["DEMO_PASSWORD"])
        await settings(admin, "admin")
        await admin.screenshot(path=os.path.join(OUT, "settings-admin.png"))
        admin2 = await actx.new_page()  # a 2nd, idle tab of the same browser
        await admin2.goto(WEB + "/settings")
        await admin2.wait_for_load_state("networkidle", timeout=60000)

        sctx, sign = await ctx_page(br, "signin")  # the sign-in page: code + phone empty, the 6-digit lock code
        await sign.goto(WEB + "/login")
        await sign.click("[data-testid=login-tab-staff]")
        await sign.fill("[data-testid=staff-login-pin]", LOCK)
        await sign.click("[data-testid=staff-login-submit]")
        await sign.wait_for_selector("[data-testid=curtain-box]", timeout=30000)
        R["signin"]["text_on_screen"] = (await sign.inner_text("body")).strip()
        await sign.screenshot(path=os.path.join(OUT, "signin-under-curtain.png"))

        await admin.goto(WEB + "/dashboard")  # the signed-in browser: its next call gets 409 LOCKED
        await admin.wait_for_selector("[data-testid=curtain]", timeout=30000)
        R["admin"]["curtain_text"] = (await admin.inner_text("body")).strip()
        R["admin"]["curtain_bg"] = await admin.evaluate("getComputedStyle(document.querySelector('[data-testid=curtain]')).backgroundColor")
        R["admin"]["curtain_has_box"] = await admin.locator("[data-testid=curtain-box]").count()
        await admin.screenshot(path=os.path.join(OUT, "curtain.png"))
        await admin2.wait_for_selector("[data-testid=curtain]", timeout=5000)  # BroadcastChannel: the idle tab too
        R["admin"]["idle_tab_white"] = (await admin2.inner_text("body")).strip() == ""
        await admin.go_back()
        R["admin"]["back_still_white"] = await admin.locator("[data-testid=curtain]").count()
        R["storage"] = {
            t: await pg.evaluate("JSON.stringify([Object.entries(localStorage), Object.entries(sessionStorage)])")
            for t, pg in (("admin", admin), ("signin", sign), ("owner", owner))
        }
        R["codes_in_storage"] = any(c in v for v in R["storage"].values() for c in (LOCK, UNLOCK))

        await sign.fill("[data-testid=curtain-box]", "111111")  # wrong: the box just clears
        await sign.keyboard.press("Enter")
        await sign.wait_for_function("document.querySelector('[data-testid=curtain-box]')?.value === ''")
        await sign.fill("[data-testid=curtain-box]", UNLOCK)
        await sign.keyboard.press("Enter")
        await sign.wait_for_selector("[data-testid=staff-login-form], [data-testid=login-form]", timeout=30000)
        R["signin"]["after_unlock_curtain"] = await sign.locator("[data-testid=curtain]").count()
        await sign.screenshot(path=os.path.join(OUT, "after-unlock.png"))
        for c in (octx, actx, sctx):
            await c.close()
        await br.close()
    print(json.dumps(R, indent=1))
    json.dump(R, open(os.path.join(OUT, "el2.json"), "w"), indent=1)


asyncio.run(main())
