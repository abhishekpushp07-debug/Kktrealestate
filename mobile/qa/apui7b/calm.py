"""AP-UI7b REQ-1851: with reduce motion the AP-UI7 look holds still: every element's transform + opacity is
identical 1.5 s apart on Home, a report (silk card, skeleton → figures) and the controls demo (checkbox, switch,
segmented); without it something moves. Read-only, Owner, Day and Night, 390 px. → calm.json + calm_*.jpg."""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"
SNAP = """() => [...document.querySelectorAll('#root *')].map(e => { const s = getComputedStyle(e); return s.transform + '/' + s.opacity; }).join('|')"""
PAGES = [("home", None, "home-header", 3000), ("report", "/report/fin-1", "report-totals", 4000), ("demo", "/lab-ui", "lab-ui", 2500)]


async def one(p, scheme, motion):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme=scheme, reduced_motion=motion)
    await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', {json.dumps(json.dumps(scheme))});")
    pg = await ctx.new_page()
    await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
    await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
    await pg.wait_for_timeout(800)
    await hold_open(pg)
    await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
    await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
    out = {}
    for name, path, tid, settle in PAGES:
        if path:
            await pg.evaluate(GO, path)
        await pg.wait_for_selector(f'[data-testid="{tid}"]', timeout=40000)
        await pg.wait_for_timeout(settle)
        a = await pg.evaluate(SNAP)
        await pg.wait_for_timeout(1500)
        c = await pg.evaluate(SNAP)
        diff = sum(1 for x, y in zip(a.split("|"), c.split("|")) if x != y) + abs(len(a.split("|")) - len(c.split("|")))
        out[name] = {"moving": a != c, "elements_changed": diff}
        if motion == "reduce":
            await pg.screenshot(path=f"/app/mobile/qa/apui7b/calm_{scheme}_{name}.jpg", type="jpeg", quality=60)
    await b.close()
    return out


async def main():
    r = {}
    async with async_playwright() as p:
        for scheme in ("light", "dark"):
            for motion in ("no-preference", "reduce"):
                r[f"{scheme}_{motion}"] = await one(p, scheme, motion)
                print(scheme, motion, r[f"{scheme}_{motion}"])
    r["pass"] = all(not v["moving"] for k, x in r.items() if k.endswith("reduce") for v in x.values()) and all(
        any(v["moving"] for v in x.values()) for k, x in r.items() if k.endswith("no-preference"))
    json.dump(r, open("/app/mobile/qa/apui7b/calm.json", "w"), indent=1)
    print("PASS" if r["pass"] else "FAIL")


asyncio.run(main())
