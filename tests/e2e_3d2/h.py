# Shared helpers for JRN-354 Day-1 e2e (tscheck-3d2-)
import asyncio, os, json, sys
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # tests/preview_url.py
from preview_url import preview_base  # noqa: E402

BASE = preview_base()
SHOTS = "/app/test_reports/shots_3d2"
STATE = "/tmp/3d2_state.json"
os.makedirs(SHOTS, exist_ok=True)


async def run(body):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        kw = {"viewport": {"width": 1280, "height": 800}}
        if os.path.exists(STATE):
            kw["storage_state"] = STATE
        ctx = await b.new_context(**kw)
        page = await ctx.new_page()
        page.set_default_timeout(20000)
        page.on("pageerror", lambda e: print("PAGEERROR", str(e)[:200]))
        await page.goto(BASE + "/")
        await page.wait_for_timeout(2500)
        if "/login" in page.url:
            await page.get_by_test_id("login-email-input").fill("admin@kkt.in")
            await page.get_by_test_id("login-password-input").fill("Kkt@12345")
            await page.get_by_test_id("login-submit-button").click()
            await page.get_by_test_id("home-page").wait_for(timeout=40000)
            await ctx.storage_state(path=STATE)
        try:
            await body(page)
        except Exception as e:
            print("FAILED:", str(e)[:600])
            await shot(page, "zz-fail")
        await b.close()


async def shot(page, name):
    path = f"{SHOTS}/{name}.jpg"
    await page.screenshot(path=path, quality=40, type="jpeg")
    print("SHOT", path)


async def tids(page, scope="body", rx=""):
    return await page.eval_on_selector_all(
        f"{scope} [data-testid]",
        "(els, rx) => els.filter(e => new RegExp(rx).test(e.dataset.testid)).map(e => e.dataset.testid + '|' + e.tagName + '|' + (e.innerText||e.value||'').slice(0,50).replace(/\\n/g,' '))",
        rx,
    )


async def toasts(page):
    return await page.locator("[data-sonner-toast]").all_inner_texts()
