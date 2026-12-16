"""Phase A gallery v2: desktop + 390 px screenshots of the before/after panel, every FIN-1 tab and one tab of each other report."""

import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/")
OUT = sys.argv[2] if len(sys.argv) > 2 else "/root/kkt_qa_archive/phase-a/shots_v3"
PAGE = sys.argv[3] if len(sys.argv) > 3 else "index.html"
SHOTS = (
    [("start", "before-after", "after")]
    + [(f"FIN-1/{t}", "mock-FIN-1", None) for t in ("bytower",)]
    + [
        ("FIN-1/table", "mock-FIN-1", None),
        ("INV-1/board", "mock-INV-1", None),
        ("PRJ-2/overview", "mock-PRJ-2", None),
        ("CUS-1/directory", "mock-CUS-1", None),
        ("ENQ-1/project", "mock-ENQ-1", None),
        ("FIN-5/project", "mock-FIN-5", None),
        ("FIN-2/daybook", "mock-FIN-2", None),
        ("FIN-3/bands", "mock-FIN-3", None),
        ("FIN-4/rates", "mock-FIN-4", None),
        ("FIN-5/overview", "mock-FIN-5", None),
        ("CUS-1/statement", "mock-CUS-1", None),
        ("INV-1/tower", "mock-INV-1", None),
        ("PRJ-2/tower", "mock-PRJ-2", None),
        ("ENQ-1/source", "mock-ENQ-1", None),
    ]
)
os.makedirs(OUT, exist_ok=True)
errors = []
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, vp in (("m390", {"width": 390, "height": 844}), ("desktop", {"width": 1440, "height": 900})):
        pg = br.new_page(viewport=vp, device_scale_factor=2 if name == "m390" else 1)
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"{BASE}/{PAGE}#start", wait_until="networkidle")
        pg.add_style_tag(content=".ribbon,.stabs,.rtabs{position:static!important}")
        for h, tid, _ in SHOTS:
            pg.evaluate(f"location.hash = '{h}'")
            el = pg.locator(f'[data-testid="{tid}"]')
            el.wait_for()
            pg.wait_for_timeout(500)
            fn = h.replace("/", "_")
            el.screenshot(path=f"{OUT}/{fn}_{name}.jpg", type="jpeg", quality=72, animations="disabled")
            w = pg.evaluate("document.documentElement.scrollWidth")
            if w > vp["width"] + 1:
                errors.append(f"{name} {h}: page wider than viewport ({w}px)")
        pg.evaluate("location.hash = 'start'")
        pg.wait_for_timeout(300)
        pg.locator('[data-testid="colour-key"]').screenshot(
            path=f"{OUT}/colour_key_{name}.jpg", type="jpeg", quality=80
        )
        if name == "m390":
            pg.evaluate("location.hash = 'start'")
            pg.locator('[data-testid="seg-ba-before"]').click()
            pg.wait_for_timeout(300)
            pg.locator('[data-testid="before-after"]').screenshot(
                path=f"{OUT}/start_before_{name}.jpg", type="jpeg", quality=72, animations="disabled"
            )
            pg.evaluate("location.hash = 'FIN-1/bytower'")
            pg.wait_for_timeout(400)
            pg.locator('[data-testid="card-more-tower-c"]').first.click()
            pg.wait_for_timeout(300)
            pg.locator('[data-testid="card-tower-c"]').first.screenshot(
                path=f"{OUT}/FIN-1_card_more_{name}.jpg", type="jpeg", quality=72, animations="disabled"
            )
        pg.evaluate("location.hash = 'FIN-1'")
        pg.evaluate(
            "document.querySelectorAll('style').forEach((s) => s.textContent.includes('position:static') && s.remove())"
        )
        pg.wait_for_timeout(300)
        pg.locator('[data-testid="filters-button"]:visible, [data-testid="more-filters"]:visible').first.click()
        pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/FIN-1_filters_{name}.jpg", type="jpeg", quality=72, animations="disabled")
        pg.close()
    br.close()
print("errors:", errors)
print(len(os.listdir(OUT)), "files in", OUT)
