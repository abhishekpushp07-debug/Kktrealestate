import asyncio
from playwright.async_api import async_playwright

URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]


async def run():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await (
            await br.new_context(viewport={"width": 1440, "height": 900})
        ).new_page()
        await pg.goto(URL + "/login")
        await pg.fill("input[type=email]", "admin@kkt.in")
        await pg.fill("input[type=password]", "Kkt@12345")
        await pg.keyboard.press("Enter")
        await pg.wait_for_url("**/dashboard", timeout=60000)
        await pg.goto(URL + "/reports/universal")
        await pg.wait_for_selector("[data-testid=universal-page]")
        await pg.wait_for_timeout(3000)
        print(
            await pg.evaluate(
                """() => document.getAnimations().map(a => { const t = a.effect && a.effect.target; return (a.animationName || a.constructor.name) + ' ' + (a.effect.pseudoElement || '') + ' ' + (t ? (t.className && t.className.baseVal === undefined ? String(t.className).slice(0, 40) : t.tagName) : '') + ' ' + a.playState; })"""
            )
        )
        await br.close()


asyncio.run(run())
