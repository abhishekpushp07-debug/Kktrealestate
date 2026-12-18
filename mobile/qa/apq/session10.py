"""AP-Q3: a 10-minute scripted session over every screen (human pace, ~3 s a step), Owner phone, 390 × 844, with the
console and page errors logged. Read-only (forms opened, never sent; sheets opened and closed).
→ qa/apq/session10.json"""
import json
import sys
import time

sys.path.insert(0, "/app/mobile/qa/aplc")
sys.path.insert(0, "/app/mobile/qa/apq")
from drive import go, inside, run  # noqa: E402
from sweep import BID, FLAT, PID, T5, T6  # noqa: E402

STEPS = [("/home", "home-header", None), (None, None, '[data-testid="home-folder-money"]'), ("/report/fin-1", "report-header", None),
         ("/report/sal-1", "report-header", None), ("/sales", "sales-projects-screen", None), (f"/sales/{PID}", "sales-towers-screen", None),
         (f"/sales/tower/{BID}", "sales-grid-screen", None), (None, None, '[data-testid="sales-grid-flat-C-1102"]'),
         (f"/book/{FLAT}", "book-who-search", None), ("/bookings", "bookings-screen", None), (f"/bookings/{T5}", "booking-actions-button", None),
         (None, None, '[data-testid="booking-actions-button"]'), (f"/pay/{T5}", "pay-screen", None), ("/cheques", "cheques-screen", None),
         ("/downloads", "downloads-screen", None), (f"/life/{T6}?k=transfer", "life-review", None), (f"/life/{T6}?k=cancel", "life-review", None),
         (f"/life/{T5}?k=waiver_request", "life-review", None), ("/settings", "settings-header", None), ("/universal", "universal-screen", None)]


async def main():
    logs, steps, t0 = [], 0, time.monotonic()
    async with inside("owner") as pg:
        pg.on("console", lambda m: m.type in ("error", "warning") and logs.append({"t": round(time.monotonic() - t0), "type": m.type, "text": m.text[:160], "url": (m.location or {}).get("url", "")[-80:]}))
        pg.on("pageerror", lambda e: logs.append({"t": round(time.monotonic() - t0), "type": "pageerror", "text": str(e)[:160]}))
        while time.monotonic() - t0 < 600:
            for path, tid, tap in STEPS:
                try:
                    if path:
                        await go(pg, path, tid)
                    if tap:
                        await pg.click(tap)
                        await pg.wait_for_timeout(1500)
                        await pg.keyboard.press("Escape")
                    await pg.wait_for_timeout(2500)
                    steps += 1
                except Exception as e:  # noqa: BLE001
                    logs.append({"t": round(time.monotonic() - t0), "type": "step-failed", "text": f"{path or tap}: {str(e).splitlines()[0][:120]}"})
                if time.monotonic() - t0 >= 600:
                    break
    out = {"seconds": round(time.monotonic() - t0), "steps": steps, "errors": logs,
           "by_kind": {k: sum(1 for x in logs if x["type"] == k) for k in ("error", "warning", "pageerror", "step-failed")}}
    json.dump(out, open("/app/mobile/qa/apq/session10.json", "w"), indent=1)
    print(out["seconds"], out["steps"], out["by_kind"], [x["text"][:90] + " " + x.get("url", "")[-40:] for x in logs][:10])


run(main())
