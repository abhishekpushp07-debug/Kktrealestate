"""AP-Q3 frame meter (Q-1680): the 5 busiest flows, 3 runs each, web rAF meter (aplc/q1674.py's), 390 × 844.
Flows: Home → report (tap the Collected orb, the report renders), Sales grid scroll (Tower C, 6 wheel flicks),
wizard (Who → Price & Plan with the price card), booking detail (open + scroll to the waivers), lifecycle sheet (the
Actions sheet, then the transfer form with the grid). Read-only."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import go, inside, run  # noqa: E402

START = "() => { window.__fm = {t: [], on: true}; const f = (ts) => { if (!window.__fm.on) return; window.__fm.t.push(ts); requestAnimationFrame(f); }; requestAnimationFrame(f); }"
STOP = """() => { window.__fm.on = false; const t = window.__fm.t; const gaps = t.slice(1).map((x, i) => x - t[i]);
  const span = t[t.length - 1] - t[0]; const expected = Math.round(span / 16.667); const drawn = gaps.length;
  const dropped = Math.max(0, expected - drawn); gaps.sort((a, b) => a - b);
  return {frames: drawn, expected, dropped, dropped_pct: expected ? +(100 * dropped / expected).toFixed(2) : 0,
          median_ms: +(gaps[Math.floor(gaps.length / 2)] || 0).toFixed(1), worst_ms: +(gaps[gaps.length - 1] || 0).toFixed(1), span_ms: Math.round(span)}; }"""

T5, T6 = "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
BID, FLAT = "21dca443-0913-4d8f-923f-c23959081b49", "fae3cd2d-1831-4da1-be4e-5b8ea3333b6e"


async def meter(pg, act, ms):
    await pg.evaluate(START)
    await act()
    await pg.wait_for_timeout(ms)
    return await pg.evaluate(STOP)


async def main():
    res = {k: [] for k in ("home_report", "grid_scroll", "wizard", "booking_detail", "lifecycle_sheet")}
    async with inside("owner") as pg:
        for _ in range(3):
            await go(pg, "/home", "home-orb-fin-2")
            await pg.wait_for_timeout(1500)
            res["home_report"].append(await meter(pg, lambda: pg.click('[data-testid="home-orb-fin-2"]'), 2500))
            await go(pg, f"/sales/tower/{BID}", "sales-grid-floor-1")
            await pg.mouse.move(195, 500)

            async def flicks():
                for i in range(6):
                    await pg.mouse.wheel(0, 500 if i < 3 else -500)
                    await pg.wait_for_timeout(250)
            res["grid_scroll"].append(await meter(pg, flicks, 800))
            await go(pg, f"/book/{FLAT}", "book-who-search")

            async def wizard():
                await pg.fill('[data-testid="book-who-search"]', "ZZ App")
                hit = await pg.wait_for_selector('[data-testid^="book-who-hit-"]', timeout=30000)
                await hit.click()
                await pg.click('[data-testid="book-next"]')
                await pg.wait_for_selector('[data-testid="book-breakdown"]', timeout=30000)
            res["wizard"].append(await meter(pg, wizard, 1200))

            async def detail():
                await go(pg, f"/bookings/{T5}", "booking-actions-button")
                for _ in range(4):
                    await pg.mouse.wheel(0, 600)
                    await pg.wait_for_timeout(200)
            res["booking_detail"].append(await meter(pg, detail, 800))
            await go(pg, f"/bookings/{T6}", "booking-actions-button")

            async def sheet():
                await pg.click('[data-testid="booking-actions-button"]')
                await pg.wait_for_selector('[data-testid="booking-action-transfer"]')
                await pg.wait_for_timeout(500)
                await pg.click('[data-testid="booking-action-transfer"]')
                await pg.wait_for_selector('[data-testid="life-grid"]', timeout=30000)
            res["lifecycle_sheet"].append(await meter(pg, sheet, 1200))
    summary = {k: [w["dropped_pct"] for w in v] for k, v in res.items()}
    json.dump({"summary": summary, "runs": res}, open("/app/mobile/qa/apq/q1680_frames.json", "w"), indent=1)
    print(json.dumps(summary))


run(main())
