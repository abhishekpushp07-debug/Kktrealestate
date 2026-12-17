"""AP-Q1 meter (Q-1676 / Q-1677 / JRN-1114): the app's API calls with the network log on, at human speed.
Session: cold start (a fresh browser, the phone's key already stored) → cover → unlock (PIN) → Home → Sales →
bookings list → 3 bookings → one lifecycle form (cancel on ZZ 6: opened, never sent). Read-only.
  python calls.py <label> [runs]   → qa/apq/calls_<label>.json
Per run: every /api call (t from page start, method, path, status), the calls in the first 5 s after the PIN,
duplicates in flight at once (same method + URL overlapping in time), and the 429 count."""
import asyncio
import json
import sys
import time

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

APP = "http://localhost:3001"
T6 = "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2"
BOOKINGS = ["ca638587-71f5-418e-8001-395935a4ca5d", T6, "693ac3e7-becb-47aa-989b-6dc6572cf86f"]
PAUSE = 2500  # human speed


async def go(pg, path, testid):
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{testid}"]', timeout=60000)
    await pg.wait_for_timeout(PAUSE)


async def session():
    calls, t0 = {}, time.monotonic()
    now = lambda: round((time.monotonic() - t0) * 1000)  # noqa: E731
    marks = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844})
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});")
        pg = await ctx.new_page()

        def on_req(r):
            if "/api/" in r.url:
                calls[id(r)] = {"t": now(), "m": r.method, "url": r.url.split("/api", 1)[1], "end": None, "status": None}

        async def on_done(r):
            c = calls.get(id(r))
            if c is not None:
                c["end"] = now()
                resp = await r.response()
                c["status"] = resp.status if resp else None

        def on_fail(r):
            c = calls.get(id(r))
            if c is not None:
                c["end"], c["status"] = now(), "failed"

        pg.on("request", on_req)
        pg.on("requestfinished", lambda r: asyncio.ensure_future(on_done(r)))
        pg.on("requestfailed", on_fail)
        await pg.goto(APP + "/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(PAUSE)
        marks["pin"] = now()
        await pg.click('[data-testid="cover-surface"]', force=True)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=120)
        await pg.wait_for_timeout(6000)
        marks["home"] = now()
        await go(pg, "/sales", "sales-projects-screen")
        marks["grid"] = now()
        await go(pg, "/sales/tower/21dca443-0913-4d8f-923f-c23959081b49", "sales-grid-floor-1")
        await go(pg, "/bookings", "bookings-screen")
        for bid in BOOKINGS:
            marks[f"booking_{bid[:8]}"] = now()
            await go(pg, f"/bookings/{bid}", "booking-actions-button")
        marks["life"] = now()
        await go(pg, f"/life/{T6}?k=cancel", "life-review")
        await pg.wait_for_timeout(2000)
        await b.close()
    rows = sorted(calls.values(), key=lambda c: c["t"])
    key = lambda c: (c["m"], c["url"])  # noqa: E731
    dup = []
    for i, a in enumerate(rows):
        for c in rows[i + 1:]:
            if key(c) == key(a) and c["t"] < (a["end"] or 10**9):
                dup.append([a["m"], a["url"], a["t"], c["t"]])
    first5 = [c for c in rows if marks["pin"] <= c["t"] <= marks["pin"] + 5000 + 1500]  # PIN typing ≈ 0.7 s + 5 s
    return {"marks": marks, "calls": rows, "total": len(rows), "after_pin_5s": len(first5),
            "after_pin_5s_list": [f'{c["m"]} {c["url"]}' for c in first5], "dup_in_flight": dup,
            "n429": sum(1 for c in rows if c["status"] == 429)}


async def main(label, runs):
    out = []
    for _ in range(runs):
        out.append(await session())
        r = out[-1]
        print(label, "total", r["total"], "after_pin_5s", r["after_pin_5s"], "dups", len(r["dup_in_flight"]), "429", r["n429"])
    json.dump(out, open(f"/app/mobile/qa/apq/calls_{label}.json", "w"), indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3))
