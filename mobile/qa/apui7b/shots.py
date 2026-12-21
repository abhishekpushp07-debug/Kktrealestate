"""AP-UI7b screens (read-only, Owner): screenshots + every visible text's box/colour/cut flag, now at EVERY
scroll stop down to the end of each long screen (the main vertical scroller is stepped by 80 % of its height until
it stops moving, ≤ 14 stops).
  W=390 python3 shots.py <outdir> <light|dark>
→ <outdir>/<scheme>_<W>/<NN_name>[_sK].jpg + .texts.json ([x, y, w, h, color, px, weight, text, cut]).
"cut" = the text is ellipsised/line-clamped AND its content overflows its box (it really ends in "…").
Nothing is submitted: sheets are opened and cancelled, the payment form stays empty, a typed search is only a GET.
"""
import asyncio
import json
import os
import sys

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402
from drive import hold_open  # noqa: E402

OUT, SCHEME, W = sys.argv[1], sys.argv[2], int(os.environ.get("W", "390"))
SCROLL = os.environ.get("SCROLL", "1") == "1"
D = f"{OUT}/{SCHEME}_{W}"
T5, T6, BID = "ca638587-71f5-418e-8001-395935a4ca5d", "3e1bc971-18de-4c81-b4e1-51a2ce8b71e2", "21dca443-0913-4d8f-923f-c23959081b49"
TEXTS = r"""() => { const out = [], seen = new Set(), w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const t = w.currentNode.nodeValue.trim(), el = w.currentNode.parentElement; if (!t || !el || seen.has(el)) continue; seen.add(el);
    const r = el.getBoundingClientRect(), s = getComputedStyle(el); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight || s.visibility === 'hidden') continue;
    let o = 1; for (let p = el; p; p = p.parentElement) o *= +getComputedStyle(p).opacity; if (o < 0.5 || el.closest('[aria-hidden="true"]')) continue;
    const cx = Math.min(innerWidth - 1, Math.max(0, r.x + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.y + r.height / 2));
    const top = document.elementFromPoint(cx, cy); if (!top || !(el.contains(top) || top.contains(el))) continue;
    const clamp = s.textOverflow === 'ellipsis' || (s.webkitLineClamp && s.webkitLineClamp !== 'none');
    const cut = !!clamp && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1);
    out.push([r.x, r.y, r.width, r.height, s.color, parseFloat(s.fontSize), +s.fontWeight || 400, t.slice(0, 40), cut]); }
  return out; }"""
# the biggest visible vertical scroller (the screen's list); its scrollTop after a step (-1 = none)
STEP = r"""(k) => { const els = [...document.querySelectorAll('div')].filter(e => { const s = getComputedStyle(e), r = e.getBoundingClientRect();
    return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 24 && r.height > 240 && r.width > 200 && r.top < innerHeight && r.bottom > 0; });
  if (!els.length) return -1; els.sort((a, b) => b.clientHeight * b.clientWidth - a.clientHeight * a.clientWidth);
  const e = els[0], before = e.scrollTop; e.scrollTop = before + e.clientHeight * k; return e.scrollTop === before ? -1 : e.scrollTop; }"""


async def go(pg, path, tid):
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{tid}"]', timeout=40000)


async def snap(pg, name, settle=2200, scroll=False):
    await pg.wait_for_timeout(settle)
    json.dump(await pg.evaluate(TEXTS), open(f"{D}/{name}.texts.json", "w"))
    await pg.screenshot(path=f"{D}/{name}.jpg", type="jpeg", quality=80)
    if not (scroll and SCROLL):
        return
    for k in range(1, 15):
        if await pg.evaluate(STEP, 0.8) < 0:
            break
        await pg.wait_for_timeout(900)
        json.dump(await pg.evaluate(TEXTS), open(f"{D}/{name}_s{k}.texts.json", "w"))
        await pg.screenshot(path=f"{D}/{name}_s{k}.jpg", type="jpeg", quality=70)
    await pg.evaluate(STEP, -100)  # back to the top


