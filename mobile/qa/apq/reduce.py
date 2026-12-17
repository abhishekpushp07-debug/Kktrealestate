"""AP-Q3 reduce-motion: with the OS asking for reduced motion, the moving parts (slides, springs, scales) stop and only
fades remain. Meter: during 700 ms after each trigger, the elements whose CSS transform changes between samples
(every 50 ms). Same flows with motion on, for contrast. → qa/apq/reduce_motion.json"""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
sys.path.insert(0, "/app/mobile/qa/apq")
from drive import go, inside, run  # noqa: E402
from sweep import T5, T6  # noqa: E402

SAMPLE = """async () => { const snap = () => { const m = new Map(); document.querySelectorAll('*').forEach((e, i) => { const t = getComputedStyle(e).transform;
  if (t && t !== 'none') m.set(e, t); }); return m; };
  let prev = snap(); const moved = new Set();
  for (let i = 0; i < 14; i++) { await new Promise(r => setTimeout(r, 50)); const cur = snap();
    cur.forEach((t, e) => { if (prev.has(e) && prev.get(e) !== t && !(e.getAttribute('data-testid') || '').includes('pulse')) moved.add(e); }); prev = cur; }
  return moved.size; }"""


async def flows(pg):
    out = {}
    await go(pg, "/settings", "settings-header")
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", "/home")
    out["home_enter"] = await pg.evaluate(SAMPLE)
    await pg.wait_for_timeout(1000)
    await pg.click('[data-testid="home-folder-money"]')
    out["folder_sheet"] = await pg.evaluate(SAMPLE)
    await pg.keyboard.press("Escape")
    await go(pg, f"/bookings/{T6}", "booking-actions-button")
    await pg.click('[data-testid="booking-actions-button"]')
    out["actions_sheet"] = await pg.evaluate(SAMPLE)
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(600)
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", f"/life/{T5}?k=waiver_request")
    out["life_form"] = await pg.evaluate(SAMPLE)
    return out


async def main():
    res = {}
    for reduce in (True, False):
        async with inside("owner", reduce=reduce) as pg:
            res["reduce" if reduce else "motion_on"] = await flows(pg)
    json.dump(res, open("/app/mobile/qa/apq/reduce_motion.json", "w"), indent=1)
    print(res)


run(main())
