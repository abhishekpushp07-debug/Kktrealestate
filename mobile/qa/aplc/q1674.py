"""Q-1674: dropped frames while the lifecycle sheets open and submit (web meter: requestAnimationFrame gaps on the Expo
web build, 60 Hz; dropped = expected − drawn over each window). 3 runs × 4 moments: the Actions sheet opening, the
transfer form with the grid picker opening, the summary step, and a submit (the complete form, its body refused in
flight with a 422 — nothing written) → the PIN sheet → the refusal on screen. Read-only otherwise."""
import json
import sys

sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import booking, go, inside, pin, run  # noqa: E402

T6 = "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
START = "() => { window.__fm = {t: [], on: true}; const f = (ts) => { if (!window.__fm.on) return; window.__fm.t.push(ts); requestAnimationFrame(f); }; requestAnimationFrame(f); }"
STOP = """() => { window.__fm.on = false; const t = window.__fm.t; const gaps = t.slice(1).map((x, i) => x - t[i]);
  const span = t[t.length - 1] - t[0]; const expected = Math.round(span / 16.667); const drawn = gaps.length;
  const dropped = Math.max(0, expected - drawn); gaps.sort((a, b) => a - b);
  return {frames: drawn, expected, dropped, dropped_pct: expected ? +(100 * dropped / expected).toFixed(2) : 0,
          median_ms: +(gaps[Math.floor(gaps.length / 2)] || 0).toFixed(1), worst_ms: +(gaps[gaps.length - 1] || 0).toFixed(1), span_ms: Math.round(span)}; }"""


async def window(pg, act, ms=1200):
    await pg.evaluate(START)
    await act()
    await pg.wait_for_timeout(ms)
    return await pg.evaluate(STOP)


async def main():
    res = {"actions_sheet": [], "transfer_form": [], "summary": [], "submit_refused": []}
    async with inside("owner") as pg:
        async def refuse(route):
            await route.continue_(post_data=json.dumps({"version": "x"}))

        await pg.route("**/complete", refuse)
        for _ in range(3):
            await booking(pg, T6)
            res["actions_sheet"].append(await window(pg, lambda: pg.click('[data-testid="booking-actions-button"]')))
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(600)
            res["transfer_form"].append(await window(pg, lambda: go(pg, f"/life/{T6}?k=transfer", "life-review"), 2000))
            await go(pg, f"/life/{T6}?k=handover", "life-review")
            res["summary"].append(await window(pg, lambda: pg.click('[data-testid="life-review"]')))

            async def submit():
                await pg.click('[data-testid="life-confirm"]')
                await pin(pg)
                await pg.wait_for_selector('[data-testid="life-error"]', timeout=30000)

            res["submit_refused"].append(await window(pg, submit, 800))
    allw = [w for v in res.values() for w in v]
    res["total"] = {"frames": sum(w["frames"] for w in allw), "expected": sum(w["expected"] for w in allw), "dropped": sum(w["dropped"] for w in allw)}
    res["total"]["dropped_pct"] = round(100 * res["total"]["dropped"] / max(1, res["total"]["expected"]), 2)
    res["per_run_pct"] = [round(100 * sum(res[k][i]["dropped"] for k in ("actions_sheet", "transfer_form", "summary", "submit_refused"))
                                / max(1, sum(res[k][i]["expected"] for k in ("actions_sheet", "transfer_form", "summary", "submit_refused"))), 2) for i in range(3)]
    json.dump(res, open("/app/mobile/qa/aplc/q1674_frames.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("total", "per_run_pct")}), [(k, [w["dropped_pct"] for w in v]) for k, v in res.items() if k in ("actions_sheet", "transfer_form", "summary", "submit_refused")])


run(main())
