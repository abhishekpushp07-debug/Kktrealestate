import asyncio, sys
from playwright.async_api import async_playwright

B = "http://127.0.0.1:8072"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for w, name in ((1440, "desktop"), (390, "mobile")):
            ctx = await b.new_context(viewport={"width": w, "height": 900}, extra_http_headers={"x-rate-limit-bypass": "kkt-test-bypass-local"})
            pg = await ctx.new_page()
            await pg.goto(B + "/login")
            await pg.fill('[data-testid="login-email-input"]', "admin@kkt.in")
            await pg.fill('input[type="password"]', "Kkt@12345")
            await pg.keyboard.press("Enter")
            await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
            await pg.goto(B + "/settings")
            el = pg.locator('[data-testid^="owner-app-identifier-"]').first
            await el.wait_for(timeout=60000)
            await el.scroll_into_view_if_needed()
            texts = await pg.locator('[data-testid^="owner-app-pending-"]').all_inner_texts()
            print(name, texts)
            card = pg.locator('[data-testid^="owner-app-pending-"]').first.locator("xpath=ancestor::section[1]")
            target = card if await card.count() else pg
            await target.screenshot(path=f"/root/le1/card_{name}.png")
            await ctx.close()
        await b.close()


asyncio.run(main())
