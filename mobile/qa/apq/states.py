"""AP-Q3 states (Q-1679, JRN-1117): every screen with its reads forced — slow (3 s: the loading state must show),
offline (the network cut after unlock), error (every owner-app read answers 500), empty (every list read answers an
empty page). Read-only (answers are changed in the browser; nothing is sent). Per view: the screen's words, a
plain-English state found, a raw code / "undefined" / "[object" found, a loading state stuck after 12 s.
  python states.py [mode…] → qa/apq/states.json"""
import asyncio
import json
import re
import sys

sys.path.insert(0, "/app/mobile/qa/apq")
sys.path.insert(0, "/app/mobile/qa/aplc")
from drive import inside  # noqa: E402
from sweep import BID, FLAT, PID, T5, T6  # noqa: E402

VIEWS = [("home", "/home"), ("report_fin1", "/report/fin-1"), ("sales_projects", "/sales"), ("sales_towers", f"/sales/{PID}"),
         ("sales_grid", f"/sales/tower/{BID}"), ("book", f"/book/{FLAT}"), ("bookings", "/bookings"), ("booking_detail", f"/bookings/{T5}"),
         ("pay", f"/pay/{T5}"), ("cheques", "/cheques"), ("downloads", "/downloads"), ("life_transfer", f"/life/{T6}?k=transfer"),
         ("life_cancel", f"/life/{T6}?k=cancel"), ("life_refund", f"/life/{T6}?k=pay_refund"), ("settings", "/settings"), ("universal", "/universal")]
RAW = re.compile(r"\b[A-Z][A-Z0-9]+_[A-Z0-9_]{2,}\b|\bstatus (4|5)\d\d\b|Error:|undefined|\[object|NaN|Traceback|Internal Server")
SAID = re.compile(r"offline|connection|reach|couldn.?t|could not|try again|busy|nothing|no \w+ (yet|found|here)|empty|none|not available|"
                  r"loading|reading|waiting|updating|no [a-z ]+\.|isn.?t|not (open|found)|went wrong|later", re.I)
LISTS = re.compile(r"/sales/(bookings|projects|towers/[^/]+/grid|payments|cheques|waivers|documents/register|bank-accounts|payment-modes|customers)"
                   r"|/bookings/[^/?]+/(refunds|ledger|plan-timeline)|/reports/")


PURE = re.compile(r"^/sales/(bookings|projects|payments/cheques-in-hand|cheques|waivers|documents/register|bank-accounts|payment-modes|customers)(\?|$)"
                  r"|^/sales/projects/[^/]+/towers|^/sales/bookings/[^/]+/(refunds|ledger|plan-timeline)")


def empty_of(url, body):
    if isinstance(body, dict):
        for k in ("items", "rows", "floors", "towers", "cheques", "payments", "events"):
            if isinstance(body.get(k), list):
                body[k] = []
        for k in ("next_cursor", "next_floor_cursor"):
            if k in body:
                body[k] = None
    return body


async def run_mode(mode, res):
    async with inside("owner", width=390, height=800) as pg:
        ctx = pg.context

        async def handler(route):
            url = route.request.url
            if any(x in url for x in ("/lock-state", "/unlock", "/me", "/catalog")) and mode != "offline":
                return await route.continue_()
            if mode == "slow":
                await asyncio.sleep(3)
                return await route.continue_()
            if mode == "error":
                return await route.fulfill(status=500, json={"detail": "boom", "code": "INTERNAL"})
            path = url.split("/owner-app/v1", 1)[1]
            if mode == "empty" and route.request.method == "GET" and PURE.search(path):
                return await route.fulfill(status=200, json={"items": [], "rows": [], "next_cursor": None})
            if mode == "empty" and LISTS.search(url) and route.request.method == "GET" and "/grid" in url:
                r = await route.fetch()
                try:
                    body = await r.json()
                except Exception:  # noqa: BLE001
                    return await route.fulfill(response=r)
                return await route.fulfill(response=r, json=empty_of(url, body))
            return await route.continue_()

        await pg.wait_for_timeout(1500)
        if mode == "offline":
            await ctx.set_offline(True)
        else:
            await pg.route(re.compile(r"/api/owner-app/v1/"), handler)
        for view, path in VIEWS:
            try:
                await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
                if mode == "slow":
                    await pg.wait_for_timeout(700)
                    early = await pg.evaluate("() => [...document.querySelectorAll('[data-testid]')].some(e => /loading|skeleton|dots/i.test(e.getAttribute('data-testid')) && e.getBoundingClientRect().height > 0)")
                    early_text = await pg.evaluate("() => document.body.innerText")
                await pg.wait_for_timeout(12000 if mode == "slow" else 5000)
                txt = await pg.evaluate("() => document.body.innerText")
                stuck = await pg.evaluate("() => [...document.querySelectorAll('[data-testid]')].filter(e => /loading|skeleton/i.test(e.getAttribute('data-testid')) && e.getBoundingClientRect().height > 0).map(e => e.getAttribute('data-testid')).slice(0, 4)")
                await pg.screenshot(path=f"/app/mobile/qa/apq/states_{mode}_{view}.jpeg", type="jpeg", quality=35)
                row = {"words": len(txt), "said": (SAID.search(txt) or [None])[0], "raw": RAW.findall(txt)[:3], "stuck": stuck}
                if mode == "slow":
                    row["loading_shown"] = early or bool(SAID.search(early_text or ""))
                res[f"{mode}/{view}"] = row
            except Exception as e:  # noqa: BLE001
                res[f"{mode}/{view}"] = {"error": str(e).splitlines()[0][:160]}  # first line only (the call log carries headers)


async def main(modes):
    try:
        res = json.load(open("/app/mobile/qa/apq/states.json"))
    except FileNotFoundError:
        res = {}
    for m in modes:
        await run_mode(m, res)
    json.dump(res, open("/app/mobile/qa/apq/states.json", "w"), indent=1)
    for k, v in res.items():
        if k.split("/")[0] in modes and ("error" in v or v.get("raw") or v.get("stuck") or not v.get("said") or v.get("loading_shown") is False):
            print(k, v)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["slow", "offline", "error", "empty"]))
