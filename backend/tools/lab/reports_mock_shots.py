"""Phase A step 1: render the review gallery: FIN-1 PDF sample PNGs + desktop/390 px screenshots of every mock-up."""

import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/")
OUT = sys.argv[2] if len(sys.argv) > 2 else "/root/kkt_qa_archive/phase-a/shots"
PDF_OUT = sys.argv[3] if len(sys.argv) > 3 else None
CODES = ["FIN-1", "FIN-2", "FIN-3", "FIN-4", "FIN-5", "CUS-1", "INV-1", "PRJ-2", "ENQ-1", "PDF"]
os.makedirs(OUT, exist_ok=True)
errors = []
with sync_playwright() as p:
    br = p.chromium.launch()
    if PDF_OUT:
        pg = br.new_page(viewport={"width": 834, "height": 1200}, device_scale_factor=1.5)
        pg.goto(f"{BASE}/pdf-sample.html", wait_until="networkidle")
        pg.locator("#cover").screenshot(path=f"{PDF_OUT}/fin1_pdf_cover.png")
        pg.locator("#content").screenshot(path=f"{PDF_OUT}/fin1_pdf_page.png")
        pg.close()
    for name, vp in (("desktop", {"width": 1440, "height": 900}), ("m390", {"width": 390, "height": 844})):
        pg = br.new_page(viewport=vp)
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"{BASE}/index.html", wait_until="networkidle")
        for c in CODES:
            pg.evaluate(f"location.hash = '{c}'")
            el = pg.locator(f'[data-testid="mock-{c}"]')
            el.wait_for()
            pg.wait_for_timeout(700)
            el.screenshot(path=f"{OUT}/{c}_{name}.jpg", type="jpeg", quality=70, animations="disabled")
            w = pg.evaluate("document.documentElement.scrollWidth")
            if w > vp["width"] + 1:
                errors.append(f"{name} {c}: page wider than viewport ({w}px)")
        pg.close()
    br.close()
print("errors:", errors)
print("\n".join(sorted(os.listdir(OUT))))
