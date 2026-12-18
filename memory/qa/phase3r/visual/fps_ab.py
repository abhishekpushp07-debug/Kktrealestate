"""3R Q-91: the same pages with and without the Royal scope (A/B), to separate the effects' cost from this headless box."""

import asyncio, json, os
from playwright.async_api import async_playwright

OUT = os.path.dirname(os.path.abspath(__file__))
URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
FPS = """(ms) => new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++;
  if (performance.now() - t0 < ms) requestAnimationFrame(f); else r(n * 1000 / (performance.now() - t0)); };
  requestAnimationFrame(f); })"""
OFF = "document.querySelectorAll('.r-royal').forEach(e => e.classList.remove('r-royal', 'r-royal-bg'))"


async def run():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(
            args=["--enable-gpu-rasterization", "--ignore-gpu-blocklist"]
        )
        pg = await (
            await br.new_context(viewport={"width": 1440, "height": 900})
        ).new_page()
        await pg.goto(URL + "/login")
        await pg.fill("input[type=email]", "admin@kkt.in")
        await pg.fill(
            "input[type=password]", os.environ.get("TEST_PASSWORD", "Kkt@12345")
        )
        await pg.keyboard.press("Enter")
        await pg.wait_for_url("**/dashboard", timeout=60000)
        cdp = await pg.context.new_cdp_session(pg)
        for theme in ("day", "night"):
            for name, path, sel in (
                ("hub", "/reports", "reports-hub"),
                ("universal", "/reports/universal", "universal-page"),
            ):
                await pg.goto(URL + path)
                await pg.wait_for_selector(f"[data-testid={sel}]")
                await pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                await pg.wait_for_timeout(3000)
                on = await pg.evaluate(FPS, 5000)
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                on4 = await pg.evaluate(FPS, 5000)
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                await pg.evaluate(OFF)
                await pg.wait_for_timeout(500)
                off = await pg.evaluate(FPS, 5000)
                out[f"{name}_{theme}"] = {
                    "royal_on_fps": round(on, 1),
                    "royal_on_fps_4x_cpu": round(on4, 1),
                    "royal_off_fps": round(off, 1),
                }
        await br.close()
    json.dump(out, open(f"{OUT}/fps_ab.json", "w"), indent=1)
    print(out)


asyncio.run(run())
