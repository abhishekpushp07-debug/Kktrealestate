"""3R Q-91 diagnostic: Universal night — which layer costs frames."""

import asyncio
from playwright.async_api import async_playwright

URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
FPS = """(ms) => new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++;
  if (performance.now() - t0 < ms) requestAnimationFrame(f); else r(n * 1000 / (performance.now() - t0)); };
  requestAnimationFrame(f); })"""
V = {
    "all_on": "",
    "rail_blur6": ".r-royal .u-rail { backdrop-filter: blur(6px) saturate(140%) !important; -webkit-backdrop-filter: blur(6px) saturate(140%) !important; }",
    "rail_blur10": ".r-royal .u-rail { backdrop-filter: blur(10px) !important; -webkit-backdrop-filter: blur(10px) !important; }",
    "rail_no_blur": ".r-royal .u-rail { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; }",
    "no_hatch": ":root[data-theme='night'] .r-royal-bg { background: radial-gradient(55% 38% at 8% 0%, rgba(66,165,245,.2), transparent 70%), radial-gradient(45% 36% at 100% 8%, rgba(149,117,205,.18), transparent 70%), radial-gradient(60% 45% at 40% 100%, rgba(38,198,218,.16), transparent 70%), linear-gradient(165deg, #0a1330 0%, #0c1d3a 50%, #0a2c35 100%) !important; }",
}


async def run():
    out = {}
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
        await pg.evaluate("document.documentElement.dataset.theme = 'night'")
        await pg.wait_for_timeout(3000)
        for k, css in V.items():
            await pg.evaluate(
                "(c) => { let s = document.getElementById('ab'); if (!s) { s = document.createElement('style'); s.id = 'ab'; document.head.appendChild(s); } s.textContent = c; }",
                css,
            )
            await pg.wait_for_timeout(400)
            out[k] = round(await pg.evaluate(FPS, 5000), 1)
        await br.close()
    print(out)


asyncio.run(run())
