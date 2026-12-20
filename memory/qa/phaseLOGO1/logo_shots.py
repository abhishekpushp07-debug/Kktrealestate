"""LOGO1 lab: every logo slot x width x theme; reports the logo box, overflow vs its slot, overlaps. usage: BASE OUT CUST"""

import asyncio
import subprocess
import json
import sys

from playwright.async_api import async_playwright

BASE, OUT, CUST = sys.argv[1], sys.argv[2], sys.argv[3]
WIDTHS = [360, 390, 768, 1280, 1440]
SLOTS = [
    ("login", "/login", '[data-testid="login-monogram"]', False),
    ("signup", "/signup", '[data-testid="signup-logo"]', False),
    ("owner-reset", "/owner-reset", '[data-testid="owner-reset-logo"]', False),
    ("sidebar", "/", '[data-testid="sidebar-monogram"]', True),
    ("sidebar-collapsed", "/", '[data-testid="sidebar-monogram"]', True),
    ("member-card", f"/customers/{CUST}", '[data-testid="member-card-front"] .mlogo', True),
    ("member-card-back", f"/customers/{CUST}", '[data-testid="member-card-back"] .co img', True),
]
MEASURE = """(sel) => {
  const e = [...document.querySelectorAll(sel)].find(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0; }); if (!e) return null;
  const r = e.getBoundingClientRect(); const p = e.parentElement.getBoundingClientRect();
  const sib = [...e.parentElement.children].filter(x => x !== e && x.getBoundingClientRect().width > 0).map(x => x.getBoundingClientRect());
  const hit = sib.filter(s => r.left < s.right - 1 && s.left < r.right - 1 && r.top < s.bottom - 1 && s.top < r.bottom - 1).length;
  return { w: Math.round(r.width), h: Math.round(r.height), out: r.left < p.left - 1 || r.right > p.right + 1,
           overlaps: hit, natural: e.naturalWidth, src: (e.currentSrc || e.src || '').split('/').pop(),
           hscroll: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 };
}"""


async def main():
    res = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for theme in ("day", "night"):
            subprocess.run(["mongosh", "--port", "27161", "--quiet", "--eval", f'db.getSiblingDB("logolab").users.updateOne({{email:"admin@kkt.in"}},{{$set:{{ui_theme:"{theme}"}}}})'], check=True, capture_output=True)
            for w in WIDTHS:
                ctx = await b.new_context(viewport={"width": w, "height": 860})
                await ctx.add_init_script(f"localStorage.setItem('kkt:theme','{theme}')")
                pg = await ctx.new_page()
                authed = False
                for name, path, sel, auth in SLOTS:
                    if auth and not authed:
                        await pg.goto(BASE + "/login", wait_until="domcontentloaded")
                        await pg.fill('[data-testid="login-email-input"]', "admin@kkt.in")
                        await pg.fill('[data-testid="login-password-input"]', "Kkt@12345")
                        await pg.click('[data-testid="login-submit-button"]')
                        await pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
                        authed = True
                    if authed:
                        await pg.evaluate("(p) => { window.history.pushState({}, '', p); window.dispatchEvent(new PopStateEvent('popstate')); }", path)
                    else:
                        await pg.goto(BASE + path, wait_until="domcontentloaded")
                    if name.startswith("sidebar") and w < 768:
                        if name == "sidebar-collapsed":
                            continue
                        try:
                            await pg.locator('[data-testid="mobile-menu"]').first.click(timeout=12000)
                        except Exception as e:
                            res.append({"slot": name, "w": w, "theme": theme, "error": "menu " + str(e)[:60]})
                            continue
                    if name == "sidebar-collapsed":
                        try:
                            await pg.locator('[data-testid="sidebar-toggle"]').first.click(timeout=12000)
                        except Exception as e:
                            res.append({"slot": name, "w": w, "theme": theme, "error": "toggle " + str(e)[:60], "url": pg.url})
                            continue
                    if name.startswith("member-card"):
                        for _ in range(8):
                            await pg.mouse.wheel(0, 900)
                            await pg.wait_for_timeout(250)
                    try:
                        await pg.wait_for_function("(sel) => { const e = [...document.querySelectorAll(sel)].find(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0; }); return e && e.complete && e.naturalWidth > 0; }", arg=sel, timeout=35000 if name.startswith("member") else 15000)
                    except Exception as e:
                        res.append({"slot": name, "w": w, "theme": theme, "error": str(e)[:80]})
                        continue
                    await pg.evaluate("(sel) => [...document.querySelectorAll(sel)].find(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0; }).scrollIntoView({block: 'center'})", sel)
                    th = await pg.evaluate("document.documentElement.dataset.theme")
                    m = await pg.evaluate(MEASURE, sel)
                    m.update(slot=name, w_vp=w, theme=theme, actual_theme=th)
                    res.append(m)
                    box = await pg.evaluate("(sel) => { const r = [...document.querySelectorAll(sel)].find(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.height > 0; }).getBoundingClientRect(); return {x: r.x, y: r.y, width: r.width, height: r.height}; }", sel)
                    clip = {"x": max(0, box["x"] - 24), "y": max(0, box["y"] - 24), "width": min(w - max(0, box["x"] - 24), box["width"] + 280), "height": box["height"] + 48}
                    await pg.screenshot(path=f"{OUT}/{name}_{theme}_{w}.jpg", type="jpeg", quality=60, clip=clip)
                    if w in (390, 1440):
                        await pg.screenshot(path=f"{OUT}/full_{name}_{theme}_{w}.jpg", type="jpeg", quality=40)
                await ctx.close()
        await b.close()
    json.dump(res, open(f"{OUT}/measure.json", "w"), indent=1)
    bad = [r for r in res if r.get("error") or r.get("out") or r.get("overlaps") or r.get("hscroll") or r.get("actual_theme") not in (None, r["theme"])]
    print("checks", len(res), "issues", len(bad))
    for r in bad:
        print(json.dumps(r))


asyncio.run(main())
