"""AP-UI7 screens (read-only, Owner): screenshots + every visible text's box/colour/cut flag.
  W=390 python3 shots.py <outdir> <light|dark>
→ <outdir>/<scheme>_<W>/<NN_name>.jpg + .texts.json ([x, y, w, h, color, px, weight, text, cut]).
"cut" = the text is ellipsised/line-clamped AND its content overflows its box (it really ends in "…").
Nothing is submitted: folders/sheets are opened and closed, the payment form stays empty.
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


async def go(pg, path, tid):
    await pg.evaluate("p => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
    await pg.wait_for_selector(f'[data-testid="{tid}"]', timeout=40000)


async def snap(pg, name, settle=2200):
    await pg.wait_for_timeout(settle)
    json.dump(await pg.evaluate(TEXTS), open(f"{D}/{name}.texts.json", "w"))
    await pg.screenshot(path=f"{D}/{name}.jpg", type="jpeg", quality=80)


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
        steps = [
            ("02_home", None, None, 4000),
            ("03_home_lower", "wheel", None, 1500),
            ("04_folder_money", "click", "home-folder-money", 2200),
            ("05_report_fin1", "/report/fin-1", "report-header", 3500),
            ("06_report_by_project", "click", "report-level-project", 3000),
            ("07_universal", "/universal", "universal-screen", 2500),
            ("08_sales_grid", f"/sales/tower/{BID}", "sales-grid-screen", 3000),
            ("09_flat_card", "click", "sales-grid-flat-C-1102", 2200),
            ("10_bookings", "/bookings", "bookings-screen", 3000),
            ("11_booking_detail", f"/bookings/{T5}", "booking-actions-button", 3000),
            ("12_actions_sheet", f"/bookings/{T6}", "booking-actions-button", 1500),
            ("13_payment_form", f"/pay/{T5}", "pay-screen", 3000),
            ("14_settings", "/settings", "settings-header", 2500),
        ]
        for name, how, tid, settle in steps:
            try:
                if how == "wheel":
                    await pg.mouse.move(W / 2, 600)
                    await pg.mouse.wheel(0, 700)
                elif how == "click":
                    await pg.click(f'[data-testid="{tid}"]')
                elif how:
                    await go(pg, how, tid)
                if name == "12_actions_sheet":
                    await pg.wait_for_timeout(1500)
                    await pg.click('[data-testid="booking-actions-button"]')
                await snap(pg, name, settle)
                if name in ("03_home_lower",):
                    await pg.mouse.wheel(0, -2000)
                if name in ("04_folder_money", "09_flat_card", "12_actions_sheet"):
                    await pg.keyboard.press("Escape")
                    await pg.wait_for_timeout(900)
            except Exception as e:  # noqa: BLE001
                missed.append([name, str(e)[:120]])
        await b.close()
    print(D, "missed", missed)


asyncio.run(main())
