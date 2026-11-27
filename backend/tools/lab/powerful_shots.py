"""Phase A1: screenshots of Powerful reports (served preview) at 390 px and desktop. Read-only (login + GET/POST reads)."""

import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD  # noqa: E402

BASE = open("/app/frontend/.env").read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/root/kkt_qa_archive/phase-a1/shots"
PAGES = (
    sys.argv[2].split(",")
    if len(sys.argv) > 2
    else ["FIN-1:overview", "FIN-1:bytower", "FIN-1:p5acc", "FIN-1:table", "FIN-1:insights"]
)
os.makedirs(OUT, exist_ok=True)
errors = []
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, vp in (("m390", {"width": 390, "height": 844}), ("desktop", {"width": 1440, "height": 900})):
        pg = br.new_page(viewport=vp, device_scale_factor=2 if name == "m390" else 1)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"{BASE}/login", wait_until="domcontentloaded")
        pg.wait_for_selector('[data-testid="login-email-input"]', timeout=60000)
        pg.fill('[data-testid="login-email-input"]', "admin@kkt.in")
        pg.fill('[data-testid="login-password-input"]', DEMO_PASSWORD)
        pg.click('[data-testid="login-submit-button"]')
        pg.wait_for_url(lambda u: "/login" not in u, timeout=30000)
        pg.goto(f"{BASE}/reports/powerful", wait_until="domcontentloaded")
        pg.wait_for_selector('[data-testid="pw-hub"]', timeout=30000)
        pg.screenshot(path=f"{OUT}/hub_{name}.jpg", type="jpeg", quality=70)
        for spec in PAGES:
            code, tab = spec.split(":")
            pg.goto(f"{BASE}/reports/powerful/{code}?tab={tab}", wait_until="domcontentloaded")
            pg.wait_for_selector(f'[data-testid="pw-pane-{tab}"]', timeout=30000)
            pg.wait_for_timeout(1200)
            pg.add_style_tag(content=".pw-tabs{position:static!important}")
            pg.locator(f'[data-testid="pw-report-{code}"]').screenshot(
                path=f"{OUT}/{code}_{tab}_{name}.jpg", type="jpeg", quality=70, animations="disabled"
            )
            w = pg.evaluate("document.documentElement.scrollWidth")
            if w > vp["width"] + 1:
                errors.append(f"{name} {spec}: wider than viewport ({w})")
        pg.click('[data-testid="pw-filters-button"]')
        pg.wait_for_selector('[data-testid="pw-filter-sheet"]')
        pg.wait_for_timeout(400)
        pg.screenshot(path=f"{OUT}/filters_{name}.jpg", type="jpeg", quality=70)
        pg.close()
    br.close()
print("errors:", errors)
print(len(os.listdir(OUT)), "files in", OUT)
