"""AP-UI6 clips + Q-1715 frame meter (Night, 390×844, Owner on the Expo web build; read-only).
  python3 clips.py <night|light> → /tmp/apul/raw_ui6.webm + qa/apui6/clips_<scheme>.json (marks + frame meter)
Clips: the water unlock, Home orbs (idle + scroll), the lens drop gliding over the report levels, a report card
scroll. The meter samples requestAnimationFrame while scrolling Home and the FIN-1 report (orbs animating).
"""
import asyncio
import json
import os
import shutil
import sys
import time

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402

SCHEME = sys.argv[1]
OUT = "/app/mobile/qa/apui6"
METER = """() => { window.__f = []; const f = (t) => { window.__f.push(t); if (window.__f.length < 100000) requestAnimationFrame(f); }; requestAnimationFrame(f); }"""


def frames(ts):
    d = [b - a for a, b in zip(ts, ts[1:])]
    if not d:
        return None
    med = sorted(d)[len(d) // 2]
    drop = sum(max(0, round(x / med) - 1) for x in d)
    return {"frames": len(d), "median_ms": round(med, 2), "dropped": drop, "dropped_pct": round(100 * drop / (len(d) + drop), 2)}


async def scroll(pg, n=6, dy=500):
    t0 = await pg.evaluate("() => performance.now()")
    for _ in range(n):
        await pg.mouse.wheel(0, dy)
        await pg.wait_for_timeout(450)
    for _ in range(n):
        await pg.mouse.wheel(0, -dy)
        await pg.wait_for_timeout(450)
    t1 = await pg.evaluate("() => performance.now()")
    return frames(await pg.evaluate("([a, b]) => window.__f.filter(t => t >= a && t <= b)", [t0, t1]))


async def go(pg, path, tid):
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{tid}"]', timeout=40000)


async def main():
    res, marks = {}, {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark" if SCHEME == "night" else "light",
                                  record_video_dir=f"{OUT}/tmp", record_video_size={"width": 390, "height": 844})
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});"
                                  f"localStorage.setItem('theme_pref', {json.dumps(json.dumps('dark' if SCHEME == 'night' else 'light'))});")
        pg = await ctx.new_page()
        t0 = time.monotonic()
        mark = lambda k: marks.__setitem__(k, round(time.monotonic() - t0, 2))  # noqa: E731
        try:
            await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
            await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
            await pg.wait_for_timeout(2500)
            mark("unlock_start")
            await pg.mouse.move(195, 420)
            await pg.mouse.down()
            await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=15000)
            await pg.mouse.up()
            await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
            await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
            await pg.wait_for_timeout(1500)
            mark("unlock_end")
            await pg.evaluate(METER)
            mark("home_start")
            await pg.wait_for_timeout(3500)
            await pg.mouse.move(195, 600)
            res["home_scroll"] = await scroll(pg)
            mark("home_end")
            await go(pg, "/report/fin-1", "report-header")
            await pg.wait_for_timeout(3000)
            mark("lens_start")
            for lv in ("project", "tower", "flat", "company"):
                await pg.click(f'[data-testid="report-level-{lv}"]')
                await pg.wait_for_timeout(1300)
            mark("lens_end")
            await pg.click('[data-testid="report-level-tower"]')
            await pg.wait_for_timeout(2500)
            mark("card_start")
            await pg.mouse.move(195, 600)
            res["report_scroll"] = await scroll(pg, 5, 450)
            mark("card_end")
        except Exception as e:  # noqa: BLE001
            res["error"] = str(e)[:300]
        finally:
            await ctx.close()
            await b.close()
    v = os.listdir(f"{OUT}/tmp")
    shutil.move(f"{OUT}/tmp/{v[0]}", f"/tmp/apul/raw_ui6_{SCHEME}.webm")
    os.rmdir(f"{OUT}/tmp")
    json.dump({"results": res, "marks": marks}, open(f"{OUT}/clips_{SCHEME}.json", "w"), indent=1)
    print(json.dumps(res), marks)


asyncio.run(main())
