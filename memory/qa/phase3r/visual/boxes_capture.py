"""3R-E Q-91 with every box animated: fps (normal + 4x CPU) on Universal and the Whole-company book, both themes;
max boxes sweeping at once; a short webm of the boxes per theme. Usage: python boxes_capture.py"""

import asyncio
import json
import os
import shutil

from playwright.async_api import async_playwright

OUT = os.path.dirname(os.path.abspath(__file__))
URL = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0]
FPS = """(ms) => new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++;
  if (performance.now() - t0 < ms) requestAnimationFrame(f); else r(n * 1000 / (performance.now() - t0)); };
  requestAnimationFrame(f); })"""
# the most boxes sweeping at once (useRoyal's slot ticker marks them data-r-sweep), sampled over 12 s
SWEEP = """async () => { let mx = 0; for (let s = 0; s < 80; s++) {
  mx = Math.max(mx, document.querySelectorAll('[data-r-sweep]').length); await new Promise(r => setTimeout(r, 150)); }
  return { boxes: document.querySelectorAll('.r-fx').length, max_sweeping_at_once: mx }; }"""
PAGES = (
    ("universal", "/reports/universal"),
    ("company_book", "/reports/universal?preset=company"),
)


async def login(pg):
    await pg.goto(URL + "/login")
    await pg.fill("input[type=email]", "admin@kkt.in")
    await pg.fill("input[type=password]", os.environ.get("TEST_PASSWORD", "Kkt@12345"))
    await pg.keyboard.press("Enter")
    await pg.wait_for_url("**/dashboard", timeout=60000)


async def run():
    out = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(
            args=["--enable-gpu-rasterization", "--ignore-gpu-blocklist"]
        )
        pg = await (
            await br.new_context(viewport={"width": 1440, "height": 900})
        ).new_page()
        await login(pg)
        cdp = await pg.context.new_cdp_session(pg)
        for theme in ("day", "night"):
            for name, path in PAGES:
                await pg.goto(URL + path)
                await pg.wait_for_selector("[data-testid=u-kpis]", timeout=60000)
                await pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                await pg.locator(
                    "[data-testid=u-kpis]"
                ).first.scroll_into_view_if_needed()
                await pg.wait_for_timeout(2500)
                r = {"fps": round(await pg.evaluate(FPS, 5000), 1)}
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                r["fps_4x_cpu"] = round(await pg.evaluate(FPS, 5000), 1)
                await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 1})
                r.update(await pg.evaluate(SWEEP))
                await pg.screenshot(path=f"{OUT}/boxes_{name}_{theme}.png")
                out[f"{name}_{theme}"] = r
                print(name, theme, r, flush=True)
        # reduced motion: no running animations on the boxes
        await pg.emulate_media(reduced_motion="reduce")
        await pg.goto(URL + "/reports/universal")
        await pg.wait_for_selector("[data-testid=u-kpis]", timeout=60000)
        await pg.wait_for_timeout(1500)
        out["reduced_motion_running_box_animations"] = await pg.evaluate(
            "document.getAnimations().filter(a => ['r-box-ray','r-ring-x','r-ring-y'].includes(a.animationName)).length"
        )
        # videos
        for theme in ("day", "night"):
            vd = f"/tmp/vid_{theme}"
            shutil.rmtree(vd, ignore_errors=True)
            ctx = await br.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=vd,
                                       record_video_size={"width": 1280, "height": 720})  # fmt: skip
            v = await ctx.new_page()
            await login(v)
            await v.goto(URL + "/reports/universal?preset=company")
            await v.wait_for_selector("[data-testid=u-kpis]", timeout=60000)
            await v.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
            await v.locator("[data-testid=u-kpis]").first.scroll_into_view_if_needed()
            await v.wait_for_timeout(14000)
            path = await v.video.path()
            await ctx.close()
            shutil.copy(path, f"{OUT}/boxes_{theme}.webm")
        await br.close()
    json.dump(out, open(f"{OUT}/boxes_fps.json", "w"), indent=1)
    print(out)


asyncio.run(run())
