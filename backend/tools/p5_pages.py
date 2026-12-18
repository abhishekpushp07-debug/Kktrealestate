"""REQ-441 / Q-68 rendered-page meter: open the main screens as Super Admin and list every visible "cash" word.
Usage: python3 tools/p5_pages.py <base_url> [booking_id] [customer_id]"""

import re
import sys

from _env import DEMO_PASSWORD
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/")
BK = sys.argv[2] if len(sys.argv) > 2 else None
CU = sys.argv[3] if len(sys.argv) > 3 else None
WORD = re.compile(r"[^\n]{0,40}\bcash\b[^\n]{0,40}", re.I)
PAGES = [
    "dashboard",
    "bookings",
    "bookings/new",
    "payments",
    "demands",
    "roznamcha",
    "reports",
    "customers",
    "documents",
    "messaging",
    "flats",
    "projects",
    "masters",
    "masters/flat-cost",
    "masters/m/payment-modes",
    "settings",
    "settings/definitions",
    "admin/advanced",
    "reports/exports",
]
if BK:
    PAGES += [f"bookings/{BK}", f"print/statement/{BK}", f"print/cost-sheet/{BK}", f"print/allotment/{BK}"]
if CU:
    PAGES += [f"customers/{CU}"]

bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1600, "height": 1000})
    pg.goto(f"{BASE}/login")
    pg.fill("[data-testid=login-email-input]", "admin@kkt.in")
    pg.fill("[data-testid=login-password-input]", DEMO_PASSWORD)
    pg.click("[data-testid=login-submit-button]")
    pg.wait_for_url("**/dashboard", timeout=30000)
    hub = pg.evaluate(
        "async () => { const k = Object.keys(localStorage).find(k => /access/i.test(k)); const r = await fetch('/api/reports/v3',"
        " {headers: {Authorization: 'Bearer ' + localStorage.getItem(k)}}); return await r.json(); }"
    )
    keys = sorted({t["key"] for s in hub.get("segments", []) for t in s.get("tiles", []) if t.get("live")})
    PAGES += [f"reports/v3/{k}" for k in keys]
    for path in PAGES:
        try:
            pg.goto(f"{BASE}/{path}", wait_until="networkidle", timeout=45000)
        except Exception:  # noqa: BLE001 — a slow page is still scanned as far as it rendered
            pass
        pg.wait_for_timeout(800)
        text = pg.evaluate("() => document.body.innerText")
        for m in WORD.finditer(text):
            bad.append(f"/{path}: {m.group(0).strip()}")
    b.close()
print("\n".join(bad) or "0 visible cash words")
print(f"pages scanned: {len(PAGES)} · hits: {len(bad)}")