async def main():
    os.makedirs(D, exist_ok=True)
    missed = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": W, "height": 844}, device_scale_factor=2 if W == 390 else 1, color_scheme=SCHEME)
        await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});"
                                  f"localStorage.setItem('theme_pref', {json.dumps(json.dumps(SCHEME))});")
        pg = await ctx.new_page()
        await pg.goto("http://localhost:3001/", wait_until="domcontentloaded", timeout=90000)
        await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
        await snap(pg, "01_cover", 3000)
        await hold_open(pg)
        await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
        await pg.wait_for_selector('[data-testid="home-header"]', timeout=60000)
        # name, how, testID, settle, scroll to the end
        steps = [
            ("02_home", None, None, 4000, True),
            ("04_folder_money", "click", "home-folder-money", 2200, False),
            ("05_report_fin1", "/report/fin-1", "report-header", 3500, True),
            ("06_report_by_customer", "click", "report-level-customer", 3500, True),
            ("06b_filter_sheet", "filter", None, 1800, False),
            ("06c_cash_day", "/report/cash-day", "cashday-stepper", 3500, True),
            ("07_universal", "/universal", "universal-screen", 2500, True),
            ("07b_sales_projects", "/sales", "sales-projects-screen", 2500, True),
            ("08_sales_grid", f"/sales/tower/{BID}", "sales-grid-screen", 3000, True),
            ("09_flat_card", "click", "sales-grid-flat-C-1102", 2200, False),
            ("10_bookings", "/bookings", "bookings-screen", 3000, True),
            ("10b_bookings_search", "search", None, 2500, False),
            ("11_booking_detail", f"/bookings/{T5}", "booking-actions-button", 3000, True),
            ("12_actions_sheet", f"/bookings/{T6}", "booking-actions-button", 1500, False),
            ("13_payment_form", f"/pay/{T5}", "pay-screen", 3000, True),
            ("14_settings", "/settings", "settings-header", 2500, True),
            ("15_downloads", "/downloads", "downloads-screen", 2500, True),
            ("16_cheques", "/cheques", "cheques-screen", 2500, True),
            ("17_controls_demo", "/lab-ui", "lab-ui", 2000, True),
        ]
        for name, how, tid, settle, scroll in steps:
            try:
                if how == "click":
                    await pg.click(f'[data-testid="{tid}"]')
                elif how == "filter":  # the first filter picker of the report: search + glass checkboxes
                    await pg.click('[data-testid="report-level-customer"]')
                    await pg.wait_for_timeout(1200)
                    chips = await pg.query_selector_all('[data-testid^="report-filter-"]')
                    chip = [c for c in chips if (await c.get_attribute("data-testid")) not in ("report-filter-bar", "report-filter-reset")][0]
                    await chip.click()
                    await pg.wait_for_selector('[data-testid="filter-sheet"]', timeout=20000)
                    await pg.click('[data-testid="filter-option-0"]')
                    await pg.fill('[data-testid="filter-search-input"]', "a")
                elif how == "search":
                    await pg.fill('[data-testid="bookings-search"]', "ZZ")
                elif how:
                    await go(pg, how, tid)
                if name == "12_actions_sheet":
                    await pg.wait_for_timeout(1500)
                    await pg.click('[data-testid="booking-actions-button"]')
                await snap(pg, name, settle, scroll)
                if name == "06b_filter_sheet":
                    await pg.click('[data-testid="filter-cancel-button"]')  # Cancel: nothing applied
                    await pg.wait_for_timeout(900)
                if name in ("04_folder_money", "09_flat_card", "12_actions_sheet"):
                    await pg.keyboard.press("Escape")
                    await pg.wait_for_timeout(900)
            except Exception as e:  # noqa: BLE001
                missed.append([name, str(e)[:120]])
        await b.close()
    print(D, "missed", missed)


asyncio.run(main())
