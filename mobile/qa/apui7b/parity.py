"""AP-UI7b figure parity (read-only, Owner, Day 390): the figures the APP SHOWS on Home, on FIN-1 and on one booking
are compared with what the WEBSITE's own endpoints answer for the same account (the website renders these):
  Home cards/folders  ↔ GET  /api/powerful/headlines          (the website's report hub headlines)
  FIN-1 totals tiles  ↔ POST /api/powerful/fin/FIN-1 {}       (the website's Money Position report; a read query)
  booking T5          ↔ GET  /api/bookings/{id}               (the website's booking page)
Money shown in full must be equal to the paisa-rupee; a short "₹x.xx Cr / L" must equal the website value rounded the
same way. → qa/apui7b/parity.json"""
import asyncio
import json
import re
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

T5 = "ca638587-71f5-418e-8001-395935a4ca5d"
GO = "p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }"


def parse(s):
    """app text → (value in paise | count | percent, unit) ; None when no figure."""
    s = s.replace("\u2212", "-")
    m = re.search(r"(-?)₹\s?([\d,]+(?:\.\d+)?)\s?(Cr|L)?", s)
    if m:
        v = float(m.group(2).replace(",", "")) * (1e7 if m.group(3) == "Cr" else 1e5 if m.group(3) == "L" else 1)
        return (-1 if m.group(1) else 1) * v * 100, m.group(3) or "full"
    m = re.search(r"(-?[\d,]+(?:\.\d+)?)\s?%", s)
    if m:
        return float(m.group(1).replace(",", "")), "pct"
    m = re.search(r"^-?[\d,]+$", s.strip())
    return (float(s.strip().replace(",", "")), "count") if m else None


def same(app, web):
    v, unit = app
    if unit == "full":
        return abs(v - web) < 100  # the app shows whole rupees (≤ ₹1 rounding of the paise)
    if unit in ("Cr", "L"):
        step = 1e7 if unit == "Cr" else 1e5
        return round(abs(web) / 100 / step, 2) == round(abs(v) / 100 / step, 2)
    return abs(v - web) < 0.51


def find(d, key):
    if isinstance(d, dict):
        if key in d and not isinstance(d[key], (dict, list)):
            return d[key]
        for x in d.values():
            r = find(x, key)
            if r is not None:
                return r
    elif isinstance(d, list):
        for x in d:
            r = find(x, key)
            if r is not None:
                return r
    return None


async def main():
    _, heads, _ = kit.web("GET", "/powerful/headlines")
    _, fin, _ = kit.web("POST", "/powerful/fin/FIN-1", {"filters": {}})
    _, bk, _ = kit.web("GET", f"/bookings/{T5}")
    rows = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light")
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});localStorage.setItem('theme_pref', '\"light\"');")
        pg = await ctx.new_page()
        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await pg.wait_for_timeout(800)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        await pg.wait_for_timeout(4000)
        folders = await pg.eval_on_selector_all('[data-testid^="home-folder-"][data-testid$="-orb"]', "els => els.map(e => e.dataset.testid.slice(12, -4))")
        cards = {}
        for f in folders:
            await pg.click(f'[data-testid="home-folder-{f}"]')
            await pg.wait_for_timeout(2500)
            for tid, txt in await pg.eval_on_selector_all('[data-testid^="home-card-"][data-testid$="-figure"]', "els => els.map(e => [e.dataset.testid, e.innerText])"):
                cards[tid[10:-7].upper()] = txt
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(900)
        for code, txt in cards.items():
            w = (heads.get("cards") or {}).get(code)
            a = parse(txt)
            if w is None or a is None or w.get("value") is None:
                rows.append({"where": "home", "code": code, "app": txt, "web": w, "result": "not comparable (no figure)"})
                continue
            web = w["value"] if w.get("kind") == "money" else w["value"]
            rows.append({"where": "home", "code": code, "app": txt, "web": w["value"], "kind": w.get("kind"), "result": "same" if same(a, web) else "DIFF"})
        await pg.evaluate(GO, "/report/fin-1")
        await pg.wait_for_selector('[data-testid="report-totals"]', timeout=40000)
        await pg.wait_for_timeout(3500)
        tiles = await pg.eval_on_selector_all('[data-testid^="report-total-"][data-testid$="-value"]', "els => els.map(e => [e.dataset.testid, e.innerText])")
        for tid, txt in tiles:
            key = tid[13:-6]
            web = (fin.get("totals") or {}).get(key)
            a = parse(txt)
            rows.append({"where": "FIN-1", "code": key, "app": txt, "web": web, "result": "not comparable" if web is None or a is None else ("same" if same(a, web) else "DIFF")})
        await pg.evaluate(GO, f"/bookings/{T5}")
        await pg.wait_for_selector('[data-testid="booking-money"]', timeout=40000)
        await pg.wait_for_timeout(2500)
        for tid, key in [("booking-total-deal", "total_deal_value_paise"), ("booking-total-agreement", "total_agreement_value_paise"), ("booking-total-p5", "total_p5_paise"),
                         ("booking-money-agreement", "agreement_value_paise"), ("booking-money-billed", "total_bill_raised_paise"), ("booking-money-received", "total_received_paise")]:
            el = await pg.query_selector(f'[data-testid="{tid}"]')
            if not el:
                rows.append({"where": "booking", "code": tid, "result": "not on screen"})
                continue
            txt = (await el.inner_text()).split("\n")[-1]
            web = find(bk, key)
            a = parse(txt)
            rows.append({"where": "booking", "code": tid, "app": txt, "web": web, "result": "not comparable" if web is None or a is None else ("same" if same(a, web) else "DIFF")})
        await b.close()
    out = {"compared": sum(1 for r in rows if r["result"] in ("same", "DIFF")), "diffs": sum(1 for r in rows if r["result"] == "DIFF"), "rows": rows}
    json.dump(out, open("/app/mobile/qa/apui7b/parity.json", "w"), indent=1, ensure_ascii=False)
    print("compared", out["compared"], "diffs", out["diffs"])
    for r in rows:
        if r["result"] != "same":
            print(r)


asyncio.run(main())
