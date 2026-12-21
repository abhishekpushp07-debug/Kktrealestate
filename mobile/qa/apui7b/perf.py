"""AP-UI7 Q-1725 / Q-1726 (read-only, Owner, Night, 390 px, Expo web build).
  python3 perf.py <tag>  → qa/apui7/perf_<tag>.json
- report open time ×10: from the route change to the first totals figure showing its text (FIN-1, then Home between);
- frame meter ×3: rAF while scrolling Home and the long FIN-1 Customer list (dropped = gaps over the median frame).
"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

TAG = sys.argv[1]
METER = "() => { window.__f = []; const f = (t) => { window.__f.push(t); if (window.__f.length < 200000) requestAnimationFrame(f); }; requestAnimationFrame(f); }"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"
OPEN = """async (p) => { const t0 = performance.now(); window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate'));
  for (;;) { const v = [...document.querySelectorAll('[data-testid^="report-total-"][data-testid$="-value"]')].find(e => (e.innerText || '').match(/\\d/));
    if (v && getComputedStyle(v).opacity !== '0') return performance.now() - t0; await new Promise(r => requestAnimationFrame(r)); } }"""


def frames(ts):
    d = [b - a for a, b in zip(ts, ts[1:])]
    med = sorted(d)[len(d) // 2]
    drop = sum(max(0, round(x / med) - 1) for x in d)
    return {"frames": len(d), "median_ms": round(med, 2), "dropped": drop, "dropped_pct": round(100 * drop / (len(d) + drop), 2)}


async def scroll(pg, n=6, dy=500):
    a = await pg.evaluate("() => performance.now()")
    await pg.mouse.move(195, 600)
    for s in (1, -1):
        for _ in range(n):
            await pg.mouse.wheel(0, s * dy)
            await pg.wait_for_timeout(420)
    b = await pg.evaluate("() => performance.now()")
    return frames(await pg.evaluate("([a, b]) => window.__f.filter(t => t >= a && t <= b)", [a, b]))


async def main():
    res = {"open_ms": [], "home": [], "report": []}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', '\"dark\"');")
        pg = await ctx.new_page()
        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        await pg.wait_for_timeout(2500)
        for _ in range(10):
            await pg.evaluate(GO, "/home")
            await pg.wait_for_selector('[data-testid="home-header"]', timeout=30000)
            await pg.wait_for_timeout(1200)
            res["open_ms"].append(round(await pg.evaluate(OPEN, "/report/fin-1")))
            await pg.wait_for_timeout(800)
        await pg.evaluate(METER)
        for _ in range(3):
            await pg.evaluate(GO, "/home")
            await pg.wait_for_selector('[data-testid="home-header"]', timeout=30000)
            await pg.wait_for_timeout(2000)
            res["home"].append(await scroll(pg))
            await pg.evaluate(GO, "/report/fin-1")
            await pg.wait_for_selector('[data-testid="report-level-customer"]', timeout=30000)
            await pg.wait_for_timeout(1500)
            await pg.click('[data-testid="report-level-customer"]')
            await pg.wait_for_timeout(3000)
            res["report"].append(await scroll(pg, 8, 600))
        await b.close()
    o = sorted(res["open_ms"])
    res["open_median_ms"] = o[len(o) // 2]
    json.dump(res, open(f"/app/mobile/qa/apui7b/perf_{TAG}.json", "w"), indent=1)
    print(json.dumps(res))


asyncio.run(main())
