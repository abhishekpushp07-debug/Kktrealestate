"""AP-UI7b proof (read-only, Owner, Day, 390×844, video): every icon-only button says its name on a long press
and does nothing else; a tap still does what it did; the ✓ morph on read-only successes (filter Done, a booking
document Open) and on the MOCKED controls demo (/lab-ui). → qa/apui7b/tips.json, /tmp/ui7b/raw_tips.webm, marks.
Nothing is written: filters are applied locally, the document is only fetched, the demo never calls the server."""
import asyncio
import json
import os
import shutil
import sys
import time

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

T5 = "ca638587-71f5-418e-8001-395935a4ca5d"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"
OUT = "/app/mobile/qa/apui7b"
res, marks = [], {}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light", record_video_dir="/tmp/ui7b/v", record_video_size={"width": 390, "height": 844})
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', {json.dumps(json.dumps('light'))});")
        pg = await ctx.new_page()
        t0 = time.monotonic()
        mark = lambda k: marks.__setitem__(k, round(time.monotonic() - t0, 2))  # noqa: E731
        sel = lambda t: f'[data-testid="{t}"]'  # noqa: E731

        async def state():
            return await pg.evaluate("""() => ({ url: location.pathname, theme: localStorage.getItem('theme_pref'),
              sheets: document.querySelectorAll('[data-testid$="-sheet"]').length, toasts: document.querySelectorAll('[data-testid="toast"]').length })""")

        async def press_long(tid, ms=700):
            bb = await (await pg.wait_for_selector(sel(tid), timeout=20000)).bounding_box()
            await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
            await pg.mouse.down()
            await pg.wait_for_timeout(ms)
            await pg.mouse.up()
            await pg.wait_for_timeout(200)
            tip = await pg.query_selector(sel("name-tip"))
            return (await tip.inner_text()).strip() if tip else None

        async def check(tid, name, tap_ok, value=None, fade=True):
            """long-press: the name shows, nothing changes; then a tap: tap_ok(before, after) must hold."""
            before = await state()
            v0 = await value() if value else None
            said = await press_long(tid)
            mid = await state()
            v1 = await value() if value else None
            if fade:
                await pg.wait_for_timeout(1700)  # the pill fades by itself (≈ 1.5 s)
            gone = await pg.query_selector(sel("name-tip")) is None if fade else "n/a (a toast lives 2.6 s)"
            await pg.click(sel(tid))
            await pg.wait_for_timeout(1200)
            after = await state()
            v2 = await value() if value else None
            ok_tap = tap_ok(before, after, v1, v2)
            r = {"button": tid, "name": said, "expected": name, "long_press_changed_nothing": before == mid and v0 == v1, "pill_faded": gone, "tap_same_as_1_0_2": ok_tap}
            r["pass"] = said == name and r["long_press_changed_nothing"] and gone and ok_tap
            res.append(r)
            print(r)

        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector(sel("cover-surface"), timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector(sel("home-header"), timeout=60000)
        await pg.wait_for_timeout(2500)
        mark("tips_start")
        await check("home-settings-button", "Settings", lambda a, b, *_: b["url"] == "/settings")
        await pg.evaluate(GO, "/")
        await pg.wait_for_selector(sel("home-header"), timeout=30000)
        await pg.wait_for_timeout(1500)
        await check("home-theme-switch", "Night theme", lambda a, b, *_: a["theme"] != b["theme"])
        await pg.click(sel("home-theme-switch"))  # back to Day
        await pg.wait_for_timeout(1200)
        await check("centre-orb", "All reports", lambda a, b, *_: b["sheets"] > a["sheets"])
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(1000)
        # a real in-app open (Home → Money folder → FIN-1), so Back has somewhere to go, as on the phone
        await pg.evaluate(GO, "/")
        await pg.wait_for_selector(sel("home-header"), timeout=30000)
        await pg.wait_for_timeout(1500)
        await pg.click(sel("home-folder-money"))
        await pg.wait_for_timeout(1500)
        await pg.click(sel("home-card-fin-1"))
        await pg.wait_for_selector(sel("report-header-back-button"), timeout=30000)
        await pg.wait_for_timeout(2500)
        await check("report-header-back-button", "Back", lambda a, b, *_: b["url"] != a["url"])
        mark("tips_end")
        # the ✓ morph on a read-only success: apply a filter (local), then its chip's ✕ says its name
        await pg.evaluate(GO, "/report/fin-1")
        await pg.wait_for_selector(sel("report-header"), timeout=30000)
        await pg.click(sel("report-level-customer"))
        await pg.wait_for_timeout(2000)
        mark("check_start")
        chips = await pg.query_selector_all('[data-testid^="report-filter-"]')
        chip = [c for c in chips if (await c.get_attribute("data-testid")) not in ("report-filter-bar", "report-filter-reset")][0]
        await chip.click()
        await pg.wait_for_selector(sel("filter-sheet"), timeout=20000)
        await pg.wait_for_timeout(600)
        for i in (0, 1, 1, 0, 0):
            await pg.click(sel(f"filter-option-{i}"))
            await pg.wait_for_timeout(450)
        await pg.fill(sel("filter-search-input"), "an")
        await pg.wait_for_timeout(600)
        await check("filter-search-clear", "Clear search", lambda a, b, v1, v2: v1 == "an" and v2 == "",
                    value=lambda: pg.input_value(sel("filter-search-input")))
        mark("check_end")
        mark("done_start")
        await pg.click(sel("filter-done-button"))
        await pg.wait_for_timeout(250)
        morph = await pg.query_selector(sel("filter-done-button-done")) is not None
        await pg.wait_for_timeout(1500)
        closed = await pg.query_selector(sel("filter-sheet")) is None
        res.append({"button": "filter-done-button", "done_morph_seen": morph, "then_same_next_step_sheet_closed": closed, "pass": morph and closed})
        print(res[-1])
        mark("done_end")
        rm = await pg.query_selector('[data-testid$="-remove"]')
        if rm:
            rid = await rm.get_attribute("data-testid")
            label = (await pg.evaluate("t => document.querySelector(`[data-testid=\"${t}\"]`).parentElement.innerText", rid)).strip()
            await check(rid, f"Remove {label}", lambda a, b, v1, v2: v1 and not v2,
                        value=lambda: pg.evaluate("t => !!document.querySelector(`[data-testid=\"${t}\"]`)", rid))
        # the Cash-day stepper
        await pg.evaluate(GO, "/report/cash-day")
        await pg.wait_for_selector(sel("cashday-stepper"), timeout=30000)
        await pg.wait_for_timeout(2500)
        val = lambda: pg.inner_text(sel("cashday-stepper-value"))  # noqa: E731
        await check("cashday-stepper-minus", "Previous day", lambda a, b, v1, v2: v1 != v2, value=val)
        await check("cashday-stepper-plus", "Next day", lambda a, b, v1, v2: v1 != v2, value=val)
        # the toast ✕ (the app's own offline toast)
        await ctx.set_offline(True)
        await pg.click(sel("report-level-project")) if await pg.query_selector(sel("report-level-project")) else None
        await pg.wait_for_timeout(1500)
        if not await pg.query_selector(sel("toast")):
            await pg.evaluate(GO, "/report/fin-2")
            await pg.wait_for_timeout(2500)
        if await pg.query_selector(sel("toast")):
            await check("toast-close", "Close message", lambda a, b, *_: b["toasts"] < a["toasts"], fade=False)
        else:
            res.append({"button": "toast-close", "pass": None, "note": "no toast appeared offline in this run"})
        await ctx.set_offline(False)
        # bookings search ✕
        await pg.evaluate(GO, "/bookings")
        await pg.wait_for_selector(sel("bookings-search"), timeout=30000)
        await pg.fill(sel("bookings-search"), "ZZ")
        await pg.wait_for_timeout(1500)
        await check("bookings-search-clear", "Clear search", lambda a, b, v1, v2: v1 == "ZZ" and v2 == "",
                    value=lambda: pg.input_value(sel("bookings-search")))
        # ✓ morph on a booking document Open (a read-only file fetch)
        await pg.evaluate(GO, f"/bookings/{T5}")
        await pg.wait_for_selector(sel("booking-actions-button"), timeout=30000)
        await pg.wait_for_timeout(2500)
        op = await pg.query_selector('[data-testid^="booking-doc-"][data-testid$="-open"]')
        if op:
            oid = await op.get_attribute("data-testid")
            await op.scroll_into_view_if_needed()
            mark("doc_start")
            await op.click()
            seen = False
            for _ in range(40):
                if await pg.query_selector(sel(f"{oid}-done")):
                    seen = True
                    break
                await pg.wait_for_timeout(150)
            await pg.wait_for_timeout(1200)
            mark("doc_end")
            res.append({"button": oid, "done_morph_seen": seen, "pass": seen})
            print(res[-1])
        # the MOCKED write buttons in the controls demo (no network at all)
        await pg.evaluate(GO, "/lab-ui")
        await pg.wait_for_selector(sel("lab-ui"), timeout=30000)
        await pg.wait_for_timeout(1500)
        mark("demo_start")
        for tid in ("lab-ui-primary", "lab-ui-quiet"):
            await pg.click(sel(tid))
            seen = False
            for _ in range(30):
                if await pg.query_selector(sel(f"{tid}-done")):
                    seen = True
                    break
                await pg.wait_for_timeout(100)
            await pg.wait_for_timeout(1800)
            res.append({"button": tid, "mocked": True, "done_morph_seen": seen, "pass": seen})
            print(res[-1])
        for i in (1, 0, 1):
            await pg.click(sel(f"lab-ui-check-{i}"))
            await pg.wait_for_timeout(500)
        mark("demo_end")
        await ctx.close()
        await b.close()
    v = os.listdir("/tmp/ui7b/v")
    shutil.move(f"/tmp/ui7b/v/{v[0]}", "/tmp/ui7b/raw_tips.webm")
    os.rmdir("/tmp/ui7b/v")
    json.dump({"results": res, "marks": marks}, open(f"{OUT}/tips.json", "w"), indent=1)
    print("PASS", sum(1 for r in res if r.get("pass")), "/", len(res))


asyncio.run(main())
