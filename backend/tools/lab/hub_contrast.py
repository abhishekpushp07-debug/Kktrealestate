"""A3-r1 contrast proof (lab): for each Powerful hub card text (headline figure, caption, sub), compare its computed
colour with the card background behind it (text hidden, 90th-percentile lightest pixel = worst case). Usage:
python tools/lab/hub_contrast.py BASE SECTION [SECTION…]"""

import asyncio
import io
import os
import sys

from PIL import Image
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip("/")


def lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={"width": 1440, "height": 900})
        await pg.goto(BASE + "/login")
        await pg.fill("input[type=email]", "admin@kkt.in")
        await pg.fill("input[type=password]", os.environ["DEMO_PASSWORD"])
        await pg.keyboard.press("Enter")
        await pg.wait_for_url(lambda u: "/login" not in u, timeout=60000)
        worst = {}
        for theme in ("day", "night"):
            for sec in sys.argv[2:]:
                await pg.goto(f"{BASE}/reports/powerful?s={sec}")
                await pg.wait_for_selector("[data-testid^=pw-hub-fig-]", timeout=30000)
                await pg.evaluate(f"() => document.documentElement.setAttribute('data-theme', '{theme}')")
                await pg.wait_for_timeout(1500)
                for sel in (".rc-fig", ".rc-cap", ".rc-sub", ".rc-h:not(.rc-fig)"):
                    for el in await pg.query_selector_all(f"[data-testid^=pw-hub-] {sel}"):
                        await el.scroll_into_view_if_needed()
                        box = await el.bounding_box()
                        if not box or box["width"] < 4:
                            continue
                        col = await el.evaluate("e => getComputedStyle(e).color")
                        rgb = [int(float(x)) for x in col[col.index("(") + 1 : col.index(")")].split(",")[:3]]
                        await el.evaluate("e => e.style.visibility = 'hidden'")
                        png = await pg.screenshot(clip=box)
                        await el.evaluate("e => e.style.visibility = ''")
                        px = sorted(Image.open(io.BytesIO(png)).convert("RGB").getdata(), key=lum)
                        bg = px[int(0.9 * (len(px) - 1))]  # worst case for light text: a light patch
                        r = ratio(rgb, bg)
                        k = (theme, sec, sel)
                        worst[k] = min(worst.get(k, 99), r)
        for k, v in sorted(worst.items()):
            print(f"{k[0]:5} {k[1]:4} {k[2]:22} worst {v:.2f}:1 {'OK' if v >= 4.5 else 'LOW'}")
        await br.close()


asyncio.run(main())
