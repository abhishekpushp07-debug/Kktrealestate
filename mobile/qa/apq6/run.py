"""AP-Q6 proof (Owner, 390×844 @2x, Day + Night). Read-only: every request is a GET.
MOCKED: the cash-day answer is replaced by a 422 BAD_FILTER range message → the new words; a FIN-1 answer by a
  422 BAD_FILTER about something else → today's words and Reset.
LIVE (preview server 12.2.6): Cash day book with a real 120-day From/To picked in the date filter → the server's
  BAD_FILTER → the new words → "Reset dates" loads the book again; then a lone To = yesterday → loads (BADF1).
→ qa/apq6/<scheme>_<step>.jpg + .texts.json (cut flag) + results.json"""
import asyncio
import datetime as dt
import json
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
sys.path.insert(0, "/app/mobile/qa/apui7b")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

OUT = "/app/mobile/qa/apq6"
NEW = "Choose dates up to 92 days apart, From before To."
OLD = "Some filters no longer exist — reset?"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"
TEXTS = open("/app/mobile/qa/apui7b/shots.py").read().split('TEXTS = r"""')[1].split('"""')[0]
RANGE = {"detail": "Range must be ascending and at most 92 days", "code": "BAD_FILTER",
         "error": {"code": "BAD_FILTER", "message": "Range must be ascending and at most 92 days", "details": []}}
OTHER = {"detail": "Unknown project", "code": "BAD_FILTER", "error": {"code": "BAD_FILTER", "message": "Unknown project", "details": []}}
res = []


async def main():
    _, heads, _ = kit.web("GET", "/powerful/headlines")  # the server's business date
    as_of = dt.date.fromisoformat(heads["as_of"])
    yday = as_of - dt.timedelta(days=1)
    frm = yday - dt.timedelta(days=120)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for scheme in ("light", "dark"):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, color_scheme=scheme)
            await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', {json.dumps(json.dumps(scheme))});")
            pg = await ctx.new_page()
            seen = []
            pg.on("response", lambda r: seen.append((r.status, r.url)) if "/reports/cash-day" in r.url else None)
            await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
            await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
            await pg.wait_for_timeout(800)
            await hold_open(pg)
            await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
            await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)

            async def shot(step, want, button):
                el = await pg.wait_for_selector('[data-testid="report-problem-bad-filter"]', timeout=30000)
                await el.scroll_into_view_if_needed()
                await pg.wait_for_timeout(900)
                txt = (await el.inner_text()).split("\n")
                btn = await pg.inner_text('[data-testid="report-problem-reset-button"]')
                json.dump(await pg.evaluate(TEXTS), open(f"{OUT}/{scheme}_{step}.texts.json", "w"))
                await pg.screenshot(path=f"{OUT}/{scheme}_{step}.jpg", type="jpeg", quality=80)
                r = {"scheme": scheme, "step": step, "text": txt[0], "button": btn.strip(), "pass": txt[0] == want and btn.strip() == button}
                res.append(r)
                print(r)

            # 1 MOCKED range answer on Cash day book
            await pg.route("**/reports/cash-day?*", lambda route: route.fulfill(status=422, content_type="application/json", body=json.dumps(RANGE)))
            await pg.evaluate(GO, "/report/cash-day")
            await shot("mock_range", NEW, "Reset dates")
            await pg.unroute("**/reports/cash-day?*")
            # 2 MOCKED other BAD_FILTER on FIN-1: today's words and action
            await pg.route("**/reports/fin-1?*", lambda route: route.fulfill(status=422, content_type="application/json", body=json.dumps(OTHER)))
            await pg.evaluate(GO, "/report/fin-1")
            await shot("mock_other", OLD, "Reset")
            await pg.unroute("**/reports/fin-1?*")
            # 3 LIVE: a real 120-day range picked in the date filter (the browser's date input under "Calendar")
            await pg.evaluate(GO, "/report/cash-day")
            await pg.wait_for_selector('[data-testid="cashday-stepper"]', timeout=40000)
            await pg.wait_for_timeout(2500)
            for d, v in (("date_from", frm), ("date_to", yday)):
                await pg.click(f'[data-testid="report-date-{d}"]')
                await pg.wait_for_selector(f'[data-testid="report-date-{d}-wheel"]', timeout=20000)
                await pg.fill(f'[data-testid="report-date-{d}-wheel"] input[type="date"]', v.isoformat())
                await pg.wait_for_timeout(2500)
            await shot("live_120_days", NEW, "Reset dates")
            live = [s for s in seen if f"date_from={frm}" in s[1] and f"date_to={yday}" in s[1]]
            res.append({"scheme": scheme, "step": "live_120_days_request", "server": live[-1:] , "pass": bool(live) and live[-1][0] == 422})
            print(res[-1])
            await pg.click('[data-testid="report-problem-reset-button"]')
            await pg.wait_for_timeout(3000)
            ok = await pg.query_selector('[data-testid^="report-problem-"]') is None
            res.append({"scheme": scheme, "step": "reset_dates_loads", "pass": ok})
            # 4 LIVE: lone To = yesterday → loads (BADF1)
            seen.clear()
            await pg.click('[data-testid="report-date-date_to"]')
            await pg.wait_for_selector('[data-testid="report-date-date_to-wheel"]', timeout=20000)
            await pg.fill('[data-testid="report-date-date_to-wheel"] input[type="date"]', yday.isoformat())
            await pg.wait_for_timeout(3500)
            lone = [s for s in seen if f"date_to={yday}" in s[1] and "date_from" not in s[1]]
            problem = await pg.query_selector('[data-testid^="report-problem-"]')
            await pg.screenshot(path=f"{OUT}/{scheme}_live_lone_to.jpg", type="jpeg", quality=80)
            res.append({"scheme": scheme, "step": "live_lone_to_yesterday", "server": lone[-1:], "pass": bool(lone) and lone[-1][0] == 200 and problem is None})
            print(res[-1])
            await ctx.close()
        await b.close()
    json.dump({"as_of": as_of.isoformat(), "range": [frm.isoformat(), yday.isoformat()], "results": res, "pass": all(r["pass"] for r in res)}, open(f"{OUT}/results.json", "w"), indent=1)
    print("PASS" if all(r["pass"] for r in res) else "FAIL", sum(r["pass"] for r in res), "/", len(res))


asyncio.run(main())
