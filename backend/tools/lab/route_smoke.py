"""5S S3b: browser smoke of the main routes on the served build — every lazy route chunk loads (no chunk error, no blank
page) — plus the chunk-failure paths: offline then online (retried, loads) and a chunk that never loads (reload banner).
python tools/lab/route_smoke.py <base>"""

import json
import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _env import DEMO_PASSWORD  # noqa: E402

BASE = sys.argv[1].rstrip("/")
ROUTES = ["/dashboard", "/projects", "/customers", "/bookings", "/payments", "/leads", "/service-requests", "/reports",
          "/reports/exports", "/reports/universal", "/reports/v3/collections", "/reports/collections", "/demands", "/agreement-desk", "/roznamcha",
          "/documents", "/construction", "/masters", "/website/settings", "/website/notices", "/settings",
          "/settings/catalogues", "/settings/definitions", "/users", "/roles", "/audit", "/admin/audit-logs",
          "/admin/access-control", "/site-visits", "/family", "/project-loans", "/messaging", "/flats", "/customers/new",
          "/bookings/new"]  # fmt: skip


def login(pg):
    pg.goto(BASE + "/login")
    pg.fill('[data-testid="login-email-input"]', "admin@kkt.in")
    pg.fill('[data-testid="login-password-input"]', DEMO_PASSWORD)
    pg.keyboard.press("Enter")
    pg.wait_for_selector('[data-testid="home-page"]', timeout=60000)


def go(pg, path):
    pg.evaluate("p => { history.pushState({}, '', p); dispatchEvent(new PopStateEvent('popstate')) }", path)


out = {"routes": {}, "errors": []}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: out["errors"].append(str(e)[:200]))
    login(pg)
    for r in ROUTES:
        go(pg, r)
        pg.wait_for_timeout(300)
        try:
            pg.wait_for_function("() => !document.querySelector('[data-testid=page-skeleton]')", timeout=30000)
        except Exception:  # noqa: BLE001
            pass
        pg.wait_for_timeout(1500)
        main = pg.inner_text("main") if pg.query_selector("main") else ""
        out["routes"][r] = {
            "chunk_error": bool(pg.query_selector('[data-testid="chunk-error"]')),
            "text_chars": len(main.strip()),
        }
    # offline → online: in a fresh context (nothing cached) the route chunk fails while offline and is retried once the
    # browser is back online
    ctx3 = b.new_context(viewport={"width": 1440, "height": 900})  # own login: refresh tokens rotate per session
    pg3 = ctx3.new_page()
    failed = []
    pg3.on("requestfailed", lambda r: failed.append(r.url) if ".chunk." in r.url else None)
    login(pg3)
    pg3.wait_for_timeout(3000)
    ctx3.set_offline(True)
    go(pg3, "/reports/universal")
    pg3.wait_for_timeout(2500)
    ctx3.set_offline(False)
    pg3.wait_for_timeout(8000)
    out["offline_then_online"] = {
        "chunk_requests_failed_offline": len(failed),
        "chunk_error": bool(pg3.query_selector('[data-testid="chunk-error"]')),
        "text_chars": len(pg3.inner_text("main").strip()),
    }
    # a chunk that never loads (e.g. removed by a new deploy): the reload banner, not a blank page. Fresh context, so
    # the chunk is not in the browser cache
    ctx2 = b.new_context(viewport={"width": 1440, "height": 900})
    pg2 = ctx2.new_page()
    login(pg2)
    pg2.route("**/static/js/*.chunk.js", lambda route: route.abort())
    go(pg2, "/reports/exports")
    try:
        pg2.wait_for_selector('[data-testid="chunk-error"]', timeout=20000)
        out["chunk_gone"] = {"banner": pg2.inner_text('[data-testid="chunk-error"]').split("\n")[0]}
    except Exception:  # noqa: BLE001
        out["chunk_gone"] = {"banner": None, "main": pg2.inner_text("body")[:200]}
    b.close()
print(json.dumps(out, indent=1))
