"""3SB live check: a browser upload on the Construction page goes straight to Supabase (signed PUT ≤ 6 MB, TUS above),
then the server confirms it and makes the thumbnails. Records every request host. Usage: python /app/memory/qa/phase3sb/live_upload.py"""

import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

URL = next(
    l.split("=", 1)[1].strip()
    for l in pathlib.Path("/app/frontend/.env").read_text().splitlines()
    if l.startswith("REACT_APP_BACKEND_URL=")
)
PROJECT, TOWER = sys.argv[1], sys.argv[2]
seen = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 1000})
    logs = []
    pg.on("console", lambda m: logs.append(m.text[:300]))
    pg.on(
        "response",
        lambda r: (
            logs.append(f"{r.status} {r.request.method} {r.url.split('?')[0][-90:]}")
            if "supabase.co" in r.url
            else None
        ),
    )
    pg.on(
        "request",
        lambda r: (
            seen.append({"m": r.method, "u": r.url.split("?")[0]})
            if "supabase.co" in r.url or "/api/media/" in r.url
            else None
        ),
    )
    pg.goto(f"{URL}/login")
    pg.fill("input[type=email]", "admin@kkt.in")
    pg.fill("input[type=password]", "Kkt@12345")
    pg.keyboard.press("Enter")
    pg.wait_for_url("**/dashboard", timeout=30000)
    pg.goto(f"{URL}/construction")
    pg.click("[data-testid=cu-project-trigger]")
    pg.click(f"[data-testid=cu-project-opt-{PROJECT}]")
    pg.click("[data-testid=cu-tower-trigger]")
    pg.click(f"[data-testid=cu-tower-opt-{TOWER}]")
    pg.wait_for_selector("[data-testid=photo-milestone-select-trigger]", timeout=30000)
    pg.click("[data-testid=photo-milestone-select-trigger]")
    pg.locator("[data-testid^=photo-milestone-select-opt-]").first.click()
    pg.wait_for_selector(
        "[data-testid=stage-upload-input]", state="attached", timeout=30000
    )
    files = sys.argv[3].split(",")
    pg.set_input_files("[data-testid=stage-upload-input]", files)
    try:
        pg.wait_for_function(
            f"[...document.querySelectorAll('[data-testid^=stage-upload-row-]')].length === {len(files)} && "
            "[...document.querySelectorAll('[data-testid^=stage-upload-row-]')].every(e => e.dataset.state === 'done')",
            timeout=150000,
        )
    except Exception as e:  # noqa: BLE001
        pg.screenshot(path="/app/memory/qa/phase3sb/live_upload_fail.png")
        print(
            json.dumps(
                {"error": str(e)[:200], "logs": logs[-40:], "requests": seen[-30:]},
                indent=1,
            )
        )
        sys.exit(1)
    rows = pg.eval_on_selector_all(
        "[data-testid^=stage-upload-row-]",
        "els => els.map(e => [e.dataset.state, e.innerText])",
    )
    pg.screenshot(path="/app/memory/qa/phase3sb/live_upload.png")
    b.close()
print(json.dumps({"rows": rows, "requests": seen}, indent=1))
