"""3R Q-91: which part of the Royal scope costs frames on Universal (diagnostic)."""

import asyncio, json, os
from playwright.async_api import async_playwright

URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
FPS = """(ms) => new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++;
  if (performance.now() - t0 < ms) requestAnimationFrame(f); else r(n * 1000 / (performance.now() - t0)); };
  requestAnimationFrame(f); })"""
V = {
    "all_on": "",
    "no_anim": ".r-royal *, .r-royal *::before, .r-royal *::after { animation: none !important; }",
    "no_blur": ".r-royal * { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; }",
    "no_run": ".r-royal *::before { animation: none !important; }",
    "no_ray": ".r-royal *::after { animation: none !important; }",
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
        await pg.wait_for_timeout(3000)
        for k, css in V.items():
            await pg.evaluate(
                "(c) => { let s = document.getElementById('ab'); if (!s) { s = document.createElement('style'); s.id = 'ab'; document.head.appendChild(s); } s.textContent = c; }",
                css,
            )
            await pg.wait_for_timeout(400)
            out[k] = round(await pg.evaluate(FPS, 4000), 1)
        out[
            "counts"
        ] = await pg.evaluate("""() => { const r = document.querySelector('.r-royal'); let blur = 0, anim = 0;
          r.querySelectorAll('*').forEach(e => { const s = getComputedStyle(e); if (s.backdropFilter && s.backdropFilter !== 'none') blur++;
            if (getComputedStyle(e, '::before').animationName !== 'none') anim++; if (getComputedStyle(e, '::after').animationName !== 'none') anim++; });
          return {blur, anim_pseudo: anim}; }""")
        await br.close()
    print(out)


asyncio.run(run())
